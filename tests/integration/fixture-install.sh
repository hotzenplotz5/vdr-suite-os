#!/bin/bash
# Real APT/dpkg transactions in an ephemeral container only. No real VDR stack.
set -euo pipefail
test -f /.dockerenv
test -f /fixture/FIXTURE-ONLY
profile="$1"
scenario="$2"
case "$profile:$scenario" in
    htpc:fresh|server:fresh|htpc:classic|htpc:upgrade) ;;
    *) echo "Unsupported fixture scenario" >&2; exit 2 ;;
esac
export DEBIAN_FRONTEND=noninteractive
cat /etc/os-release
dpkg --print-architecture
apt-get update
apt-get install -y --no-install-recommends python3 systemd init-system-helpers
# APT sources are overridden only for the fixture transaction. All external
# multimedia packages resolve exclusively from the temporary local archive.
printf 'deb [trusted=yes] file:/fixture ./\n' >/tmp/suite-fixture.list
apt_fixture() {
    apt-get -o Dir::Etc::sourcelist=/tmp/suite-fixture.list \
        -o Dir::Etc::sourceparts=- "$@"
}
apt_fixture update
# Existing package scripts may use systemd helpers, but no service starts in
# this non-systemd-PID-1 environment.
mkdir -p /etc/vdr/conf.d /srv/audio /var/lib/vdr
printf 'preserve-me\n' >/srv/audio/fixture.txt
chmod 0751 /srv/audio
printf '[vdr]\n--video=/existing-recordings\n' >/etc/vdr/conf.d/06-vdr-recordings.conf
printf 'LIRC.Up KEY_UP\n' >/var/lib/vdr/remote.conf
if [ "$scenario" = classic ]; then
    mkdir -p /etc/yavdr
    touch /etc/yavdr/autoinstalled
fi
profile_pkg="vdr-suite-os-$profile"
unit="/etc/systemd/system/multi-user.target.wants/vdr-suite-os-first-boot@$profile.service"
other=htpc
[ "$profile" = htpc ] && other=server
other_unit="/etc/systemd/system/multi-user.target.wants/vdr-suite-os-first-boot@$other.service"
native=/usr/lib/systemd/system/vdr.service.d/30-vdr-suite-os-htpc.conf
if [ "$scenario" = upgrade ]; then
    # The unmodified historical package has a known enablement failure.
    # Prove the failure, then supply the missing instance only in this test
    # container so we can exercise the upgrade of a configured old package.
    if apt_fixture install -y --no-install-recommends \
        "$profile_pkg=0.1~dev10" vdr-suite-os-common=0.1~dev10 vdr-suite-os-config=0.1~dev10 \
        >/tmp/historical-install.log 2>&1; then
        echo "Historical install succeeded without compatibility repair"
    else
        cat /tmp/historical-install.log
        grep -F 'unable to read vdr-suite-os-first-boot@htpc.service' /tmp/historical-install.log
        cp /usr/lib/systemd/system/vdr-suite-os-first-boot@.service \
           /usr/lib/systemd/system/vdr-suite-os-first-boot@htpc.service
        dpkg --configure -a
        echo "HISTORICAL_FIXTURE_RECOVERY_PASS"
    fi
    test "$(dpkg-query -W -f='${Version}' "$profile_pkg")" = '0.1~dev10'
    test -L "$unit"
    # Honor the operator's disabled unit across the upgrade.
    systemctl --root=/ disable "vdr-suite-os-first-boot@$profile.service"
    test ! -L "$unit"
    apt_fixture install -y --no-install-recommends "$profile_pkg" vdr-suite-os-common vdr-suite-os-config
    # Read the expected version from the actual current fixture build.
    current_debs=()
    for deb in /fixture/"$profile_pkg"_*_all.deb; do
        if [ "$(dpkg-deb -f "$deb" Version)" != '0.1~dev10' ]; then
            current_debs+=("$deb")
        fi
    done
    test "${#current_debs[@]}" -eq 1
    expected_version="$(dpkg-deb -f "${current_debs[0]}" Version)"
    dpkg --compare-versions "$expected_version" gt '0.1~dev10'
    for package in "$profile_pkg" vdr-suite-os-common vdr-suite-os-config; do
        test "$(dpkg-query -W -f='${Version}' "$package")" = "$expected_version"
    done
    echo "UPGRADE_VERSION_VERIFIED $expected_version"
    test ! -L "$unit"
    echo "UPGRADE_DISABLED_INSTANCE_PRESERVED"
    # Restore the deliberately disabled test instance before normal assertions.
    systemctl --root=/ enable "vdr-suite-os-first-boot@$profile.service"
else
    apt_fixture install -y --no-install-recommends "$profile_pkg"
fi
dpkg-query -W -f='${Package} ${Version} ${db:Status-Abbrev}\n' 'vdr-suite-os-*'
test -L "$unit"
test -e "$unit"
test ! -L "$other_unit"
test "$(dpkg-query -W -f='${Version}' vdr-suite-daemon)" = '99:0~suiteosfixture1'
test "$(dpkg-query -W -f='${Version}' vdr-suite-addon-image)" = '99:0~suiteosfixture1'
test "$(dpkg-query -W -f='${Version}' vdr-suite-addon-media-tools)" = '99:0~suiteosfixture1'
if [ "$profile" = htpc ]; then
    test -f "$native"
    for package in vdr-plugin-mp3 vdr-plugin-image-next vdr-plugin-suiteosd \
        vdr-plugin-web cefbrowser remotetranscode; do
        test "$(dpkg-query -W -f='${Version}' "$package")" = '99:0~suiteosfixture1'
    done
else
    test ! -e "$native"
    for package in vdr-plugin-vaapivideo cefbrowser; do
        if dpkg-query -W -f='${db:Status-Abbrev}' "$package" 2>/dev/null | grep -q '^ii'; then
            echo "Unexpected native package in server profile: $package" >&2
            exit 1
        fi
    done
fi
test "$(dpkg --audit)" = ""
# Exercise actual installed command, not mock imports. The dummy VDR package
# owns no user or config; provide the test-only service account explicitly.
getent passwd vdr >/dev/null || useradd --system --user-group --home-dir /var/lib/vdr vdr
mkdir -p /var/lib/vdr-suite-os
chmod 0700 /var/lib/vdr-suite-os
for iteration in 1 2; do
    vdr-suite-os-first-boot --profile "$profile"
    python3 - "$profile" "$scenario" <<'PY'
import json
import sys
from pathlib import Path
p, s = sys.argv[1:]
data = json.loads(Path("/var/lib/vdr-suite-os/first-boot-" + p + ".json").read_text())
assert data["status"] == ("existing-yavdr-preserved" if s == "classic"
                          else "automatic-baseline-completed"), data
if s == "classic":
    assert not Path("/srv/picture").exists()
else:
    for name in ("audio", "video", "picture"):
        assert Path("/srv", name).is_dir()
PY
    test "$(cat /srv/audio/fixture.txt)" = preserve-me
    test "$(stat -c '%a' /srv/audio)" = 751
    test "$(cat /var/lib/vdr/remote.conf)" = 'LIRC.Up KEY_UP'
    grep -Fx -- '--video=/existing-recordings' /etc/vdr/conf.d/06-vdr-recordings.conf
done
# Real removal and purge, not autoremove: retain dependencies and user data.
apt_fixture remove -y "$profile_pkg"
test ! -L "$unit"
test ! -e "$native"
apt_fixture purge -y "$profile_pkg"
test -f /srv/audio/fixture.txt
test -f /var/lib/vdr/remote.conf
apt_fixture install -y --no-install-recommends "$profile_pkg"
test -L "$unit"
test -e "$unit"
test "$(dpkg --audit)" = ""
test "$(cat /srv/audio/fixture.txt)" = preserve-me
echo "FIXTURE_INSTALL_PASS $profile $scenario"
