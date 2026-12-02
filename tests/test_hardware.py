import importlib.machinery
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader(
    "hardware", str(ROOT / "bin/vdr-suite-os-hardware"))
spec = importlib.util.spec_from_loader(loader.name, loader)
hw = importlib.util.module_from_spec(spec)
loader.exec_module(hw)


class HardwareTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.sys, self.dev, self.proc = (self.root / p for p in ("sys", "dev", "proc"))

    def write(self, name, value=""):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value)
        return path

    def detect(self):
        return hw.inventory(self.sys, self.dev, self.proc)

    def test_reference_intel_dvb_irmp(self):
        for name, value in {"class": "0x030000", "vendor": "0x8086",
                            "device": "0x3184"}.items():
            self.write("sys/bus/pci/devices/0000:00:02.0/" + name, value)
        driver = self.sys / "bus/pci/drivers/i915"
        driver.mkdir(parents=True)
        (self.sys / "bus/pci/devices/0000:00:02.0/driver").symlink_to(driver)
        self.write("sys/bus/pci/devices/0000:01:00.0/class", "0x048000")
        self.write("sys/bus/pci/devices/0000:01:00.0/vendor", "0xdd01")
        self.write("sys/bus/usb/devices/1-2/idVendor", "1209")
        self.write("sys/bus/usb/devices/1-2/idProduct", "4444")
        self.write("sys/class/drm/card0-HDMI-A-1/status", "connected")
        self.write("sys/class/drm/card0-HDMI-A-1/modes", "1920x1080\n")
        self.write("dev/dri/renderD128")
        self.write("dev/dvb/adapter0/frontend0")
        self.write("dev/dvb/adapter0/demux0")
        self.write("sys/class/input/event3/device/name", "IRMP")
        self.write("dev/input/event3")
        self.write("proc/asound/cards", "0 HDMI")
        facts = self.detect()
        self.assertEqual(facts["gpus"][0]["driver"], "i915")
        self.assertEqual(facts["irmp_usb"][0]["usb_id"], "1209:4444")
        self.assertEqual(facts["dvb_adapters"][0]["frontends"], ["frontend0"])
        self.assertEqual(facts["display_connectors"][0]["modes"], ["1920x1080"])
        self.assertTrue(facts["input_events"][0]["node_present"])
        self.assertEqual(facts["alsa_cards"], "0 HDMI")
        result = hw.suggest(facts, "htpc")
        self.assertEqual(result["output_candidate"], "vdr-plugin-vaapivideo")
        self.assertEqual(len(result["remote_candidates"]), 2)
        server = hw.suggest(facts, "server")
        self.assertIsNone(server["output_candidate"])
        self.assertEqual(server["remote_candidates"], [])

    def test_absent_hardware_is_not_failure(self):
        facts = self.detect()
        result = hw.suggest(facts, "htpc")
        self.assertIsNone(result["output_candidate"])
        self.assertEqual(facts["dvb_adapters"], [])
        self.assertIsNone(facts["alsa_cards"])

    def test_other_gpu_and_unrelated_usb_not_misclassified(self):
        self.write("sys/bus/pci/devices/0000:01:00.0/class", "0x030200")
        self.write("sys/bus/pci/devices/0000:01:00.0/vendor", "0x10de")
        self.write("sys/bus/usb/devices/1-2/idVendor", "1209")
        self.write("sys/bus/usb/devices/1-2/idProduct", "0000")
        facts = self.detect()
        self.assertEqual(facts["gpus"][0]["vendor_family"], "nvidia")
        self.assertEqual(facts["irmp_usb"], [])
        self.assertIsNone(hw.suggest(facts, "htpc")["output_candidate"])


if __name__ == "__main__":
    unittest.main()
