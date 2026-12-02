#!/bin/bash
# CI-only full installer test. All disks are generated files in a temporary directory.
set -euo pipefail
profile="$1"
iso=$(realpath "$2")
archive=$(realpath "$3")
case "$profile" in htpc|server) ;; *) exit 2 ;; esac
test -f "$iso"
test -f "$archive/FIXTURE-ONLY"
repo=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
mkdir fixture
cp -a "$archive/." fixture/
cp "$repo/tests/integration/"{install-target,target-provision,target-verify}.sh fixture/
xorriso -osirrox on -indev "$iso" \
    -extract "/vdr-suite-os/$profile.yaml" original.yaml \
    -extract /casper/vmlinuz vmlinuz -extract /casper/initrd initrd \
    -extract /md5sum.txt original.md5
python3 "$repo/tests/integration/render_install_fixture.py" --source original.yaml --profile "$profile" --output fixture-profile.yaml
# Update media checksums for modified/additional files. The production ISO is never changed.
python3 - "$repo" "$profile" <<'PY'
import hashlib
from pathlib import Path
import sys
sys.path.insert(0, str(Path(sys.argv[1]) / "tools"))
from render_combined_installer import manifest
files = {"vdr-suite-os/" + sys.argv[2] + ".yaml": Path("fixture-profile.yaml")}
files.update({"suite-fixture/" + p.name: p for p in Path("fixture").iterdir() if p.is_file()})
hashes = {name: hashlib.md5(p.read_bytes(), usedforsecurity=False).hexdigest() for name,p in files.items()}
Path("md5sum.txt").write_text(manifest(Path("original.md5").read_text(), hashes))
PY
xorriso -indev "$iso" -outdev fixture-only.iso \
    -map fixture-profile.yaml "/vdr-suite-os/$profile.yaml" \
    -map fixture /suite-fixture -map md5sum.txt /md5sum.txt \
    -boot_image any replay -commit -end
# Entire second disk is a real filesystem populated with test media. It is
# writable in QEMU so a wrong disk selection cannot be hidden by read-only flags.
mkdir -p media-content/recordings media-content/music media-content/pictures
printf 'recording fixture\n' >media-content/recordings/00001.ts
printf 'music fixture\n' >media-content/music/song.mp3
printf 'picture fixture\n' >media-content/pictures/photo.jpg
truncate -s 256M media.raw
mkfs.ext4 -q -F -L SUITE_MEDIA -d media-content media.raw
sha256sum media.raw >media.before
qemu-img create -f qcow2 system.qcow2 24G
accel=tcg
if [ -r /dev/kvm ] && [ -w /dev/kvm ]; then accel=kvm; fi
common=(-accel "$accel" -m 4096 -smp 2 -nic none -display none -monitor none -serial stdio
        -drive if=none,id=sys,file=system.qcow2,format=qcow2
        -device virtio-blk-pci,drive=sys,serial=SUITE_TEST_SYSTEM
        -drive if=none,id=media,file=media.raw,format=raw
        -device virtio-blk-pci,drive=media,serial=SUITE_TEST_MEDIA)
# Direct kernel boot is deliberate here: actual GRUB firmware tests are separate.
# The explicit unattended flag applies ONLY to this temporary CI overlay.
timeout 35m qemu-system-x86_64 "${common[@]}" -no-reboot \
    -drive file=fixture-only.iso,media=cdrom,format=raw,readonly=on \
    -kernel vmlinuz -initrd initrd \
    -append "autoinstall subiquity.autoinstallpath=/cdrom/vdr-suite-os/$profile.yaml console=ttyS0,115200n8 ---" \
    2>&1 | tee "$repo/fixture-installer-$profile.log"
grep -F "FIXTURE_INSTALLER_CONFIG_SELECTED $profile" "$repo/fixture-installer-$profile.log"
grep -F "FIXTURE_INSTALLER_LATE_PASS $profile" "$repo/fixture-installer-$profile.log"
if grep -E 'FIXTURE_INSTALLER_(FAIL|LATE_FAIL)' "$repo/fixture-installer-$profile.log"; then exit 1; fi
sha256sum --check media.before
echo "FIXTURE_INSTALLER_MEDIA_UNCHANGED_AFTER_INSTALL $profile"
# Boot from the installed virtual disk with no installer medium or kernel override.
timeout 15m qemu-system-x86_64 "${common[@]}" -boot order=c,strict=on -no-reboot \
    2>&1 | tee "$repo/fixture-installed-$profile.log"
grep -F "FIXTURE_INSTALLED_BOOT_PASS $profile" "$repo/fixture-installed-$profile.log"
if grep -F 'FIXTURE_INSTALLED_BOOT_FAIL' "$repo/fixture-installed-$profile.log"; then exit 1; fi
sha256sum --check media.before
echo "FIXTURE_INSTALLER_END_TO_END_PASS $profile"
