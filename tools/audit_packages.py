#!/usr/bin/env python3
"""Read-only APT evidence collection for the proposed Suite OS profiles."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ("vdr-plugin-vaapivideo", "vdr-plugin-softhddevice")


def package_plan(inventory, profile, output_plugin=None, streamdev=False):
    common = inventory["common"]
    packages = common["source_declared"] + common["candidates"]
    local = inventory["profiles"][profile]["candidates"]
    if profile == "htpc":
        selected = output_plugin or inventory["profiles"]["htpc"]["output_preference"]["intel"]
        packages += [selected] + [name for name in local if name not in OUTPUTS]
    elif output_plugin:
        raise ValueError("Headless profile has no primary output plugin")
    else:
        packages += local
    if streamdev:
        packages += inventory["conditional"]
    return list(dict.fromkeys(packages))


def candidate(policy):
    match = re.search(r"^\s*Candidate:\s*(\S+)\s*$", policy, re.MULTILINE)
    return match.group(1) if match and match.group(1) != "(none)" else None


def run(argv):
    try:
        result = subprocess.run(argv, capture_output=True, text=True,
                                env={**os.environ, "LC_ALL": "C"}, check=False)
        return {"argv": argv, "returncode": result.returncode,
                "stdout": result.stdout, "stderr": result.stderr}
    except OSError as exc:
        return {"argv": argv, "returncode": None, "stdout": "", "stderr": str(exc)}


def collect(inventory, profile, output_plugin=None, streamdev=False, runner=run):
    plan = package_plan(inventory, profile, output_plugin, streamdev)
    report = {"schema_version": 1, "profile": profile, "target": inventory["target"],
              "os_release": runner(["cat", "/etc/os-release"]),
              "architecture": runner(["dpkg", "--print-architecture"]),
              "global_policy": runner(["apt-cache", "policy"]),
              "planned_packages": plan, "packages": {},
              "unresolved_features": inventory["unresolved_features"]}
    missing = []
    errors = []
    for name in plan:
        policy = runner(["apt-cache", "policy", name])
        version = candidate(policy["stdout"])
        metadata = runner(["apt-cache", "show", name + "=" + version]) if version else None
        report["packages"][name] = {"candidate": version, "policy": policy, "metadata": metadata}
        if policy["returncode"] != 0:
            errors.append(name)
        elif not version:
            missing.append(name)
        elif metadata["returncode"] != 0:
            errors.append(name)
    report["missing_candidates"] = missing
    report["probe_errors"] = errors
    # Include the complete profile even if a candidate is missing, to retain
    # APT's actual solver diagnostics instead of inventing a smaller profile.
    report["simulation"] = runner(["apt-get", "-s", "install", *plan])
    report["note"] = "Read-only cached APT evidence; not an installation or ABI acceptance."
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("htpc", "server"), required=True)
    parser.add_argument("--output-plugin", choices=OUTPUTS)
    parser.add_argument("--streamdev", action="store_true")
    args = parser.parse_args()
    if args.profile == "server" and args.output_plugin:
        parser.error("--output-plugin applies to htpc only")
    inventory = json.loads((ROOT / "profiles/packages.json").read_text())
    print(json.dumps(collect(inventory, args.profile, args.output_plugin, args.streamdev),
                     indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
