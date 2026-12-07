import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("installer", ROOT / "tools/render_installer.py")
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class InstallerTests(unittest.TestCase):
    def test_interactive_disk_and_identity(self):
        for profile in installer.PROFILES:
            config = installer.config(profile)
            self.assertEqual(config["version"], 1)
            self.assertEqual(config["interactive-sections"], ["*"])
            self.assertNotIn("storage", config)
            self.assertNotIn("identity", config)
            self.assertNotIn("early-commands", config)
            self.assertNotIn("user-data", config)

    def test_verified_development_sources(self):
        self.assertEqual(installer.PPAS, (
            "ppa:seahawk1986-hotmail/resolute-main",
            "ppa:seahawk1986-hotmail/vdr-2.8.4",
            "ppa:hotzenplotz5/vdr-suite-daily"))
        inventory = json.loads((ROOT / "profiles/packages.json").read_text())
        sources = {item["id"]: item.get("ppa") for item in inventory["sources"]}
        self.assertEqual(list(installer.PPAS), ["ppa:" + sources[key] for key in
                         ("seahawk-resolute-main", "seahawk", "suite")])

    def test_same_production_package_path(self):
        for profile in installer.PROFILES:
            commands = installer.config(profile)["late-commands"]
            self.assertEqual(commands[-1], ["curtin", "in-target", "--", "apt-get",
                                           "install", "-y", "vdr-suite-os-" + profile])
            self.assertEqual([c[-1] for c in commands if "add-apt-repository" in c],
                             list(installer.PPAS))
            self.assertTrue(all(c[:3] == ["curtin", "in-target", "--"] for c in commands))
            self.assertNotIn("trusted=yes", json.dumps(commands))
            self.assertNotIn("fixture", json.dumps(commands))
            self.assertNotIn("allow-unauthenticated", json.dumps(commands))

    def test_invalid_profile(self):
        with self.assertRaises(ValueError):
            installer.config("other")

    def test_cli_writes_new_config_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "autoinstall.yaml"
            args = [sys.executable, str(ROOT / "tools/render_installer.py"),
                    "--profile", "htpc", "--output", str(output)]
            subprocess.run(args, check=True)
            self.assertEqual(json.loads(output.read_text()),
                             {"autoinstall": installer.config("htpc")})
            second = subprocess.run(args, capture_output=True)
            self.assertNotEqual(second.returncode, 0)
            self.assertEqual(json.loads(output.read_text()),
                             {"autoinstall": installer.config("htpc")})


if __name__ == "__main__":
    unittest.main()
