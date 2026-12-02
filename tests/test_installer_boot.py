import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("iso_boot", ROOT / "tools/test_installer_boot.py")
boot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(boot)


class InstallerBootTests(unittest.TestCase):
    def test_language_selection_not_generic_boot_greeting(self):
        self.assertFalse(boot.language_visible(b"Welcome to Ubuntu 26.04"))
        self.assertFalse(boot.language_visible(b"English locale available"))
        self.assertTrue(boot.language_visible(b"\x1b[2JEnglish\x1b[12;2HDeutsch"))

    def test_serial_choice_is_not_language_selection(self):
        raw = b"Serial [ Continue in rich mode  > ] [ Continue in basic mode > ]"
        self.assertTrue(boot.serial_choice_visible(raw))
        self.assertFalse(boot.language_visible(raw))
        self.assertFalse(boot.serial_choice_visible(b"Welcome to Ubuntu"))

    def test_advance_serial_choice_once(self):
        class Console:
            sent = []
            def read(self):
                if self.sent:
                    return b"English Deutsch"
                return b"Continue in rich mode Continue in basic mode"
            def send(self, data):
                self.sent.append(data)
        console = Console()
        with patch.object(boot, "wait_until", side_effect=lambda predicate, timeout, process: predicate()):
            boot.advance_to_language(console, None)
        self.assertEqual(console.sent, [b"\r"])

    def test_already_visible_language_sends_nothing(self):
        class Console:
            def read(self):
                return b"English Deutsch"
            def send(self, data):
                self.fail("unexpected serial input")
        with patch.object(boot, "wait_until", side_effect=lambda predicate, timeout, process: predicate()):
            boot.advance_to_language(Console(), None)

    def test_grub_prompt_ignores_terminal_escape(self):
        self.assertTrue(boot.grub_prompt_visible(b"gr\x1b[0mub>"))
        self.assertFalse(boot.grub_prompt_visible(b"UEFI DVD-ROM booting"))

    def test_only_pre_kernel_uefi_handshake_is_retried(self):
        calls = []
        def attempt(iso, firmware, profile, delay):
            calls.append(delay)
            if len(calls) == 1:
                raise boot.GrubPromptUnavailable("test prompt unavailable")
        boot.boot(Path("test.iso"), "uefi", "htpc", attempt)
        self.assertEqual(calls, [0, 5])

    def test_installer_failure_not_retried(self):
        calls = []
        def attempt(*args):
            calls.append(args)
            raise RuntimeError("installer language selection not observed")
        with self.assertRaisesRegex(RuntimeError, "language selection"):
            boot.boot(Path("test.iso"), "uefi", "htpc", attempt)
        self.assertEqual(len(calls), 1)

    def test_grub_retries_bounded(self):
        calls = []
        def attempt(*args):
            calls.append(args)
            raise boot.GrubPromptUnavailable("test prompt unavailable")
        with self.assertRaises(boot.GrubPromptUnavailable):
            boot.boot(Path("test.iso"), "uefi", "htpc", attempt)
        self.assertEqual(len(calls), 3)

    def test_read_native_grub_paths(self):
        self.assertEqual(boot.boot_command(
            "menuentry 'Try or Install Ubuntu Server' {\n"
            " linux /casper/vmlinuz quiet ---\n initrd /casper/initrd\n}"),
            "linux /casper/vmlinuz console=ttyS0,115200n8 ---; initrd /casper/initrd; boot")

    def test_unrecognized_or_unattended_entry(self):
        for grub in ("linux /wrong ---\ninitrd /casper/initrd\n",
                     "linux /casper/vmlinuz autoinstall ---\ninitrd /casper/initrd\n"):
            with self.assertRaises(ValueError):
                boot.boot_command(grub)

    def test_keyboard_mapping(self):
        self.assertEqual(boot.key_for("S"), "shift-s")
        self.assertEqual(boot.key_for(" "), "spc")
        self.assertEqual(boot.key_for(";"), "semicolon")


if __name__ == "__main__":
    unittest.main()
