import importlib.machinery
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("suite_os_migrate", str(ROOT / "bin/vdr-suite-os-migrate"))
spec = importlib.util.spec_from_loader(loader.name, loader)
migrate = importlib.util.module_from_spec(spec)
loader.exec_module(migrate)


class MigrationInventoryTests(unittest.TestCase):
    def test_abi_metadata(self):
        raw = ("vdr\tinstalled\t2.8.3\tvdr-abi-2.8.3\t\n"
               "vdr-plugin-a\tinstalled\t1\t\tvdr-abi-2.8.3\n"
               "vdr-plugin-b\tinstalled\t2\t\tvdr-abi-2.8.1\n"
               "vdr-plugin-c\tconfig-files\t3\t\tvdr-abi-2.8.1\n")
        data = migrate.package_inventory(raw)
        self.assertEqual(data["vdr_abi_provides"], ["vdr-abi-2.8.3"])
        self.assertEqual(data["potential_abi_mismatches"], {"vdr-plugin-b": ["vdr-abi-2.8.1"]})
        self.assertNotIn("vdr-plugin-c", data["installed"])

    def test_unknown_abi_not_guessed(self):
        data = migrate.package_inventory("vdr-plugin-a\tinstalled\t1\t\tvdr-abi-2.8.3\n")
        self.assertEqual(data["vdr_abi_provides"], [])
        self.assertEqual(data["potential_abi_mismatches"], {})

    def test_symlink_metadata_not_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "link").symlink_to("/nonexistent")
            self.assertEqual(migrate.file_info(root, "/link")["kind"], "symlink")
            self.assertEqual(migrate.file_info(root, "/link")["target"], "/nonexistent")
            self.assertFalse(migrate.file_info(root, "/missing")["exists"])

    def test_coexisting_classic_and_suite_and_custom_path(self):
        calls = []
        def runner(argv):
            calls.append(argv)
            if argv[0] == "dpkg-query":
                return 0, "vdr-suite-os-htpc\tinstalled\t1\t\t\n"
            if argv[0].endswith("vdr-suite-os-configure"):
                return 0, json.dumps({"vdr_paths": {"configuration": {"candidate": "/custom"}}})
            if argv[0].endswith("vdr-suite-os-tv"):
                return 0, json.dumps({"plugin_states": {"vaapivideo": "enabled"}})
            if argv[0] == "systemctl":
                return 0, "LoadState=loaded\nActiveState=active\nEnvironment=SECRET\n"
            if argv[0] == "findmnt":
                return 0, '{"filesystems":[{"target":"/srv","fstype":"ext4","source":"SECRET"}]}'
            if argv[0] == "id":
                return 0, "666"
            return None, ""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "etc/yavdr").mkdir(parents=True)
            (root / "etc/yavdr/autoinstalled").touch()
            (root / "custom").mkdir()
            (root / "custom/channels.conf").write_text("PRIVATE CHANNELS")
            report = migrate.observe("classic-yavdr", runner, root)
            self.assertTrue(report["classic_marker_present"])
            self.assertEqual(report["installed_profiles"], ["vdr-suite-os-htpc"])
            self.assertTrue(report["paths"]["/custom/channels.conf"]["exists"])
            self.assertEqual(report["vdr_identity"], {"uid": 666, "gid": 666})
            self.assertNotIn("SECRET", json.dumps(report))
            self.assertNotIn("PRIVATE CHANNELS", json.dumps(report))
            self.assertTrue(all(c[0] != "systemctl" or c[1] == "show" for c in calls))
            self.assertTrue(all("--apply" not in c for c in calls))
            self.assertEqual((root / "custom/channels.conf").read_text(), "PRIVATE CHANNELS")

    def test_missing_commands_are_unknown(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = migrate.observe("suite-server", lambda argv: (None, ""), Path(tmp))
        self.assertIsNone(report["packages"]["query_returncode"])
        self.assertEqual(report["vdr_paths"], {})
        self.assertIsNone(report["vdr_identity"]["uid"])
        self.assertIsNone(report["mount_inventory"]["returncode"])
