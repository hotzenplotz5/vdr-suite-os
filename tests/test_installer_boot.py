import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("iso_boot", ROOT / "tools/test_installer_boot.py")
boot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(boot)


class InstallerBootTests(unittest.TestCase):
    def test_language_selection_not_generic_boot_greeting(self):
        self.assertFalse(boot.language_visible(b"Welcome to Ubuntu 26.04"))
        self.assertFalse(boot.language_visible(b"English locale available"))
        self.assertTrue(boot.language_visible(b"\x1b[2JEnglish\x1b[12;2HDeutsch"))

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
