import importlib.machinery
import importlib.util
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("home_os", str(ROOT / "bin/vdr-suite-os-home"))
spec = importlib.util.spec_from_loader(loader.name, loader)
home = importlib.util.module_from_spec(spec)
loader.exec_module(home)


class FakeSocket:
    def __init__(self, response):
        self.stream = io.BytesIO(response)
        self.sent = []

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def settimeout(self, timeout):
        pass

    def makefile(self, mode):
        return self.stream

    def sendall(self, data):
        self.sent.append(data)


class HomeTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.state = self.root / "state"
        self.state.mkdir()
        (self.state / "native-prepare-completed.json").touch()
        self.profiles = ["vdr-suite-os-htpc"]
        self.plugins = {"suiteosd": "enabled", "vaapivideo": "enabled"}

    def runner(self, name):
        return {"status": {"installed_profile_packages": self.profiles},
                "tv": {"status_query": {"returncode": 0},
                       "plugin_states": self.plugins, "plan": {}}}[name]

    def inspect(self):
        return home.inspect(self.root, self.state, self.runner)

    def test_native_candidate(self):
        self.assertEqual(self.inspect(), "native-home-candidate")

    def test_classic_yavdr_and_server_preserved(self):
        marker = self.root / "etc/yavdr/autoinstalled"
        marker.parent.mkdir(parents=True)
        marker.touch()
        self.assertEqual(self.inspect(), "existing-yavdr-preserved")
        marker.unlink()
        self.profiles = ["vdr-suite-os-server"]
        self.assertEqual(self.inspect(), "htpc-profile-not-selected")

    def test_missing_native_configuration(self):
        (self.state / "native-prepare-completed.json").unlink()
        self.assertEqual(self.inspect(), "native-preparation-not-completed")

    def test_disabled_plugin_preserved(self):
        self.plugins["suiteosd"] = "disabled"
        self.assertEqual(self.inspect(), "native-output-not-established")

    def call(self, response):
        sock = FakeSocket(response)
        calls = []
        def connect(address, timeout):
            calls.append(address)
            return sock
        result = home.open_home(connect=connect)
        self.assertEqual(calls, [("127.0.0.1", 6419)])
        return result, sock.sent

    def test_native_command_not_hitk(self):
        report, sent = self.call(b"220 VDR ready\r\n250 Initiated call\r\n")
        self.assertEqual(report["status"], "home-request-accepted")
        self.assertEqual(sent, [b"PLUG suiteosd MAIN\r\n"])

    def test_rejected_greeting_never_sends_command(self):
        report, sent = self.call(b"550 Access denied\r\n")
        self.assertEqual(report["status"], "svdrp-greeting-rejected")
        self.assertEqual(sent, [])

    def test_rejection_and_uncertain_response_not_retried(self):
        for response, status in (
            (b"220 ready\r\n550 pending\r\n", "home-request-rejected"),
            (b"220 ready\r\n", "home-request-outcome-unknown")):
            report, sent = self.call(response)
            self.assertEqual(report["status"], status)
            self.assertEqual(len(sent), 1)

    def test_multiline_response(self):
        report, sent = self.call(b"220-ready\r\n220 ready\r\n250 accepted\r\n")
        self.assertEqual(report["status"], "home-request-accepted")
        self.assertEqual(len(sent), 1)

    def test_service_after_vdr_only_htpc(self):
        unit = (ROOT / "systemd/vdr-suite-os-home.service").read_text()
        dropin = (ROOT / "systemd/vdr.service.d/30-vdr-suite-os-htpc.conf").read_text()
        self.assertIn("After=vdr.service", unit)
        self.assertIn("RemainAfterExit=yes", unit)
        self.assertIn("vdr-suite-os-home.service", dropin.splitlines()[1])
        self.assertNotIn("vdr-suite-os-home.service", dropin.splitlines()[2])


if __name__ == "__main__":
    unittest.main()
