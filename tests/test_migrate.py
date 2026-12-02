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
            self.assertTrue(all(c[0] != "systemctl" or "show" in c for c in calls))
            self.assertIn(["systemctl", "--user", "--machine=vdr@.host", "show",
                           "yavdr-frontend.service", "-p", "LoadState", "-p", "ActiveState",
                           "-p", "UnitFileState", "-p", "SubState"], calls)
            self.assertIn("yavdr-frontend.service", report["vdr_user_services"])
            self.assertNotIn("yavdr-frontend.service", report["services"])
            self.assertTrue(all("--apply" not in c for c in calls))
            self.assertEqual((root / "custom/channels.conf").read_text(), "PRIVATE CHANNELS")

    def test_missing_commands_are_unknown(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = migrate.observe("suite-server", lambda argv: (None, ""), Path(tmp))
        self.assertIsNone(report["packages"]["query_returncode"])
        self.assertEqual(report["vdr_paths"], {})
        self.assertIsNone(report["vdr_identity"]["uid"])
        self.assertIsNone(report["mount_inventory"]["returncode"])


class MigrationPlanTests(unittest.TestCase):
    def report(self, target):
        return {"target": target, "packages": {"query_returncode": 0, "installed": {
                    "vdr-suite-os-htpc": {}, "vdr-suite-os-common": {},
                    "vdr-suite-daemon": {}, "vdr-plugin-suiteosd": {},
                    "vdr-plugin-vaapivideo": {}}},
                "vdr_identity": {"uid": 666, "gid": 666},
                "vdr_paths": {"configuration": {"status": "ambiguous", "candidate": None},
                              "recordings": {"status": "observed", "candidate": "/custom/video"}},
                "paths": {"/etc/vdr": {"exists": True, "kind": "directory"}},
                "plugin_states": {"vaapivideo": "enabled"}, "services": {}}

    def test_classic_simulation_keeps_suite_and_reports_unexpected_removal(self):
        calls = []
        def runner(argv):
            calls.append(argv)
            return 0, "Remv vdr-suite-os-htpc [1]\nRemv vdr-suite-daemon [1]\nSECRET\n"
        result = migrate.profile_plan(self.report("classic-yavdr"), runner)
        self.assertEqual(calls, [["apt-get", "--simulate", *migrate.APT_OPTIONS, "remove", "vdr-suite-os-htpc"]])
        self.assertIn("vdr-suite-daemon", result["retain_suite_packages"])
        self.assertEqual(result["apt_simulation"]["unexpected_removals"], ["vdr-suite-daemon"])
        self.assertNotIn("SECRET", json.dumps(result))

    def test_server_simulates_one_profile_transaction(self):
        calls = []
        result = migrate.profile_plan(self.report("suite-server"),
                                      lambda argv: (calls.append(argv) or 0,
                                                    "Inst vdr-suite-os-server (0.1 local [all])\n"))
        self.assertEqual(calls, [["apt-get", "--simulate", *migrate.APT_OPTIONS, "install",
                                  "vdr-suite-os-server", "vdr-suite-os-htpc-"]])
        self.assertEqual(result["apt_simulation"]["changes"][0]["version"], "0.1")

    def test_same_profile_does_not_invoke_apt(self):
        result = migrate.profile_plan(self.report("suite-htpc"),
                                      lambda argv: self.fail("unexpected command"))
        self.assertEqual(result["apt_simulation"]["status"], "not-needed")

    def test_unknown_installed_state_not_treated_as_known_empty(self):
        report = self.report("suite-server")
        report["packages"]["query_returncode"] = None
        result = migrate.profile_plan(report, lambda argv: self.fail("unexpected command"))
        self.assertEqual(result["apt_simulation"]["status"], "installed-state-unknown")

    def test_classic_draft_uses_only_observed_values(self):
        def runner(argv):
            if argv[0] == "getent":
                return 0, "vdr:x:666:666:private gecos:/home/vdr:/bin/bash"
            return 0, "vdr"
        report = self.report("classic-yavdr")
        result = migrate.classic_settings_draft(report, runner)
        self.assertEqual(result["vdr_overrides"]["recdir"], "/custom/video")
        self.assertEqual(result["vdr_overrides"]["home"], "/home/vdr")
        self.assertNotIn("confdir", result["vdr_overrides"])
        self.assertEqual(result["observed_output_candidate"]["selected_frontend"], "vaapivideo")
        self.assertNotIn("private gecos", json.dumps(result))

    def test_ambiguous_output_and_unobserved_path_not_guessed(self):
        report = self.report("classic-yavdr")
        report["plugin_states"]["softhddevice"] = "static"
        report["vdr_paths"]["recordings"] = {"status": "default-only", "candidate": None}
        result = migrate.classic_settings_draft(report, lambda argv: (1, ""))
        self.assertIsNone(result["observed_output_candidate"])
        self.assertNotIn("recdir", result["vdr_overrides"])


    def test_explicit_package_transition_retains_suite_and_verifies(self):
        report = self.report("suite-server")
        actions = []
        def runner(argv):
            if argv[0] == "apt-get":
                return 0, "Remv vdr-suite-os-htpc [1]\nInst vdr-suite-os-server (1 local [all])\n"
            if argv[0] == "apt-mark":
                return 0, "vdr-suite-os-common\n"
            if argv[0] == "dpkg-query":
                return 0, "".join(name + "\tinstalled\t1\t\t\n" for name in (
                    "vdr-suite-os-server", "vdr-suite-os-common", "vdr-suite-daemon",
                    "vdr-plugin-suiteosd", "vdr-plugin-vaapivideo"))
            self.fail(str(argv))
        result = migrate.apply_profile(report, runner, lambda argv: actions.append(argv) or 0)
        self.assertEqual(result["status"], "profile-packages-transitioned")
        self.assertEqual(actions[0], ["apt-mark", "manual", "vdr-plugin-suiteosd", "vdr-suite-daemon"])
        self.assertEqual(actions[1], ["apt-get", *migrate.APT_OPTIONS, "install",
                                      "vdr-suite-os-server", "vdr-suite-os-htpc-"])

    def test_unexpected_removal_not_applied(self):
        result = migrate.apply_profile(self.report("classic-yavdr"),
            lambda argv: (0, "Remv vdr-suite-os-htpc [1]\nRemv vdr-suite-daemon [1]\n"),
            lambda argv: self.fail("unexpected write"))
        self.assertEqual(result["status"], "profile-transaction-not-verified")

    def test_unparseable_simulation_not_applied(self):
        result = migrate.apply_profile(self.report("suite-server"),
            lambda argv: (0, "unknown output format"),
            lambda argv: self.fail("unexpected write"))
        self.assertEqual(result["status"], "profile-transaction-not-verified")
