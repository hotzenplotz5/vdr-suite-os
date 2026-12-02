#!/bin/bash
set -euo pipefail
exec >/dev/ttyS0 2>&1
finish() {
    rc=$?
    if [ "$rc" != 0 ]; then
        echo "FIXTURE_INSTALLED_BOOT_FAIL $rc"
        journalctl -b --no-pager -n 100 || true
    fi
    sync
    systemctl --no-block poweroff
}
trap finish EXIT
profile="$1"
test "$(cat /proc/1/comm)" = systemd
test -f /var/tmp/suite-install-fixture/FIXTURE-ONLY
test "$(dpkg --audit)" = ""
test "$(dpkg-query -W -f='${db:Status-Status}' "vdr-suite-os-$profile")" = installed
other=htpc
if [ "$profile" = htpc ]; then other=server; fi
if dpkg-query -W -f='${db:Status-Status}' "vdr-suite-os-$other" 2>/dev/null | grep -Fx installed; then exit 1; fi
test "$(dpkg-query -W -f='${Version}' vdr-suite-daemon)" = '99:0~suiteosfixture1'
systemctl is-active --quiet vdr.service
systemctl is-active --quiet vdr-suite-daemon.service
unit="vdr-suite-os-first-boot@$profile.service"
test "$(systemctl show "$unit" -p Result --value)" = success
test "$(systemctl show "$unit" -p ExecMainStartTimestampMonotonic --value)" -gt 0
test "$(systemctl show "$unit" -p ExecMainStatus --value)" = 0
journalctl -b -u "$unit" --no-pager
python3 - "$profile" <<'PY'
import json
import sys
from pathlib import Path
p = sys.argv[1]
r = json.loads(Path("/var/lib/vdr-suite-os/first-boot-" + p + ".json").read_text())
assert r["status"] == "automatic-baseline-completed", r
assert r["profile"] == p
for name in ("audio", "video", "picture"):
    assert Path("/srv", name).is_dir()
PY
test "$(cat /srv/audio/fixture.txt)" = preserve-me
test "$(stat -c '%a' /srv/audio)" = 751
test "$(cat /var/lib/vdr/remote.conf)" = 'LIRC.Up KEY_UP'
grep -Fx -- '--video=/existing-recordings' /etc/vdr/conf.d/06-vdr-recordings.conf
# Check separate disk remains visible, but do not mount or write it.
test -b /dev/disk/by-id/virtio-SUITE_TEST_MEDIA
echo "FIXTURE_INSTALLED_BOOT_PASS $profile"
