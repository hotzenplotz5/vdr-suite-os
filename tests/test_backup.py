import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import sqlite3
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("suite_os_backup", str(ROOT / "bin/vdr-suite-os-backup"))
spec = importlib.util.spec_from_loader(loader.name, loader)
backup = importlib.util.module_from_spec(spec)
loader.exec_module(backup)


class BackupTests(unittest.TestCase):
    def test_scoped_files_links_and_private_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "host"
            (root / "etc/vdr").mkdir(parents=True)
            (root / "var/lib/vdr").mkdir(parents=True)
            (root / "srv/recordings").mkdir(parents=True)
            (root / "srv/recordings/movie.ts").write_text("MEDIA")
            (root / "var/lib/vdr/channels.conf").write_text("CHANNELS")
            (root / "etc/vdr/channels.conf").symlink_to("../../var/lib/vdr/channels.conf")
            (root / "etc/vdr/media").symlink_to("../../srv/recordings")
            dest = Path(tmp) / "backup"
            result = backup.create_backup(dest, root)
            self.assertEqual(result["state"], "created-with-omissions")
            self.assertEqual(dest.stat().st_mode & 0o777, 0o700)
            self.assertEqual((dest / "configuration.tar").stat().st_mode & 0o777, 0o600)
            with tarfile.open(dest / "configuration.tar") as tar:
                self.assertTrue(tar.getmember("etc/vdr/channels.conf").issym())
                self.assertEqual(tar.extractfile("var/lib/vdr/channels.conf").read(), b"CHANNELS")
                self.assertNotIn("srv/recordings/movie.ts", tar.getnames())
            self.assertNotIn("CHANNELS", (dest / "manifest.json").read_text())
            self.assertEqual(result["archive_sha256"], backup.digest(dest / "configuration.tar"))

    def test_committed_wal_in_sqlite_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "host"
            source = root / backup.DB.lstrip("/")
            source.parent.mkdir(parents=True)
            connection = sqlite3.connect(source)
            try:
                connection.execute("PRAGMA journal_mode=WAL")
                connection.execute("CREATE TABLE state (value TEXT)")
                connection.execute("INSERT INTO state VALUES ('committed')")
                connection.commit()
                dest = Path(tmp) / "backup"
                result = backup.create_backup(dest, root)
                self.assertEqual(result["database"], "sqlite-online-backup-quick-check-ok")
                with tarfile.open(dest / "configuration.tar") as tar:
                    name = backup.DB.lstrip("/")
                    self.assertNotIn(name + "-wal", tar.getnames())
                    extracted = Path(tmp) / "snapshot.db"
                    extracted.write_bytes(tar.extractfile(name).read())
                with sqlite3.connect(extracted) as db:
                    self.assertEqual(db.execute("SELECT value FROM state").fetchall(), [("committed",)])
            finally:
                connection.close()

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "existing"
            dest.mkdir()
            (dest / "keep").write_text("KEEP")
            with self.assertRaises(FileExistsError):
                backup.create_backup(dest, Path(tmp) / "host")
            self.assertEqual((dest / "keep").read_text(), "KEEP")

    def test_reject_destination_in_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "etc/vdr").mkdir(parents=True)
            with self.assertRaises(ValueError):
                backup.create_backup(root / "etc/vdr/backup", root)

    def test_custom_path_only_known_native_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "host"
            (root / "custom").mkdir(parents=True)
            (root / "custom/timers.conf").write_text("TIMERS")
            (root / "custom/movie.ts").write_text("MEDIA")
            dest = Path(tmp) / "backup"
            backup.create_backup(dest, root, "/custom")
            with tarfile.open(dest / "configuration.tar") as tar:
                self.assertIn("custom/timers.conf", tar.getnames())
                self.assertNotIn("custom/movie.ts", tar.getnames())


    def test_scoped_classic_frontend_and_custom_home(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "host"
            home = root / "custom/vdr"
            (home / ".config/systemd/user").mkdir(parents=True)
            (home / ".config/systemd/user/yavdr-frontend.service").write_text("UNIT")
            (home / ".lircrc").write_text("REMOTE")
            (home / "movie.ts").write_text("MEDIA")
            (root / "etc/systemd/system").mkdir(parents=True)
            (root / "etc/systemd/system/yavdr-xorg.service").write_text("XORG")
            dest = Path(tmp) / "backup"
            backup.create_backup(dest, root, vdr_home="/custom/vdr")
            with tarfile.open(dest / "configuration.tar") as tar:
                self.assertIn("custom/vdr/.config/systemd/user/yavdr-frontend.service", tar.getnames())
                self.assertIn("custom/vdr/.lircrc", tar.getnames())
                self.assertIn("etc/systemd/system/yavdr-xorg.service", tar.getnames())
                self.assertNotIn("custom/vdr/movie.ts", tar.getnames())
