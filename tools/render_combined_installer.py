#!/usr/bin/python3
"""Render two explicit interactive installer profiles on one ISO."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from render_installer import PROFILES, config

PREFIX = "subiquity.autoinstallpath=/cdrom/vdr-suite-os/"


def grub_config(original):
    if " --id vdr-suite-os-" in original:
        raise ValueError("already customized GRUB configuration")
    first = re.search(r"^menuentry\s+[^\n]+\{[ \t]*$", original, re.M)
    if not first:
        raise ValueError("no original Ubuntu menu entry")
    end = re.search(r"^[ \t]*}[ \t]*$", original[first.end():], re.M)
    if not end:
        raise ValueError("no original menu entry end")
    block = original[first.end():first.end() + end.start()]
    linux = re.search(r"^\s*linux\s+(/casper/vmlinuz)\s*([^\n]*)$", block, re.M)
    initrd = re.search(r"^\s*initrd\s+(/casper/initrd)\s*$", block, re.M)
    if not linux or not initrd:
        raise ValueError("unrecognized Ubuntu kernel/initrd")
    args = linux.group(2).split()
    if args.count("---") != 1 or any(x == "autoinstall" or
            x.startswith(("autoinstall=", "subiquity.autoinstallpath=")) for x in args):
        raise ValueError("unexpected base installer arguments")
    entries = ["# VDR-Suite OS interactive installer", "set timeout_style=menu",
               "set timeout=-1", "set default=0"]
    for profile in PROFILES:
        name = "HTPC" if profile == "htpc" else "Server"
        selected = args.copy()
        selected.insert(selected.index("---"), PREFIX + profile + ".yaml")
        entries += [f'menuentry "VDR-Suite OS - {name}" --id vdr-suite-os-{profile} {{',
                    "    linux " + linux.group(1) + " " + " ".join(selected),
                    "    initrd " + initrd.group(1), "}"]
    return original[:first.start()] + "\n".join(entries) + "\n\n" + original[first.start():]


def manifest(original, replacements):
    lines, seen = [], set()
    for line in original.splitlines():
        m = re.fullmatch(r"([0-9a-fA-F]{32}) ([ *])(.+)", line)
        if m:
            path = m.group(3).removeprefix("./")
            if path in replacements:
                if path in seen:
                    raise ValueError("duplicate manifest path: " + path)
                seen.add(path)
                line = replacements[path] + " " + m.group(2) + m.group(3)
        lines.append(line)
    for path in sorted(set(replacements) - seen):
        lines.append(replacements[path] + "  ./" + path)
    return "\n".join(lines) + "\n"


def render(original_grub, original_manifest, output):
    output = Path(output)
    media = output / "vdr-suite-os"
    media.mkdir()
    grub = output / "grub.cfg"
    grub.write_text(grub_config(original_grub))
    files = {"boot/grub/grub.cfg": grub}
    for profile in PROFILES:
        path = media / (profile + ".yaml")
        path.write_text(json.dumps({"autoinstall": config(profile)}, indent=2) + "\n")
        files["vdr-suite-os/" + path.name] = path
    checksums = {name: hashlib.md5(path.read_bytes(), usedforsecurity=False).hexdigest()
                 for name, path in files.items()}
    (output / "md5sum.txt").write_text(manifest(original_manifest, checksums))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grub", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    render(args.grub.read_text(), args.manifest.read_text(), args.output)


if __name__ == "__main__":
    main()
