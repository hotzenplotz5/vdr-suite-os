import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

renderer = load("fixture_production_renderer", "tools/render_installer.py")
fixture = load("fixture_install_renderer", "tests/integration/render_install_fixture.py")


class InstallerFixtureTests(unittest.TestCase):
    def test_only_fixture_uses_explicit_disk(self):
        for profile in renderer.PROFILES:
            source = {"autoinstall": renderer.config(profile)}
            data = fixture.fixture_config(source, profile)["autoinstall"]
            self.assertEqual(source["autoinstall"]["interactive-sections"], ["*"])
            self.assertNotIn("storage", source["autoinstall"])
            self.assertEqual(data["storage"]["layout"]["match"], {"serial": fixture.SYSTEM_SERIAL})
            self.assertEqual(data["late-commands"], [["bash", "/cdrom/suite-fixture/install-target.sh", profile]])
            self.assertNotIn("ppa:", str(data))

    def test_profile_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            fixture.fixture_config({"autoinstall": renderer.config("htpc")}, "server")

    def test_missing_interactivity_rejected(self):
        data = renderer.config("htpc")
        data["interactive-sections"] = []
        with self.assertRaises(ValueError):
            fixture.fixture_config({"autoinstall": data}, "htpc")
