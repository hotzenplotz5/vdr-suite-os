#!/bin/bash
set -euo pipefail
exec > >(tee -a /var/log/suite-fixture-verify.log >/dev/ttyS0) 2>&1
trap 'rc=$?; echo "FIXTURE_VM_BOOT_FAIL $rc line $LINENO"; systemctl --failed --no-pager || true; systemctl poweroff --no-block; exit "$rc"' ERR
test -f /var/lib/suite-fixture/provisioned
profile=$(cat /var/lib/suite-fixture/profile)
test "$(cat /proc/sys/kernel/random/boot_id)" != "$(cat /var/lib/suite-fixture/initial-boot-id)"
test "$(cat /proc/1/comm)" = systemd
unit="vdr-suite-os-first-boot@$profile.service"
systemctl is-active --quiet vdr.service
systemctl is-active --quiet vdr-suite-daemon.service
systemctl is-enabled "$unit"
check_completed() {
    local service="$1"
    test "$(systemctl show "$service" -p Result --value)" = success
    test "$(systemctl show "$service" -p ExecMainStatus --value)" = 0
    test "$(systemctl show "$service" -p ExecMainStartTimestampMonotonic --value)" -gt 0
    test "$(systemctl show "$service" -p ExecMainExitTimestampMonotonic --value)" -gt 0
    journalctl -b -u "$service" --no-pager
}
check_completed "$unit"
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
vdr_start=$(systemctl show vdr.service -p ExecMainStartTimestampMonotonic --value)
daemon_start=$(systemctl show vdr-suite-daemon.service -p ExecMainStartTimestampMonotonic --value)
first_start=$(systemctl show "$unit" -p ExecMainStartTimestampMonotonic --value)
test "$first_start" -ge "$vdr_start"
test "$first_start" -ge "$daemon_start"
if [ "$profile" = htpc ]; then
    for name in native-prepare remote-prepare av-prepare; do
        service="vdr-suite-os-$name.service"
        check_completed "$service"
        end=$(systemctl show "$service" -p ExecMainExitTimestampMonotonic --value)
        test "$end" -le "$vdr_start"
    done
    check_completed vdr-suite-os-home.service
    home_start=$(systemctl show vdr-suite-os-home.service -p ExecMainStartTimestampMonotonic --value)
    test "$home_start" -ge "$vdr_start"
    # No Intel GPU or real VDR runtime in this fixture; no menu request expected.
    journalctl -b -u vdr-suite-os-home.service --no-pager | grep -F 'native-preparation-not-completed'
else
    test "$(systemctl show vdr-suite-os-home.service -p LoadState --value)" = not-found
    test ! -e /usr/lib/systemd/system/vdr.service.d/30-vdr-suite-os-htpc.conf
fi
echo "FIXTURE_VM_BOOT_PASS $profile"
sync
systemctl poweroff --no-block
