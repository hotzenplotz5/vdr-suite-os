#!/bin/bash
# Host side: no access to real disks; all guest disks are temporary files.
set -euo pipefail
profile="$1"
archive=$(realpath "$2")
case "$profile" in htpc|server) ;; *) exit 2 ;; esac
test -f "$archive/FIXTURE-ONLY"
repo=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
image=ubuntu-26.04-server-cloudimg-amd64.img
base=https://cloud-images.ubuntu.com/releases/resolute/release-20261108
curl --fail --location --retry 3 "$base/SHA256SUMS" -o SHA256SUMS
curl --fail --location --retry 3 "$base/SHA256SUMS.gpg" -o SHA256SUMS.gpg
gpgv --keyring /usr/share/keyrings/ubuntu-cloudimage-keyring.gpg SHA256SUMS.gpg SHA256SUMS
curl --fail --location --retry 3 "$base/$image" -o "$image"
awk -v file="$image" '$2 == file || $2 == "*" file {print}' SHA256SUMS >selected.sha256
test -s selected.sha256
cat selected.sha256
sha256sum --check selected.sha256
qemu-img info "$image"
qemu-img resize "$image" 12G
cp "$repo/tests/integration/vm-provision.sh" "$repo/tests/integration/vm-verify.sh" "$archive/"
genisoimage -quiet -R -J -V SUITEFIXTURE -o fixture.iso "$archive"
cat >user-data <<EOF
#cloud-config
package_update: false
package_upgrade: false
ssh_pwauth: false
apt:
  preserve_sources_list: true
runcmd:
  - [mkdir, -p, /fixture]
  - [mount, -o, ro, -L, SUITEFIXTURE, /fixture]
  - [bash, /fixture/vm-provision.sh, $profile]
power_state:
  mode: reboot
  delay: now
  timeout: 60
  condition: [test, -f, /var/lib/suite-fixture/provisioned]
EOF
printf 'instance-id: suite-fixture-%s\nlocal-hostname: suite-fixture-%s\n' "$profile" "$profile" >meta-data
cloud-localds seed.img user-data meta-data
accel=(-accel tcg -cpu max)
if [ -r /dev/kvm ] && [ -w /dev/kvm ]; then
    accel=(-accel kvm -cpu host)
fi
echo "VM accelerator: ${accel[*]}"
timeout 20m qemu-system-x86_64 "${accel[@]}" -m 3072 -smp 2 \
    -drive "file=$image,format=qcow2,if=virtio" \
    -drive file=seed.img,format=raw,if=virtio,readonly=on \
    -drive file=fixture.iso,format=raw,media=cdrom,readonly=on \
    -nic user,model=virtio-net-pci,restrict=on -display none -serial stdio -monitor none \
    2>&1 | tee "$repo/fixture-vm-$profile.log"
grep -F "FIXTURE_VM_PROVISION_PASS $profile" "$repo/fixture-vm-$profile.log"
grep -F "FIXTURE_VM_BOOT_PASS $profile" "$repo/fixture-vm-$profile.log"
if grep -E "FIXTURE_VM_(PROVISION|BOOT)_FAIL" "$repo/fixture-vm-$profile.log"; then exit 1; fi
