#!/usr/bin/python3
"""Boot an unmodified development ISO via its own GRUB in a diskless QEMU VM."""
import argparse
import json
from pathlib import Path
import re
import select
import shutil
import socket
import subprocess
import tempfile
import time

# Only console commands required by the read-only test. No arbitrary shell input.
KEYS = {" ": "spc", "-": "minus", "=": "equal", "/": "slash",
        ",": "comma", ".": "dot", ";": "semicolon", "_": "shift-minus"}
ANSI = re.compile(rb"\x1b(?:\[[0-?]*[ -/]*[@-~]|\][^\x07]*(?:\x07|\x1b\\)|[()][A-Za-z0-9])")


def key_for(character):
    if character in KEYS:
        return KEYS[character]
    if "A" <= character <= "Z":
        return "shift-" + character.lower()
    if "a" <= character <= "z" or "0" <= character <= "9":
        return character
    raise ValueError(f"unsupported GRUB input character: {character!r}")


def language_visible(raw):
    # The kernel also prints "Welcome to Ubuntu". Require actual language
    # options together, not just a systemd boot message or boot metadata.
    clean = ANSI.sub(b"", raw).decode("utf-8", errors="replace")
    return "English" in clean and any(x in clean for x in (
        "Deutsch", "Español", "Espanol", "Français", "Francais", "Italiano", "Portugu"))


def serial_choice_visible(raw):
    clean = ANSI.sub(b"", raw)
    return b"Continue in rich mode" in clean and b"Continue in basic mode" in clean


class SerialConsole:
    """Bidirectional guest UART, separate from the virtual GRUB keyboard."""
    def __init__(self, path):
        self.socket = socket.socket(socket.AF_UNIX)
        self.socket.settimeout(5)
        self.socket.connect(str(path))
        self.data = bytearray()

    def read(self):
        while select.select([self.socket], [], [], 0)[0]:
            data = self.socket.recv(65536)
            if not data:
                break
            self.data.extend(data)
        return bytes(self.data)

    def send(self, data):
        self.socket.sendall(data)

    def close(self):
        self.socket.close()


def advance_to_language(console, process):
    # Subiquity has a serial rich/basic choice before language selection.
    # Wait for the actual screen, then accept the initially focused rich mode
    # with a single UART Enter. Never send input to the language screen.
    if not wait_until(lambda: language_visible(console.read()) or
                      serial_choice_visible(console.read()), 720, process):
        raise RuntimeError("installer initial screen not observed")
    if not language_visible(console.read()):
        print("TEST_INSTALLER_SERIAL_MODE_CHOICE", flush=True)
        console.send(b"\r")
        if not wait_until(lambda: language_visible(console.read()), 120, process):
            raise RuntimeError("installer language selection not observed after serial mode choice")


def boot_command(grub, profile=None):
    # Select the real requested menu entry on combined media.
    if " --id vdr-suite-os-" in grub:
        if profile not in ("htpc", "server"):
            raise ValueError("combined ISO requires explicit profile selection")
        entry = re.search(r"^menuentry[^\n]* --id vdr-suite-os-" + profile +
                          r" \{\s*\n(.*?)^\}", grub, re.M | re.S)
        if not entry:
            raise ValueError("selected GRUB profile not found")
        grub = entry.group(1)
        expected = "subiquity.autoinstallpath=/cdrom/vdr-suite-os/" + profile + ".yaml"
        if grub.split().count(expected) != 1:
            raise ValueError("wrong profile path in selected menu entry")
    # Use the actual installer kernel and initrd.
    linux = re.search(r"^\s*linux\s+(/casper/vmlinuz)\s*([^\n]*)$", grub, re.M)
    initrd = re.search(r"^\s*initrd\s+(/casper/initrd)\s*$", grub, re.M)
    if not linux or not initrd:
        raise ValueError("unrecognized Ubuntu installer GRUB layout")
    args = [x for x in linux.group(2).split() if x not in ("quiet", "---")]
    if any(x == "autoinstall" or x.startswith("autoinstall=") or x.startswith("console=")
           for x in args):
        raise ValueError("unexpected autoinstall or console override in base entry")
    args += ["console=ttyS0,115200n8", "---"]
    command = "linux " + linux.group(1) + " " + " ".join(args)
    command += "; initrd " + initrd.group(1) + "; boot"
    # Fail on an upstream change in GRUB syntax instead of typing guessed keys.
    for char in command:
        key_for(char)
    return command


class Monitor:
    def __init__(self, path):
        self.socket = socket.socket(socket.AF_UNIX)
        self.socket.settimeout(10)
        self.socket.connect(str(path))
        self.stream = self.socket.makefile("rwb")
        greeting = self.read()
        if "QMP" not in greeting:
            raise RuntimeError("no QMP greeting")
        self.request("qmp_capabilities")

    def read(self):
        line = self.stream.readline()
        if not line:
            raise RuntimeError("QMP disconnected")
        return json.loads(line)

    def request(self, name, arguments=None):
        data = {"execute": name}
        if arguments is not None:
            data["arguments"] = arguments
        self.stream.write(json.dumps(data).encode() + b"\n")
        self.stream.flush()
        while True:
            result = self.read()
            if "error" in result:
                raise RuntimeError(result["error"])
            if "return" in result:
                return result["return"]

    def key(self, key):
        result = self.request("human-monitor-command",
                              {"command-line": "sendkey " + key + " 40"})
        if result:
            raise RuntimeError(result)
        time.sleep(0.09)

    def line(self, command):
        for char in command:
            self.key(key_for(char))
        self.key("ret")

    def close(self):
        self.stream.close()
        self.socket.close()


def wait_until(predicate, seconds, process):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if predicate():
            return True
        if process.poll() is not None:
            raise RuntimeError(f"QEMU exited early: {process.returncode}")
        time.sleep(0.25)
    return False


class GrubPromptUnavailable(RuntimeError):
    """The test keyboard could not establish a GRUB prompt before boot."""


def grub_prompt_visible(raw):
    # UEFI's firmware console can duplicate or interleave terminal output.
    # Only accept a normal command prompt after switching to serial output.
    return b"grub>" in ANSI.sub(b"", raw)


def boot_once(iso, firmware, profile, initial_delay):

    iso = iso.resolve(strict=True)
    if not iso.is_file():
        raise ValueError("ISO must be a regular file")
    with tempfile.TemporaryDirectory(prefix="suite-iso-boot-") as directory:
        root = Path(directory)
        grub = root / "grub.cfg"
        subprocess.run(["xorriso", "-osirrox", "on", "-indev", str(iso),
                        "-extract", "/boot/grub/grub.cfg", str(grub)], check=True)
        grub_text = grub.read_text()
        command = boot_command(grub_text, profile)
        if " --id vdr-suite-os-" in grub_text:
            selected = root / "selected.yaml"
            subprocess.run(["xorriso", "-osirrox", "on", "-indev", str(iso),
                            "-extract", "/vdr-suite-os/" + profile + ".yaml",
                            str(selected)], check=True)
            data = json.loads(selected.read_text())["autoinstall"]
            if data["interactive-sections"] != ["*"] or "storage" in data or "identity" in data:
                raise ValueError("unexpected non-interactive installer configuration")
            if data["late-commands"][-1][-1] != "vdr-suite-os-" + profile:
                raise ValueError("wrong selected profile metapackage")
            print("TEST_ISO_PROFILE_CONFIG", profile, flush=True)
        print("TEST_GRUB_COMMAND", command, flush=True)
        serial, qmp = root / "serial.sock", root / "qmp"
        accel = "kvm" if Path("/dev/kvm").exists() and __import__("os").access("/dev/kvm", 6) else "tcg"
        argv = ["qemu-system-x86_64", "-machine", "q35", "-accel", accel,
                "-m", "4096", "-smp", "2", "-boot", "order=d,strict=on",
                "-drive", f"file={iso},media=cdrom,format=raw,readonly=on",
                "-nic", "none", "-display", "none", "-monitor", "none",
                "-serial", f"unix:{serial},server=on,wait=off", "-qmp", f"unix:{qmp},server=on,wait=off",
                "-no-reboot", "-S"]
        if firmware == "uefi":
            code = Path("/usr/share/OVMF/OVMF_CODE_4M.fd")
            vars = Path("/usr/share/OVMF/OVMF_VARS_4M.fd")
            shutil.copyfile(vars, root / "vars.fd")
            argv += ["-drive", f"if=pflash,format=raw,readonly=on,file={code}",
                     "-drive", f"if=pflash,format=raw,file={root / 'vars.fd'}"]
        print("TEST_QEMU", firmware, accel, flush=True)
        process = subprocess.Popen(argv)
        monitor = None
        console = None
        try:
            if not wait_until(qmp.exists, 15, process):
                raise RuntimeError("QMP socket unavailable")
            monitor = Monitor(qmp)
            if not wait_until(serial.exists, 15, process):
                raise RuntimeError("serial socket unavailable")
            console = SerialConsole(serial)
            monitor.request("cont")
            # Open GRUB's own command prompt via the virtual keyboard. During
            # firmware initialization keys may be ignored; retry only until
            # a real serial GRUB prompt is observed.
            found = False
            time.sleep(initial_delay)
            for _ in range(5):
                time.sleep(3)
                monitor.key("c")
                monitor.key("ctrl-u")
                monitor.line("serial --unit=0 --speed=115200")
                monitor.line("terminal_output serial")
                if wait_until(lambda: grub_prompt_visible(console.read()), 4, process):
                    found = True
                    break
            if not found:
                raise GrubPromptUnavailable("could not observe GRUB command prompt before kernel start")
            print("TEST_ISO_GRUB_READY", profile, firmware, flush=True)
            monitor.line(command)
            advance_to_language(console, process)
            print("INSTALLER_ISO_BOOT_PASS", profile, firmware, flush=True)
        finally:
            # Capture evidence on both success and failure. No writable target
            # disk exists. Quitting the guest leaves the installation untouched.
            data = console.read() if console is not None else b""
            print("SERIAL_TAIL\n" + ANSI.sub(b"", data[-24000:]).decode(
                "utf-8", errors="replace"), flush=True)
            if console is not None:
                console.close()
            if monitor is not None:
                try:
                    monitor.request("quit")
                except (OSError, RuntimeError):
                    pass
                finally:
                    monitor.close()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def boot(iso, firmware, profile, attempt=boot_once):
    # Retry only the pre-kernel test-console handshake. Each attempt creates
    # a fresh VM and fresh OVMF variables. Do not retry installer/kernel failures
    # or accept a boot without the actual language selection.
    delays = (0, 5, 12) if firmware == "uefi" else (0,)
    for index, delay in enumerate(delays, 1):
        try:
            print("TEST_ISO_BOOT_ATTEMPT", profile, firmware, index, flush=True)
            attempt(iso, firmware, profile, delay)
            return
        except GrubPromptUnavailable:
            if index == len(delays):
                raise
            print("TEST_GRUB_HANDSHAKE_RETRY", profile, firmware, index, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iso", type=Path, required=True)
    parser.add_argument("--firmware", choices=("bios", "uefi"), required=True)
    parser.add_argument("--profile", choices=("htpc", "server"), required=True)
    args = parser.parse_args()
    boot(args.iso, args.firmware, args.profile)


if __name__ == "__main__":
    main()
