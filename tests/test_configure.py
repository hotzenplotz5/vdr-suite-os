import importlib.machinery
import importlib.util
import os
from pathlib import Path
import stat
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader(
    "configure", str(ROOT / "bin/vdr-suite-os-configure"))
spec = importlib.util.spec_from_loader(loader.name, loader)
cfg = importlib.util.module_from_spec(spec)
loader.exec_module(cfg)


class ConfigureTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "srv").mkdir()

    def put(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        return path

    def test_existing_yavdr_custom_path_preserved(self):
        self.put("etc/vdr/conf.d/06-vdr-recordings.conf",
                 "[vdr]\n--video=/mnt/tv recordings\n[plugin]\n--video=/wrong\n")
        report = cfg.observe(self.root)
        self.assertEqual(report["vdr_paths"]["recordings"]["candidate"],
                         "/mnt/tv recordings")
        self.assertFalse((self.root / "srv/vdr/video").exists())

    def test_ambiguous_paths_not_guessed(self):
        self.put("etc/vdr/conf.d/01.conf", "[vdr]\n--video=/one\n")
        self.put("etc/vdr/conf.d/02.conf", "[vdr]\n--video=/two\n")
        report = cfg.observe(self.root)
        self.assertEqual(report["vdr_paths"]["recordings"]["status"], "ambiguous")
        self.assertIsNone(report["vdr_paths"]["recordings"]["candidate"])

    def test_runtime_arguments_without_plugin_payload(self):
        path = self.root / "proc/42/cmdline"
        path.parent.mkdir(parents=True)
        path.write_bytes(b"/usr/bin/vdr\0--video=/recordings\0-P\0--video=/wrong\0")
        report = cfg.observe(self.root, pid=42)
        self.assertEqual(report["vdr_paths"]["recordings"]["candidate"], "/recordings")

    def test_defaults_are_not_actual_configuration(self):
        report = cfg.observe(self.root)
        self.assertEqual(report["vdr_paths"]["recordings"]["status"], "default-only")
        self.assertIsNone(report["vdr_paths"]["recordings"]["candidate"])

    def test_media_creation_preserves_existing_and_rerun(self):
        existing = self.root / "srv/audio"
        existing.mkdir(mode=0o700)
        content = self.put("srv/audio/song", "keep")
        mode = stat.S_IMODE(existing.stat().st_mode)
        target = self.root / "external"
        target.mkdir()
        (self.root / "srv/picture").symlink_to(target, target_is_directory=True)
        result = cfg.create_media(self.root, os.getuid(), os.getgid())
        self.assertEqual(result, {"/srv/audio": "preserved",
                                  "/srv/picture": "preserved",
                                  "/srv/video": "created"})
        self.assertEqual(content.read_text(), "keep")
        self.assertEqual(stat.S_IMODE(existing.stat().st_mode), mode)
        self.assertTrue((self.root / "srv/picture").is_symlink())
        self.assertEqual(stat.S_IMODE((self.root / "srv/video").stat().st_mode), 0o750)
        self.assertTrue(all(v == "preserved" for v in
                            cfg.create_media(self.root, os.getuid(), os.getgid()).values()))
        self.assertFalse((self.root / "srv/vdr").exists())

    def test_existing_dangling_symlink_preserved(self):
        (self.root / "srv/audio").symlink_to(self.root / "missing")
        self.assertEqual(cfg.observe(self.root)["media_plan"]["/srv/audio"]["action"],
                         "preserve")
        self.assertEqual(cfg.create_media(self.root, os.getuid(), os.getgid())
                         ["/srv/audio"], "preserved")


if __name__ == "__main__":
    unittest.main()
