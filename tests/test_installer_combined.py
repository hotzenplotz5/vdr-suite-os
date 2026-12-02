import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import render_combined_installer as combined
# Test discovery already imports tests/test_installer_boot.py under this
# basename. Load the production harness explicitly, without name shadowing.
spec = importlib.util.spec_from_file_location(
    "combined_iso_boot_harness", ROOT / "tools/test_installer_boot.py")
boot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(boot)

BASE = """set timeout=30
loadfont unicode
menuentry "Try or Install Ubuntu Server" {
    linux /casper/vmlinuz quiet ---
    initrd /casper/initrd
}
menuentry "Ubuntu Server with HWE kernel" {
    linux /casper/hwe-vmlinuz ---
    initrd /casper/hwe-initrd
}
"""


class CombinedInstallerTests(unittest.TestCase):
    def test_imports_boot_harness_not_test_module(self):
        self.assertEqual(Path(boot.__file__).resolve(),
                         ROOT / "tools/test_installer_boot.py")
        self.assertTrue(callable(boot.boot_command))

    def test_explicit_menu_and_original_entries(self):
        rendered = combined.grub_config(BASE)
        self.assertIn("set timeout=-1", rendered)
        self.assertIn(BASE[BASE.index("menuentry"):], rendered)
        for profile in ("htpc", "server"):
            self.assertEqual(rendered.count(" --id vdr-suite-os-" + profile), 1)
            command = boot.boot_command(rendered, profile)
            self.assertIn(combined.PREFIX + profile + ".yaml", command)
            other = "server" if profile == "htpc" else "htpc"
            self.assertNotIn(combined.PREFIX + other + ".yaml", command)

    def test_combined_requires_profile(self):
        with self.assertRaises(ValueError):
            boot.boot_command(combined.grub_config(BASE))

    def test_manifest_and_profiles(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = "0"*32 + "  ./boot/grub/grub.cfg\n" + "1"*32 + "  ./casper/vmlinuz\n"
            combined.render(BASE, original, root)
            manifest = (root / "md5sum.txt").read_text()
            self.assertIn("1"*32 + "  ./casper/vmlinuz", manifest)
            self.assertNotIn("0"*32, manifest)
            for profile in ("htpc", "server"):
                path = root / "vdr-suite-os" / (profile + ".yaml")
                data = json.loads(path.read_text())["autoinstall"]
                self.assertEqual(data["interactive-sections"], ["*"])
                self.assertNotIn("storage", data)
                self.assertNotIn("identity", data)
                self.assertEqual(data["late-commands"][-1][-1], "vdr-suite-os-" + profile)
                digest = hashlib.md5(path.read_bytes(), usedforsecurity=False).hexdigest()
                self.assertIn(digest + "  ./vdr-suite-os/" + path.name, manifest)
            self.assertEqual(manifest.count("./boot/grub/grub.cfg"), 1)

    def test_invalid_original_fails(self):
        with self.assertRaises(ValueError):
            combined.grub_config(BASE.replace("/casper/vmlinuz", "/wrong"))
        with self.assertRaises(ValueError):
            combined.grub_config(combined.grub_config(BASE))

    def test_wrong_profile_path_rejected(self):
        grub = combined.grub_config(BASE)
        with self.assertRaises(ValueError):
            boot.boot_command(grub.replace(combined.PREFIX + "server.yaml",
                                           combined.PREFIX + "htpc.yaml"), "server")


if __name__ == "__main__":
    unittest.main()
