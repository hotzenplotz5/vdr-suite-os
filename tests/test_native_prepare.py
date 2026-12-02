import importlib.machinery
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader(
    "native_prepare", str(ROOT / "bin/vdr-suite-os-native-prepare"))
spec = importlib.util.spec_from_loader(loader.name, loader)
native = importlib.util.module_from_spec(spec)
loader.exec_module(native)


class NativePrepareTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.state = self.root / "state"
        self.state.mkdir()
        self.calls = []
        self.groups = ["vdr", "video", "custom"]

    def runner(self, name, args=(), alternate=False, intel=True, fail_apply=False):
        self.calls.append((name, args))
        data = {
            "status": {"installed_profile_packages": ["vdr-suite-os-htpc"]},
            "hardware": {"suggestions": {"output_candidate":
                         "vdr-plugin-vaapivideo" if intel else None}},
            "tv": {"status_query": {"returncode": 0},
                   "plugin_states": {"vaapivideo": "disabled"},
                   "plan": {"commands": [["vdrctl", "disable", "softhddevice"]]
                            if alternate else [["vdrctl", "enable", "vaapivideo"]],
                            "missing_plugins": [], "static_output_conflicts": []},
                   "apply_result": {"status": "command-failed" if fail_apply else "configured"}}
        }[name]
        return {"returncode": 1 if fail_apply and args == ("--apply", "--additive") else 0,
                "data": data}

    def cmd(self, argv):
        self.calls.append(tuple(argv))
        if argv[0] == "id":
            return {"returncode": 0, "stdout": " ".join(self.groups)}
        if argv[0] == "getent":
            return {"returncode": 0, "stdout": ""}
        if argv[0] == "usermod":
            self.groups += argv[3].split(",")
            return {"returncode": 0, "stdout": ""}
        raise AssertionError(argv)

    def prepare(self, **kw):
        return native.prepare(self.root, self.state,
                              lambda n, a=(): self.runner(n, a, **kw), self.cmd)

    def test_groups_added_without_removing_existing_and_tv_applied(self):
        report = self.prepare()
        self.assertEqual(report["status"], "prepared")
        self.assertEqual(set(self.groups), {"vdr", "video", "render", "audio", "custom"})
        self.assertIn(("tv", ("--apply", "--additive")), self.calls)
        native.persist(report, self.state)
        self.calls.clear()
        self.assertEqual(self.prepare()["status"], "already-prepared")
        self.assertEqual(self.calls, [])

    def test_classic_yavdr_untouched(self):
        marker = self.root / "etc/yavdr/autoinstalled"
        marker.parent.mkdir(parents=True)
        marker.touch()
        self.assertEqual(self.prepare()["status"], "existing-yavdr-preserved")
        self.assertEqual(self.calls, [])

    def test_existing_output_preserved(self):
        self.assertEqual(self.prepare(alternate=True)["status"], "existing-output-preserved")
        self.assertNotIn(("tv", ("--apply", "--additive")), self.calls)
        self.assertFalse(any(c[0] == "usermod" for c in self.calls))

    def test_non_intel_no_changes(self):
        self.assertEqual(self.prepare(intel=False)["status"], "intel-output-not-observed")
        self.assertFalse(any(c[0] == "usermod" for c in self.calls))

    def test_failure_does_not_mark_completion(self):
        report = self.prepare(fail_apply=True)
        self.assertEqual(report["status"], "native-configuration-incomplete")
        native.persist(report, self.state)
        self.assertFalse((self.state / native.MARKER).exists())

    def test_existing_groups_no_usermod(self):
        self.groups.extend(["render", "audio"])
        self.assertEqual(self.prepare()["status"], "prepared")
        self.assertFalse(any(c[0] == "usermod" for c in self.calls))

    def test_htpc_only_unit_orders_before_vdr(self):
        unit = (ROOT / "systemd/vdr-suite-os-native-prepare.service").read_text()
        dropin = (ROOT / "systemd/vdr.service.d/30-vdr-suite-os-htpc.conf").read_text()
        self.assertIn("Before=vdr.service", unit)
        self.assertIn("Wants=vdr-suite-os-native-prepare.service", dropin)
        self.assertNotIn("Requires=", dropin)
        self.assertIn("native-prepare.service", (ROOT / "debian/vdr-suite-os-htpc.install").read_text())


if __name__ == "__main__":
    unittest.main()
