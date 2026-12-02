#!/usr/bin/python3
"""Build a disposable APT fixture archive from real OS binary dependencies.

External multimedia packages are EMPTY test fixtures. Never upload this archive.
"""
import argparse
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

PROFILES = ("config", "common", "htpc", "server")
REAL_SYSTEM = {"python3", "init-system-helpers"}
VERSION = "99:0~suiteosfixture1"


def check_output(*args):
    return subprocess.check_output(args, text=True).strip()


def external_dependencies(debs):
    names = set()
    for deb in debs:
        depends = check_output("dpkg-deb", "-f", str(deb), "Depends")
        for entry in depends.split(","):
            match = re.fullmatch(r"\s*([a-z0-9][a-z0-9+.-]*)(?:\s+\([^()]+\))?\s*", entry)
            if not match:
                raise ValueError(f"unhandled dependency expression: {entry!r}")
            name = match.group(1)
            if not name.startswith("vdr-suite-os-") and name not in REAL_SYSTEM:
                if "(" in entry:
                    raise ValueError(f"fixture cannot establish version compatibility: {entry!r}")
                names.add(name)
    return sorted(names)


def build(source, archive, version, previous_version=None):
    source, archive = Path(source), Path(archive)
    archive.mkdir(parents=True, exist_ok=False)
    debs = [source / f"vdr-suite-os-{p}_{version}_all.deb" for p in PROFILES]
    if previous_version:
        debs += [source / f"vdr-suite-os-{p}_{previous_version}_all.deb" for p in PROFILES]
    for deb in debs:
        shutil.copy2(deb, archive / deb.name)
    names = external_dependencies(debs)
    with tempfile.TemporaryDirectory() as temp:
        for name in names:
            staging = Path(temp) / name
            (staging / "DEBIAN").mkdir(parents=True)
            (staging / "DEBIAN/control").write_text(
                f"Package: {name}\nVersion: {VERSION}\nArchitecture: all\n"
                "Maintainer: Test fixture <noreply@github.com>\n"
                "Section: misc\nPriority: optional\n"
                "Description: EMPTY VDR-Suite OS test dependency, never publish\n"
                " Not a working runtime or substitute for a real package.\n")
            subprocess.run(["dpkg-deb", "--build", "--root-owner-group",
                            str(staging), str(archive / (name + "_fixture_all.deb"))],
                           check=True)
    (archive / "FIXTURE-ONLY").write_text("\n".join(names) + "\n")
    with (archive / "Packages").open("w") as stream:
        subprocess.run(["dpkg-scanpackages", "--multiversion", ".", "/dev/null"],
                       cwd=archive, stdout=stream, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--previous-version")
    args = parser.parse_args()
    build(args.source, args.archive, args.version, args.previous_version)


if __name__ == "__main__":
    main()
