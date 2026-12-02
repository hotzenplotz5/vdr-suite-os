import importlib.machinery
import importlib.util
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
INV = json.loads((ROOT / "profiles/packages.json").read_text())


def package_dependencies():
    result = {}
    for stanza in (ROOT / "debian/control").read_text().split("\n\n"):
        match = re.search(r"^Package: (\S+)", stanza, re.M)
        if not match:
            continue
        deps = re.search(r"^Depends: (.*(?:\n [^\n]*)*)", stanza, re.M)
        result[match.group(1)] = {
            item.strip().split()[0] for item in deps.group(1).split(",")
            if item.strip()
        }
    return result


class DebianProfiles(unittest.TestCase):
    def test_inventory_matches_manifests(self):
        deps = package_dependencies()
        common = set(INV["common"]["source_declared"] + INV["common"]["candidates"])
        tv = set(INV["profiles"]["htpc"]["candidates"]) - {"vdr-plugin-softhddevice"}
        self.assertEqual(deps["vdr-suite-os-common"],
                         common | {"vdr-suite-os-config", "${misc:Depends}"})
        self.assertEqual(deps["vdr-suite-os-htpc"],
                         tv | {"vdr-suite-os-common", "${misc:Depends}", "init-system-helpers"})
        self.assertEqual(deps["vdr-suite-os-server"],
                         {"vdr-suite-os-common", "${misc:Depends}", "init-system-helpers"})

    def test_no_explicit_legacy_or_streamdev(self):
        deps = package_dependencies()
        all_deps = set().union(*deps.values())
        self.assertFalse(all_deps.intersection(INV["excluded_from_default"]))
        self.assertNotIn("vdr-plugin-streamdev-server", all_deps)
        self.assertIn("vdr-plugin-image-next", all_deps)

    def test_status_command_reports_both_profiles_without_mutation(self):
        loader = importlib.machinery.SourceFileLoader(
            "os_status", str(ROOT / "bin/vdr-suite-os-status"))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        module = importlib.util.module_from_spec(spec)
        loader.exec_module(module)
        calls = []
        def fake(argv):
            calls.append(argv)
            return {"returncode": 0, "stdout": "ii  0.1", "stderr": ""}
        report = module.collect(runner=fake, paths=[])
        self.assertEqual(report["installed_profile_packages"],
                         list(module.PROFILE_PACKAGES))
        self.assertTrue(all(c[0] in {"dpkg-query", "systemctl"} for c in calls))
        self.assertTrue(all(c[1] == "is-active" for c in calls if c[0] == "systemctl"))


if __name__ == "__main__":
    unittest.main()
