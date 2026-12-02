import importlib.machinery
import importlib.util
import json
from pathlib import Path
import socket
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("remote", str(ROOT / "bin/vdr-suite-os-remote"))
spec = importlib.util.spec_from_loader(loader.name, loader)
remote = importlib.util.module_from_spec(spec)
loader.exec_module(remote)


class RemoteTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.conf = self.root / "etc/vdr/conf.d"
        self.conf.mkdir(parents=True)
        self.state = self.root / "state"
        self.state.mkdir()
        self.sockpath = self.root / remote.SOCKET.lstrip("/")
        self.sockpath.parent.mkdir(parents=True)
        self.sock = socket.socket(socket.AF_UNIX)
        self.addCleanup(self.sock.close)
        self.sock.bind(str(self.sockpath))
        self.irmp = True
        self.eventlircd = True
        self.lircd = False
        self.plugin = "usbkbd disabled 50"
        self.profiles = ["vdr-suite-os-htpc"]
        self.remote_conf = self.root / "etc/vdr/remote.conf"
        self.remote_conf.write_text("LIRC.Up KEY_UP\n")

    def run_cmd(self, argv):
        if argv[0].endswith("os-status"):
            return 0, json.dumps({"installed_profile_packages": self.profiles})
        if argv[0].endswith("os-hardware"):
            return 0, json.dumps({"hardware": {"irmp_usb": [{"usb_id": "1209:4444"}] if self.irmp else [],
                                                "input_events": []}})
        if argv == ["vdrctl", "status"]:
            return 0, "vaapivideo enabled 50\n" + self.plugin
        if argv[:3] == ["systemctl", "is-active", "--quiet"]:
            active = {"eventlircd.service": self.eventlircd, "lircd.service": self.lircd}
            return (0 if active.get(argv[-1], False) else 3), ""
        raise AssertionError(argv)

    def apply(self):
        return remote.apply(self.root, self.state, self.run_cmd)["status"]

    def test_create_once_preserve_remote_conf(self):
        self.assertEqual(self.apply(), "configured")
        path = self.conf / remote.CONFIG
        self.assertIn("--lirc=/var/run/lirc/lircd", path.read_text())
        self.assertEqual(self.remote_conf.read_text(), "LIRC.Up KEY_UP\n")
        self.assertEqual(self.apply(), "existing-route-preserved")
        path.unlink()
        self.assertEqual(self.apply(), "previous-preparation-preserved")

    def test_existing_lirc_or_disable_preserved(self):
        p = self.conf / "03-vdr-lirc.conf"
        for line in ("--lirc=/custom", "--no-lirc"):
            p.write_text("[vdr]\n" + line + "\n")
            self.assertEqual(self.apply(), "existing-route-preserved")
            self.assertFalse((self.conf / remote.CONFIG).exists())

    def test_usbkbd_or_other_remote_preserved(self):
        for plugin in ("usbkbd enabled 50", "inputdev static 50"):
            self.plugin = plugin
            self.assertEqual(self.apply(), "existing-route-preserved")

    def test_active_lircd_preserved(self):
        self.lircd = True
        self.assertEqual(self.apply(), "existing-route-preserved")

    def test_eventlircd_requires_socket_and_active_service(self):
        self.eventlircd = False
        self.assertEqual(self.apply(), "eventlircd-not-ready")
        self.eventlircd = True
        self.sockpath.unlink()
        self.sockpath.touch()
        self.assertEqual(self.apply(), "eventlircd-not-ready")

    def test_headless_or_no_irmp(self):
        self.profiles = ["vdr-suite-os-server"]
        self.assertEqual(self.apply(), "htpc-profile-not-selected")
        self.profiles = ["vdr-suite-os-htpc"]
        self.irmp = False
        self.assertEqual(self.apply(), "no-irmp-observed")

    def test_classic_marker_preserves_host(self):
        marker = self.root / "etc/yavdr/autoinstalled"
        marker.parent.mkdir()
        marker.touch()
        self.assertEqual(self.apply(), "existing-route-preserved")

    def test_existing_plugin_section_preserved(self):
        (self.conf / "50-usbkbd.conf").write_text("[usbkbd]\n/dev/usbkbd_event\n")
        self.assertEqual(self.apply(), "existing-route-preserved")

    def test_unreadable_config_does_not_write(self):
        (self.conf / "50-broken.conf").symlink_to(self.root / "missing")
        self.assertEqual(self.apply(), "inspection-incomplete")

    def test_htpc_only_unit_does_not_start_or_mask_input_services(self):
        unit = (ROOT / "systemd/vdr-suite-os-remote-prepare.service").read_text()
        self.assertIn("After=local-fs.target eventlircd.service", unit)
        self.assertIn("Before=vdr.service", unit)
        self.assertNotIn("Wants=eventlircd", unit)
        self.assertIn("remote-prepare.service",
                      (ROOT / "debian/vdr-suite-os-htpc.install").read_text())


if __name__ == "__main__":
    unittest.main()
