import importlib.machinery
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader(
    "setup_os", str(ROOT / "bin/vdr-suite-os-setup"))
spec = importlib.util.spec_from_loader(loader.name, loader)
setup = importlib.util.module_from_spec(spec)
loader.exec_module(setup)


class SetupTests(unittest.TestCase):
    def runner(self, profiles=("htpc",), fail=None, missing=False):
        calls = []
        def run(name, args=()):
            calls.append((name, args))
            data = {}
            if name == "status":
                data["installed_profile_packages"] = ["vdr-suite-os-" + p for p in profiles]
            if name == "suite":
                data = {"first_run": {"status": "unit-invocation-completed"}}
            if name == "tv":
                data = {"status_query": {"returncode": 0},
                        "plugin_states": {"vaapivideo": "enabled"},
                        "plan": {"missing_plugins": ["suiteosd"] if missing else [],
                                 "static_output_conflicts": []},
                        "apply_result": {"status": "configured"}}
            return {"returncode": 1 if (name, args) == fail else 0,
                    "data": data, "error": None}
        return run, calls

    def test_inferred_htpc_read_only(self):
        run, calls = self.runner()
        report = setup.setup(runner=run)
        self.assertEqual(report["status"], "inspected")
        self.assertEqual(report["profile"], "htpc")
        self.assertEqual(calls, [("status", ()), ("hardware", ("--profile", "htpc")),
                                 ("configure", ()), ("suite", ()), ("tv", ())])
        self.assertFalse(report["operations"])

    def test_server_never_calls_tv(self):
        run, calls = self.runner(("server",))
        report = setup.setup(apply=True, runner=run)
        self.assertEqual(report["status"], "implemented-steps-completed")
        self.assertFalse(any(name == "tv" for name, args in calls))
        self.assertEqual(calls[-2:], [("configure", ("--create-default-media",)),
                                     ("suite", ("--first-run",))])
        self.assertTrue(report["pending"])

    def test_htpc_apply_orders_media_then_plugins(self):
        run, calls = self.runner()
        report = setup.setup(apply=True, runner=run)
        self.assertEqual(report["status"], "implemented-steps-completed")
        self.assertEqual(calls[-3:], [("configure", ("--create-default-media",)),
                                     ("tv", ("--apply",)), ("suite", ("--first-run",))])
        self.assertEqual(len(report["operations"]), 3)

    def test_missing_plugins_do_not_modify_host(self):
        run, calls = self.runner(missing=True)
        report = setup.setup(apply=True, runner=run)
        self.assertEqual(report["status"], "incomplete-plugin-configuration")
        self.assertFalse(report["operations"])

    def test_media_failure_skips_tv_write(self):
        run, calls = self.runner(fail=("configure", ("--create-default-media",)))
        report = setup.setup(apply=True, runner=run)
        self.assertEqual(report["status"], "media-configuration-failed")
        self.assertNotIn(("tv", ("--apply",)), calls)

    def test_tv_failure_reports_completed_media_step(self):
        run, calls = self.runner(fail=("tv", ("--apply",)))
        report = setup.setup(apply=True, runner=run)
        self.assertEqual(report["status"], "tv-configuration-incomplete")
        self.assertEqual(len(report["operations"]), 2)

    def test_first_run_failure_preserves_prior_operation_report(self):
        run, calls = self.runner(fail=("suite", ("--first-run",)))
        report = setup.setup(apply=True, runner=run)
        self.assertEqual(report["status"], "suite-first-run-incomplete")
        self.assertEqual(len(report["operations"]), 3)

    def test_no_profile_or_both_do_not_guess(self):
        for profiles in ((), ("htpc", "server")):
            run, calls = self.runner(profiles)
            report = setup.setup(apply=True, runner=run)
            self.assertEqual(report["status"], "profile-not-determined")
            self.assertEqual(calls, [("status", ())])

    def test_explicit_report_without_installed_profile(self):
        run, calls = self.runner(())
        self.assertEqual(setup.setup("server", runner=run)["status"], "inspected")
        self.assertEqual(setup.setup("server", True, runner=run)["status"],
                         "profile-package-not-installed")

    def test_failed_diagnostic_skips_apply(self):
        run, calls = self.runner(fail=("hardware", ("--profile", "htpc")))
        report = setup.setup(apply=True, runner=run)
        self.assertEqual(report["status"], "inspection-incomplete")
        self.assertFalse(report["operations"])


if __name__ == "__main__":
    unittest.main()
