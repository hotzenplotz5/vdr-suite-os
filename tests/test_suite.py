import importlib.machinery
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader(
    "suite_os", str(ROOT / "bin/vdr-suite-os-suite"))
spec = importlib.util.spec_from_loader(loader.name, loader)
suite = importlib.util.module_from_spec(spec)
loader.exec_module(suite)


class SuiteTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        helper = self.root / suite.HELPER.lstrip("/")
        helper.parent.mkdir(parents=True)
        helper.touch()

    def runner(self, state="ENROLLMENT_REQUIRED", daemon="active", fail=False):
        calls = []
        def run(argv):
            calls.append(argv)
            if argv[0] == "dpkg-query":
                if argv[-1] == suite.MUSIC_PACKAGE:
                    return {"returncode": 1, "stdout": ""}
                return {"returncode": 0, "stdout": "ii \t0.14.1"}
            if argv[:2] == ["systemctl", "show"]:
                active = daemon if argv[-1] == "vdr-suite-daemon.service" else "active"
                return {"returncode": 0,
                        "stdout": f"LoadState=loaded\nActiveState={active}\nResult=success"}
            if argv == [suite.HELPER, "--setup-status"]:
                return {"returncode": 0, "stdout": "LOCAL_BACKEND_SETUP=" + state}
            if argv == ["systemctl", "start", suite.FIRST_RUN]:
                return {"returncode": 1 if fail else 0, "stdout": ""}
            raise AssertionError(argv)
        return run, calls

    def test_inventory_does_not_infer_activation_or_music_install(self):
        run, calls = self.runner()
        report = suite.observe(run, self.root)
        self.assertTrue(report["packages"]["vdr-suite-addon-image"]["installed"])
        self.assertFalse(report["packages"][suite.MUSIC_PACKAGE]["installed"])
        self.assertIn("not inspected", report["addon_activation"])
        self.assertFalse(any(c[:2] == ["systemctl", "start"] for c in calls))

    def test_first_run_uses_existing_unit_and_reads_back(self):
        run, calls = self.runner()
        result = suite.first_run(suite.observe(run, self.root), run, self.root)
        self.assertEqual(result["status"], "unit-invocation-completed")
        self.assertIn("after", result)
        self.assertEqual(calls.count(["systemctl", "start", suite.FIRST_RUN]), 1)
        self.assertEqual(result["after"]["local_backend_setup"]["state"],
                         "ENROLLMENT_REQUIRED")

    def test_identity_preserved(self):
        run, calls = self.runner(state="IDENTITY_PRESENT")
        result = suite.first_run(suite.observe(run, self.root), run, self.root)
        self.assertEqual(result["status"], "existing-identity-preserved")
        self.assertFalse(result["requested"])

    def test_missing_daemon_and_unknown_state_defer(self):
        for state, daemon in (("ENROLLMENT_REQUIRED", "inactive"),
                              ("UNEXPECTED_AGENT_STATE", "active")):
            run, calls = self.runner(state=state, daemon=daemon)
            self.assertEqual(suite.first_run(suite.observe(run, self.root), run, self.root)
                             ["status"], "deferred")
            self.assertNotIn(["systemctl", "start", suite.FIRST_RUN], calls)

    def test_unit_failure_reported(self):
        run, calls = self.runner(fail=True)
        self.assertEqual(suite.first_run(suite.observe(run, self.root), run, self.root)
                         ["status"], "unit-invocation-failed")

    def test_missing_helper_not_invoked(self):
        (self.root / suite.HELPER.lstrip("/")).unlink()
        run, calls = self.runner()
        report = suite.observe(run, self.root)
        self.assertIsNone(report["local_backend_setup"]["state"])
        self.assertNotIn([suite.HELPER, "--setup-status"], calls)


if __name__ == "__main__":
    unittest.main()
