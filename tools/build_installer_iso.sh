#!/bin/bash
# Development remaster: ordinary files only, no disk devices, no USB writing.
set -euo pipefail
if [ "$#" != 5 ]; then
    echo "Usage: $0 PROFILE BASE_ISO SHA256SUMS SHA256SUMS.gpg OUTPUT_ISO" >&2
    exit 2
fi
profile=$1
case "$profile" in htpc|server|combined) ;; *) exit 2 ;; esac
for path in "$2" "$3" "$4"; do test -f "$path"; done
base=$(realpath "$2")
sums=$(realpath "$3")
sig=$(realpath "$4")
output=$(realpath -m "$5")
test ! -e "$output"
test ! -L "$output"
test -d "$(dirname "$output")"
repo=$(cd "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
# Ubuntu package-provided trust anchors; newer ubuntu-keyring separates CD keys.
keyring=/usr/share/keyrings/ubuntu-cdimage-keyring.gpg
if [ ! -f "$keyring" ]; then keyring=/usr/share/keyrings/ubuntu-archive-keyring.gpg; fi
gpgv --keyring "$keyring" "$sig" "$sums"
name=$(basename "$base")
awk -v file="$name" '$2 == file || $2 == "*" file {print}' "$sums" >"$tmp/base.sha256"
test "$(wc -l <"$tmp/base.sha256")" -eq 1
(cd "$(dirname "$base")" && sha256sum --check "$tmp/base.sha256")
cat "$tmp/base.sha256"
xorriso -indev "$base" -report_el_torito plain -report_system_area plain
# Refuse to replace an already customized installer. Base image must be an
# original signed Ubuntu ISO. The signed digest also covers existing files.
xorriso -osirrox on -indev "$base" -extract /md5sum.txt "$tmp/original-md5sum.txt"
# Create writable new manifest; never modify the original ISO.
if [ "$profile" = combined ]; then
    xorriso -osirrox on -indev "$base" -extract /boot/grub/grub.cfg "$tmp/original-grub.cfg"
    python3 "$repo/tools/render_combined_installer.py" --grub "$tmp/original-grub.cfg" \
        --manifest "$tmp/original-md5sum.txt" --output "$tmp"
    grub-script-check "$tmp/grub.cfg"
    maps=(-map "$tmp/grub.cfg" /boot/grub/grub.cfg -map "$tmp/vdr-suite-os" /vdr-suite-os)
else
    python3 "$repo/tools/render_installer.py" --profile "$profile" --output "$tmp/autoinstall.yaml"
    cat "$tmp/original-md5sum.txt" >"$tmp/md5sum.txt"
    (cd "$tmp" && md5sum ./autoinstall.yaml >>md5sum.txt)
    maps=(-map "$tmp/autoinstall.yaml" /autoinstall.yaml)
fi
xorriso -indev "$base" -outdev "$tmp/remastered.iso" \
    "${maps[@]}" -map "$tmp/md5sum.txt" /md5sum.txt \
    -boot_image any replay -commit -end
xorriso -osirrox on -indev "$tmp/remastered.iso" -extract /md5sum.txt "$tmp/readback.md5"
cmp "$tmp/md5sum.txt" "$tmp/readback.md5"
if [ "$profile" = combined ]; then
    xorriso -osirrox on -indev "$tmp/remastered.iso" \
        -extract /boot/grub/grub.cfg "$tmp/readback-grub.cfg" \
        -extract /vdr-suite-os "$tmp/readback-profiles"
    cmp "$tmp/grub.cfg" "$tmp/readback-grub.cfg"
    for p in htpc server; do
        cmp "$tmp/vdr-suite-os/$p.yaml" "$tmp/readback-profiles/$p.yaml"
    done
    grub-script-check "$tmp/readback-grub.cfg"
else
    xorriso -osirrox on -indev "$tmp/remastered.iso" -extract /autoinstall.yaml "$tmp/readback.yaml"
    cmp "$tmp/autoinstall.yaml" "$tmp/readback.yaml"
fi
xorriso -indev "$tmp/remastered.iso" -report_el_torito plain -report_system_area plain
# mv -n may silently skip a target. Require our file to have been moved.
mv -n -- "$tmp/remastered.iso" "$output"
test ! -e "$tmp/remastered.iso"
sha256sum "$output"
echo "INSTALLER_ISO_BUILD_PASS $profile"
