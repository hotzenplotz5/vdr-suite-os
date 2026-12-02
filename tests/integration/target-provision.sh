#!/bin/bash
# Executed in /target using curtin, not on the host.
set -euo pipefail
profile="$1"
case "$profile" in htpc|server) ;; *) exit 2 ;; esac
cd /var/tmp/suite-install-fixture
test -f FIXTURE-ONLY
export DEBIAN_FRONTEND=noninteractive
printf 'deb [trusted=yes] file:/var/tmp/suite-install-fixture ./\n' >/tmp/suite-install-fixture.list
apt_fixture() {
    apt-get -o Dir::Etc::sourcelist=/tmp/suite-install-fixture.list \
        -o Dir::Etc::sourceparts=- "$@"
}
apt_fixture update
apt_fixture install -y --no-install-recommends "vdr-suite-os-$profile"
test "$(dpkg --audit)" = ""
test "$(dpkg-query -W -f='${Version}' vdr)" = '99:0~suiteosfixture1'
getent passwd vdr >/dev/null || useradd --system --user-group --home-dir /var/lib/vdr vdr
mkdir -p /etc/vdr/conf.d /var/lib/vdr /srv/audio
printf 'preserve-me\n' >/srv/audio/fixture.txt
chmod 0751 /srv/audio
printf '[vdr]\n--video=/existing-recordings\n' >/etc/vdr/conf.d/06-vdr-recordings.conf
printf 'LIRC.Up KEY_UP\n' >/var/lib/vdr/remote.conf
# Empty dependencies cannot run VDR. Test-only stand-ins remain explicitly labelled.
for service in vdr vdr-suite-daemon; do
    cat >"/etc/systemd/system/$service.service" <<EOF
[Unit]
Description=EMPTY CI fixture stand-in for $service
[Service]
Type=exec
ExecStart=/usr/bin/sleep infinity
[Install]
WantedBy=multi-user.target
EOF
    systemctl --root=/ enable "$service.service"
done
if [ "$profile" = htpc ]; then
    cat >/usr/local/bin/vdrctl <<'EOF'
#!/bin/sh
[ "$#" = 1 ] && [ "$1" = status ] || exit 1
for plugin in vaapivideo suiteosd suitebridge epgsearch tvscraper mp3 image_next web osdteletext; do
    printf '%s enabled 50\n' "$plugin"
done
EOF
    chmod 0755 /usr/local/bin/vdrctl
fi
systemctl --root=/ is-enabled "vdr-suite-os-first-boot@$profile.service"
test ! -e "/var/lib/vdr-suite-os/first-boot-$profile.json"
