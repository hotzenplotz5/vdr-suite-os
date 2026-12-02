import importlib.machinery
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader(
    "tv", str(ROOT / "bin/vdr-suite-os-tv"))
spec = importlib.util.spec_from_loader(loader.name, loader)
tv = importlib.util.module_from_spec(spec)
loader.exec_module(tv)


class TVTests(unittest.TestCase):
    def states(self):
        return {name: "enabled" for name in tv.REQUIRED}

    def runner(self, states, calls, fail=None):
        def run(argv):
            calls.append(argv)
            if argv == ["vdrctl", "status"]:
                rows = ["PLUGIN STATE PRIORITY"]
                rows += [f"{name} {state} 50" for name, state in states.items()]
                return {"returncode": 0, "stdout": "\n".join(rows), "stderr": ""}
            if argv == ["id", "-nG", "vdr"]:
                return {"returncode": 0, "stdout": "vdr video audio", "stderr": ""}
            if argv == fail:
                return {"returncode": 1, "stdout": "", "stderr": "failure"}
            states[argv[2]] = "enabled" if argv[1] == "enable" else "disabled"
            return {"returncode": 0, "stdout": "", "stderr": ""}
        return run

    def test_reference_table_static_and_unknown_preserved(self):
        states = self.states()
        states.update({"osdteletext": "static", "softhddevice": "disabled",
                       "streamdev-server": "enabled", "custom": "enabled"})
        calls = []
        report = tv.inspect(self.runner(states, calls))
        self.assertEqual(report["plan"]["commands"], [])
        self.assertEqual(report["plan"]["static_required"], ["osdteletext"])
        self.assertEqual(report["missing_output_groups"], ["render"])
        self.assertEqual(calls, [["vdrctl", "status"], ["id", "-nG", "vdr"]])

    def test_explicit_transition_is_idempotent(self):
        states = self.states()
        states.update({"vaapivideo": "disabled", "suiteosd": "disabled",
                       "softhddevice": "enabled", "custom": "enabled"})
        calls = []
        runner = self.runner(states, calls)
        report = tv.inspect(runner)
        self.assertEqual(report["plan"]["commands"], [
            ["vdrctl", "enable", "vaapivideo"],
            ["vdrctl", "enable", "suiteosd"],
            ["vdrctl", "disable", "softhddevice"]])
        self.assertEqual(tv.apply(report, runner)["status"], "configured")
        self.assertEqual(states["custom"], "enabled")
        self.assertEqual(tv.apply(tv.inspect(runner), runner)["executed"], [])

    def test_additive_mode_preserves_alternate_without_writes(self):
        states = self.states()
        states.update({"vaapivideo": "disabled", "softhddevice": "enabled"})
        calls = []
        runner = self.runner(states, calls)
        result = tv.apply(tv.inspect(runner), runner, additive=True)
        self.assertEqual(result["status"], "existing-output-preserved")
        self.assertEqual(result["executed"], [])
        self.assertEqual(states["vaapivideo"], "disabled")

    def test_missing_target_does_not_disable_alternate(self):
        states = self.states()
        del states["vaapivideo"]
        states["softhddevice"] = "enabled"
        calls = []
        runner = self.runner(states, calls)
        result = tv.apply(tv.inspect(runner), runner)
        self.assertEqual(result["executed"], [])
        self.assertEqual(states["softhddevice"], "enabled")

    def test_static_alternate_requires_native_configuration_review(self):
        states = self.states()
        states["xineliboutput"] = "static"
        calls = []
        runner = self.runner(states, calls)
        result = tv.apply(tv.inspect(runner), runner)
        self.assertEqual(result["status"], "incomplete-plugin-configuration")
        self.assertEqual(result["executed"], [])

    def test_enable_failure_preserves_alternate(self):
        states = self.states()
        states["vaapivideo"] = "disabled"
        states["softhddevice"] = "enabled"
        calls = []
        runner = self.runner(states, calls, ["vdrctl", "enable", "vaapivideo"])
        result = tv.apply(tv.inspect(runner), runner)
        self.assertEqual(result["status"], "command-failed")
        self.assertEqual(states["softhddevice"], "enabled")
        self.assertNotIn(["vdrctl", "disable", "softhddevice"], calls)

    def test_unavailable_vdrctl_does_not_write(self):
        def fail(argv):
            return {"returncode": None, "stdout": "", "stderr": "missing"}
        report = tv.inspect(fail)
        self.assertEqual(tv.apply(report, fail)["executed"], [])

    def test_parse_status_ignores_non_plugin_rows(self):
        self.assertEqual(tv.parse_status("PLUGIN STATE PRIORITY\n"
                         "vdr static 00\nimage_next enabled 50\n"
                         "not a row\nvaapivideo disabled 50"),
                         {"vdr": "static", "image_next": "enabled",
                          "vaapivideo": "disabled"})


if __name__ == "__main__":
    unittest.main()
