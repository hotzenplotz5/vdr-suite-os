import json
from pathlib import Path
import unittest

from tools.audit_packages import candidate, collect, package_plan

INVENTORY = json.loads((Path(__file__).resolve().parents[1] /
                        "profiles/packages.json").read_text())


class AuditTests(unittest.TestCase):
    def test_complete_addons_both_profiles(self):
        for profile in ("htpc", "server"):
            plan = package_plan(INVENTORY, profile)
            for name in INVENTORY["common"]["source_declared"]:
                self.assertIn(name, plan)
            self.assertEqual(len(plan), len(set(plan)))

    def test_output_choice(self):
        default = package_plan(INVENTORY, "htpc")
        alternate = package_plan(INVENTORY, "htpc", "vdr-plugin-softhddevice")
        headless = package_plan(INVENTORY, "server")
        self.assertIn("vdr-plugin-vaapivideo", default)
        self.assertNotIn("vdr-plugin-softhddevice", default)
        self.assertIn("vdr-plugin-softhddevice", alternate)
        self.assertNotIn("vdr-plugin-vaapivideo", alternate)
        self.assertNotIn("vdr-plugin-vaapivideo", headless)
        self.assertNotIn("vdr-plugin-suiteosd", headless)
        with self.assertRaises(ValueError):
            package_plan(INVENTORY, "server", "vdr-plugin-vaapivideo")

    def test_streamdev_optional(self):
        name = "vdr-plugin-streamdev-server"
        self.assertNotIn(name, package_plan(INVENTORY, "htpc"))
        self.assertIn(name, package_plan(INVENTORY, "htpc", streamdev=True))

    def test_native_image_and_legacy_exclusions(self):
        plan = package_plan(INVENTORY, "htpc")
        self.assertIn("vdr-plugin-image-next", plan)
        self.assertNotIn("vdr-plugin-image", plan)
        self.assertIn("vdr-suite-addon-image", plan)
        self.assertIn("vdrctl", plan)
        for name in INVENTORY["excluded_from_default"]:
            self.assertNotIn(name, plan)
            self.assertNotIn(name, package_plan(INVENTORY, "server"))

    def test_candidate(self):
        self.assertEqual(candidate("vdr:\n  Installed: (none)\n  Candidate: 2:2.8.3-1\n"), "2:2.8.3-1")
        self.assertIsNone(candidate("  Candidate: (none)\n"))
        self.assertIsNone(candidate(""))

    def test_missing_and_failed_probes_remain_visible(self):
        def fake(argv):
            out, code = "", 0
            if argv[:2] == ["apt-cache", "policy"] and len(argv) == 3:
                if argv[2] == "vdr-suite-addon-image":
                    out = "  Candidate: (none)\n"
                elif argv[2] == "nginx":
                    code = 100
                else:
                    out = "  Candidate: 1.0\n"
            if argv[:3] == ["apt-get", "-s", "install"]:
                code = 100
            return {"argv": argv, "stdout": out, "stderr": "", "returncode": code}

        report = collect(INVENTORY, "htpc", runner=fake)
        self.assertIn("vdr-suite-addon-image", report["missing_candidates"])
        self.assertIn("nginx", report["probe_errors"])
        self.assertIn("vdr-suite-addon-image", report["simulation"]["argv"])
        self.assertEqual(report["simulation"]["returncode"], 100)


if __name__ == "__main__":
    unittest.main()
