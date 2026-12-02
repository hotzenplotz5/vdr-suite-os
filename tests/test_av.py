import importlib.machinery
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("av_os", str(ROOT / "bin/vdr-suite-os-av"))
spec = importlib.util.spec_from_loader(loader.name, loader)
av = importlib.util.module_from_spec(spec)
loader.exec_module(av)


class AVTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.state = self.root / "state"
        self.state.mkdir()
        self.put("proc/asound/pcm", "02-07: HDMI 0 : HDMI 0 : playback 1\n")
        self.put("proc/asound/card2/id", "HDMI")
        self.put("proc/asound/card2/eld#0.0", "monitor_present 1\neld_valid 1\n")
        self.target = self.put("etc/vdr/conf.avail/vaapivideo.conf", "# original\n[vaapivideo]\n# keep\n")
        self.conf = self.root / "etc/vdr/conf.d/50-vaapivideo.conf"
        self.conf.parent.mkdir()
        self.conf.symlink_to("../conf.avail/vaapivideo.conf")
        self.profile = ["vdr-suite-os-htpc"]
        self.displays = [{"name": "card3-HDMI-A-1", "status": "connected"}]
        self.gpus = [{"vendor_family": "intel"}]

    def put(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        return path

    def runner(self, name, args=()):
        return {
            "status": {"installed_profile_packages": self.profile},
            "hardware": {"hardware": {"gpus": self.gpus, "display_connectors": self.displays},
                         "suggestions": {"output_candidate": "vdr-plugin-vaapivideo"}},
            "tv": {"status_query": {"returncode": 0},
                   "plugin_states": {"vaapivideo": "enabled"}, "plan": {}}
        }[name]

    def apply(self):
        return av.apply(self.root, self.state, self.runner)

    def test_select_stable_alsa_id_not_eld_index(self):
        report = self.apply()
        self.assertEqual(report["status"], "configured")
        self.assertIn("--audio=plughw:CARD=HDMI,DEV=7", self.target.read_text())
        self.assertTrue(self.conf.is_symlink())
        self.assertIn("# keep", self.target.read_text())
        self.assertEqual(self.apply()["status"], "previous-preparation-preserved")

    def test_preserve_existing_audio_and_other_args(self):
        for arg in ("--audio=default", "-a hw:0,3", "--detached", "--resolution=3840x2160@50"):
            content = "[vaapivideo]\n" + arg + "\n"
            self.target.write_text(content)
            self.assertEqual(self.apply()["status"], "existing-plugin-arguments-preserved")
            self.assertEqual(self.target.read_text(), content)

    def test_multiple_pcm_not_guessed(self):
        self.put("proc/asound/pcm", "02-03: HDMI : playback 1\n02-07: HDMI : playback 1\n")
        self.assertEqual(self.apply()["status"], "display-or-audio-ambiguous")

    def test_invalid_eld_not_guessed(self):
        self.put("proc/asound/card2/eld#0.0", "monitor_present 1\neld_valid 0\n")
        self.assertEqual(self.apply()["status"], "display-or-audio-ambiguous")

    def test_multiple_displays_or_gpus_not_guessed(self):
        self.displays.append({"name": "card3-DP-1", "status": "connected"})
        self.assertEqual(self.apply()["status"], "display-or-audio-ambiguous")
        self.displays.pop()
        self.gpus.append({"vendor_family": "amd"})
        self.assertEqual(self.apply()["status"], "display-or-audio-ambiguous")

    def test_duplicate_plugin_section_not_created_or_modified(self):
        self.put("etc/vdr/conf.d/60-extra.conf", "[vaapivideo]\n")
        self.assertEqual(self.apply()["status"], "vaapivideo-section-not-unique")

    def test_existing_yavdr_and_server_preserved(self):
        self.put("etc/yavdr/autoinstalled", "")
        self.assertEqual(self.apply()["status"], "existing-yavdr-preserved")
        self.profile = ["vdr-suite-os-server"]
        self.assertEqual(self.apply()["status"], "htpc-profile-not-selected")

    def test_preserve_other_sections(self):
        self.target.write_text("[vaapivideo]\n[another]\n--option=x\n")
        self.assertEqual(self.apply()["status"], "configured")
        self.assertIn("[another]\n--option=x\n", self.target.read_text())

    def test_user_removal_not_recreated(self):
        self.assertEqual(self.apply()["status"], "configured")
        self.target.write_text("[vaapivideo]\n")
        self.assertEqual(self.apply()["status"], "previous-preparation-preserved")
        self.assertEqual(self.target.read_text(), "[vaapivideo]\n")


if __name__ == "__main__":
    unittest.main()
