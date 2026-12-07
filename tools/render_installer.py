#!/usr/bin/python3
"""Render interactive Subiquity configuration for a VDR-Suite OS profile."""
import argparse
import json
from pathlib import Path

PROFILES = ("htpc", "server")
PPAS = ("ppa:seahawk1986-hotmail/resolute-main",
        "ppa:seahawk1986-hotmail/vdr-2.8.4",
        "ppa:hotzenplotz5/vdr-suite-daily")


def config(profile):
    if profile not in PROFILES:
        raise ValueError("unknown profile")
    # JSON is a YAML subset. Keep argv arrays, not shell interpolation.
    # No disk layout, disk match, password, identity, or SSH key is supplied.
    # All normal installer screens remain interactive.
    target = ["curtin", "in-target", "--"]
    return {"version": 1, "interactive-sections": ["*"],
            "late-commands": [
                target + ["apt-get", "update"],
                target + ["apt-get", "install", "-y", "software-properties-common"],
                *[target + ["add-apt-repository", "-y", "--no-update", ppa] for ppa in PPAS],
                target + ["apt-get", "update"],
                target + ["apt-get", "install", "-y", "vdr-suite-os-" + profile],
            ]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=PROFILES, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    # Do not silently overwrite an operator's customized installer file.
    with args.output.open("x") as stream:
        json.dump({"autoinstall": config(args.profile)}, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
