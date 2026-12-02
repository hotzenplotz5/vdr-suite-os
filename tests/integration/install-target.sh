#!/bin/bash
# Runs only as a late-command in the isolated installer fixture.
set -euo pipefail
exec >/dev/ttyS0 2>&1
trap 'echo FIXTURE_INSTALLER_LATE_FAIL line $LINENO' ERR
profile="$1"
case "$profile" in htpc|server) ;; *) exit 2 ;; esac
test -f /cdrom/suite-fixture/FIXTURE-ONLY
test -b /dev/disk/by-id/virtio-SUITE_TEST_SYSTEM
test -b /dev/disk/by-id/virtio-SUITE_TEST_MEDIA
mountpoint -q /target
# Check the actual mounted target resolves to the selected virtual system disk.
target_device=$(findmnt -n -o SOURCE /target)
test "$(lsblk -n -o PKNAME "$target_device" | head -n1)" = "$(basename "$(readlink -f /dev/disk/by-id/virtio-SUITE_TEST_SYSTEM)")"
mkdir -p /target/var/tmp/suite-install-fixture
cp -a /cdrom/suite-fixture/. /target/var/tmp/suite-install-fixture/
curtin in-target -- bash /var/tmp/suite-install-fixture/target-provision.sh "$profile"
mkdir -p /target/etc/systemd/system
cat >/target/etc/systemd/system/suite-install-fixture-verify.service <<EOF
[Unit]
Description=Verify installed VDR-Suite OS fixture on first boot
After=vdr-suite-os-first-boot@$profile.service
[Service]
Type=oneshot
ExecStart=/var/tmp/suite-install-fixture/target-verify.sh $profile
TimeoutStartSec=180
[Install]
WantedBy=multi-user.target
EOF
systemctl --root=/target enable suite-install-fixture-verify.service
# Ensure the installed system reports boot evidence on the serial console.
mkdir -p /target/etc/default/grub.d
printf 'GRUB_CMDLINE_LINUX="$GRUB_CMDLINE_LINUX console=ttyS0,115200n8"\n' >/target/etc/default/grub.d/99-suite-install-fixture.cfg
curtin in-target -- update-grub
echo "FIXTURE_INSTALLER_LATE_PASS $profile"
sync
