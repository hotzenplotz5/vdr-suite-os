#!/bin/bash
# Runs exclusively in a disposable cloud-image fixture VM via cloud-init.
set -euo pipefail
exec > >(tee -a /var/log/suite-fixture-provision.log >/dev/ttyS0) 2>&1
trap 'rc=$?; echo "FIXTURE_VM_PROVISION_FAIL $rc"; systemctl poweroff --no-block; exit "$rc"' ERR
test -f /fixture/FIXTURE-ONLY
profile="$1"
case "$profile" in htpc|server) ;; *) exit 2 ;; esac
export DEBIAN_FRONTEND=noninteractive
cat /etc/os-release
test "$(dpkg --print-architecture)" = amd64
printf 'deb [trusted=yes] file:/fixture ./\n' >/tmp/suite-fixture.list
apt_fixture() {
    apt-get -o Dir::Etc::sourcelist=/tmp/suite-fixture.list \
        -o Dir::Etc::sourceparts=- "$@"
}
apt_fixture update
apt_fixture install -y --no-install-recommends "vdr-suite-os-$profile"
test "$(dpkg --audit)" = ""
test "$(dpkg-query -W -f='${Version}' vdr)" = '99:0~suiteosfixture1'
test "$(dpkg-query -W -f='${Version}' vdr-suite-daemon)" = '99:0~suiteosfixture1'
# Empty fixture packages have no users, services or plugins. Provide explicitly
# labelled stand-ins only inside the VM; all OS package units remain untouched.
getent passwd vdr >/dev/null || useradd --system --user-group --home-dir /var/lib/vdr vdr
mkdir -p /etc/vdr/conf.d /var/lib/vdr /srv/audio /usr/local/bin /var/lib/suite-fixture
printf 'preserve-me\n' >/srv/audio/fixture.txt
chmod 0751 /srv/audio
printf '[vdr]\n--video=/existing-recordings\n' >/etc/vdr/conf.d/06-vdr-recordings.conf
printf 'LIRC.Up KEY_UP\n' >/var/lib/vdr/remote.conf
for service in vdr vdr-suite-daemon; do
    cat >"/etc/systemd/system/$service.service" <<EOF
[Unit]
Description=EMPTY CI fixture stand-in for $service
[Service]
Type=simple
ExecStart=/usr/bin/sleep infinity
[Install]
WantedBy=multi-user.target
EOF
    systemctl enable "$service.service"
done
cat >/usr/local/bin/vdrctl <<'EOF'
#!/bin/sh
[ "$1" = status ] || exit 1
printf '%s\n' 'vaapivideo enabled 50' 'suiteosd enabled 50' 'suitebridge enabled 50'
EOF
chmod 0755 /usr/local/bin/vdrctl
cat /proc/sys/kernel/random/boot_id >/var/lib/suite-fixture/initial-boot-id
printf '%s\n' "$profile" >/var/lib/suite-fixture/profile
install -m 0755 /fixture/vm-verify.sh /usr/local/bin/suite-fixture-verify
cat >/etc/systemd/system/suite-fixture-verify.service <<EOF
[Unit]
Description=Verify actual VDR-Suite OS fixture boot
After=vdr.service vdr-suite-daemon.service vdr-suite-os-first-boot@$profile.service vdr-suite-os-home.service
[Service]
Type=oneshot
ExecStart=/usr/local/bin/suite-fixture-verify
TimeoutStartSec=180
[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable suite-fixture-verify.service
systemctl is-enabled "vdr-suite-os-first-boot@$profile.service"
touch /var/lib/suite-fixture/provisioned
echo "FIXTURE_VM_PROVISION_PASS $profile"
