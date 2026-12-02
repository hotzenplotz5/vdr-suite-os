import importlib.machinery
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader(
    "first_boot", str(ROOT / "bin/vdr-suite-os-first-boot"))
spec = importlib.util.spec_from_loader(loader.name, loader)
boot = importlib.util.module_from_spec(spec)
loader.exec_module(boot)


class FirstBootTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def runner(self, profiles=("htpc",), fail=None):
        calls = []
        def run(name, args=()):
            calls.append((name, args))
            data = {
                "status": {"installed_profile_packages": ["vdr-suite-os-" + p for p in profiles]},
                "setup": {"status": "inspected", "pending": ["runtime"]},
                "configure": {"media_result": {"/srv/audio": "preserved"}}
            }[name]
            return {"returncode": 1 if name == fail else 0, "data": data}
        return run, calls

    def test_existing_yavdr_is_inspected_only(self):
        marker = self.root / "etc/yavdr/autoinstalled"
        marker.parent.mkdir(parents=True)
        marker.touch()
        run, calls = self.runner()
        report = boot.lifecycle("htpc", run, self.root)
        self.assertEqual(report["status"], "existing-yavdr-preserved")
        self.assertEqual(calls, [("status", ()), ("setup", ("--profile", "htpc"))])

    def test_baseline_never_applies_tv_or_enrollment(self):
        for profile in boot.PROFILES:
            run, calls = self.runner((profile,))
            report = boot.lifecycle(profile, run, self.root)
            self.assertEqual(report["status"], "automatic-baseline-completed")
            self.assertEqual(calls, [("status", ()), ("setup", ("--profile", profile)),
                                     ("configure", ("--create-default-media",))])
            self.assertTrue(report["pending"])

    def test_both_profiles_no_automatic_selection(self):
        run, calls = self.runner(("htpc", "server"))
        self.assertEqual(boot.lifecycle("htpc", run, self.root)["status"],
                         "profile-selection-required")
        self.assertEqual(calls, [("status", ())])

    def test_failed_setup_does_not_write_media(self):
        run, calls = self.runner(fail="setup")
        self.assertEqual(boot.lifecycle("htpc", run, self.root)["status"],
                         "inspection-incomplete")
        self.assertFalse(any(name == "configure" for name, args in calls))

    def test_media_failure_is_reported(self):
        run, calls = self.runner(fail="configure")
        self.assertEqual(boot.lifecycle("htpc", run, self.root)["status"],
                         "media-configuration-failed")

    def test_atomic_report_replacement(self):
        report = {"profile": "htpc", "status": "one"}
        boot.persist(report, self.root)
        report["status"] = "two"
        boot.persist(report, self.root)
        self.assertEqual(json.loads((self.root / "first-boot-htpc.json").read_text()), report)
        self.assertEqual(len(list(self.root.iterdir())), 1)

    def test_concrete_units_packaged_for_helper(self):
        manifest = (ROOT / "debian/vdr-suite-os-config.install").read_text()
        template = (ROOT / "systemd/vdr-suite-os-first-boot@.service").read_text()
        for profile in boot.PROFILES:
            name = "systemd/vdr-suite-os-first-boot@" + profile + ".service"
            self.assertIn(name + " usr/lib/systemd/system/", manifest)
            self.assertEqual((ROOT / name).read_text(), template.replace("%i", profile))

    def test_profile_hooks_schedule_only_on_initial_install(self):
        for profile in boot.PROFILES:
            postinst = (ROOT / ("debian/vdr-suite-os-" + profile + ".postinst")).read_text()
            self.assertIn('[ -z "${2:-}" ]'.replace("\\", ""), postinst)
            self.assertIn("deb-systemd-helper enable vdr-suite-os-first-boot@" + profile, postinst)
            self.assertNotIn("systemctl start", postinst)
            self.assertNotIn("apt-get", postinst)
            postrm = (ROOT / ("debian/vdr-suite-os-" + profile + ".postrm")).read_text()
            self.assertIn("deb-systemd-helper disable vdr-suite-os-first-boot@" + profile, postrm)


if __name__ == "__main__":
    unittest.main()
