#!/usr/bin/python3
"""CI-only overlay derived from the exact selected combined ISO profile."""
import argparse
import json
from pathlib import Path

SYSTEM_SERIAL = "SUITE_TEST_SYSTEM"
MEDIA_SERIAL = "SUITE_TEST_MEDIA"


def fixture_config(source, profile):
    if profile not in ("htpc", "server"):
        raise ValueError("invalid test profile")
    data = source["autoinstall"].copy()
    if data["interactive-sections"] != ["*"] or "storage" in data or "identity" in data:
        raise ValueError("production profile is not interactive")
    if data["late-commands"][-1][-1] != "vdr-suite-os-" + profile:
        raise ValueError("wrong production profile")
    data.update({
        "interactive-sections": [],
        "refresh-installer": {"update": False},
        "locale": "en_US.UTF-8",
        "keyboard": {"layout": "us"},
        "identity": {"hostname": "suite-install-fixture",
                     "username": "fixture", "password": "!"},
        "ssh": {"install-server": False},
        "apt": {"fallback": "offline-install", "geoip": False},
        "storage": {"layout": {"name": "direct", "match": {"serial": SYSTEM_SERIAL}}},
        "early-commands": [
            ["bash", "-c", "test -b /dev/disk/by-id/virtio-" + SYSTEM_SERIAL +
             " && test -b /dev/disk/by-id/virtio-" + MEDIA_SERIAL +
             " && test -f /cdrom/suite-fixture/FIXTURE-ONLY"],
            ["bash", "-c", "echo FIXTURE_INSTALLER_CONFIG_SELECTED " + profile + " >/dev/ttyS0"],
        ],
        "late-commands": [["bash", "/cdrom/suite-fixture/install-target.sh", profile]],
        "error-commands": [["bash", "-c",
            "echo FIXTURE_INSTALLER_FAIL >/dev/ttyS0; tail -n 100 /var/log/installer/subiquity-server-debug.log >/dev/ttyS0 || true"]],
        "shutdown": "poweroff",
    })
    return {"autoinstall": data}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--profile", choices=("htpc", "server"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with args.output.open("x") as stream:
        json.dump(fixture_config(json.loads(args.source.read_text()), args.profile),
                  stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
