import importlib.machinery
import importlib.util
import io
import json
from pathlib import Path
import sqlite3
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    loader = importlib.machinery.SourceFileLoader(name, str(ROOT / ("bin/vdr-suite-os-" + name)))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


backup = load("backup")
recovery = load("recovery")


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "host"
        self.root.mkdir()
        self.source = Path(self.temp.name) / "backup"
        self.dest = Path(self.temp.name) / "prepared"
        config = self.root / "etc/vdr"
        config.mkdir(parents=True)
        (config / "channels.conf").write_text("CHANNELS")
        (config / "timers.conf").write_text("TIMERS")
        (config / "external").symlink_to("/srv/recordings")
        database = self.root / backup.DB.lstrip("/")
        database.parent.mkdir(parents=True)
        with sqlite3.connect(database) as db:
            db.execute("CREATE TABLE state (value TEXT)")
            db.execute("INSERT INTO state VALUES ('committed')")
        backup.create_backup(self.source, self.root)

    def test_verify_only(self):
        result = recovery.prepare(self.source)
        self.assertEqual(result["state"], "verified")
        self.assertFalse(self.dest.exists())

    def test_select_file_without_other_files(self):
        result = recovery.prepare(self.source, self.dest, ["/etc/vdr/channels.conf"])
        self.assertEqual(result["selected"], 1)
        self.assertEqual((self.dest / "payload/etc/vdr/channels.conf").read_text(), "CHANNELS")
        self.assertFalse((self.dest / "payload/etc/vdr/timers.conf").exists())
        self.assertEqual(self.dest.stat().st_mode & 0o777, 0o700)

    def test_directory_selection_records_but_never_activates_link(self):
        recovery.prepare(self.source, self.dest, ["/etc/vdr"])
        plan = json.loads((self.dest / "recovery-plan.json").read_text())
        link = next(item for item in plan["entries"] if item["kind"] == "symlink")
        self.assertEqual(link["link_target"], "/srv/recordings")
        self.assertFalse((self.dest / "payload/etc/vdr/external").is_symlink())

    def test_database_recovery(self):
        recovery.prepare(self.source, self.dest, [backup.DB])
        with sqlite3.connect(self.dest / "payload" / backup.DB.lstrip("/")) as db:
            self.assertEqual(db.execute("SELECT value FROM state").fetchall(), [("committed",)])

    def test_checksum_mismatch(self):
        with (self.source / "configuration.tar").open("ab") as stream:
            stream.write(b"changed")
        with self.assertRaises(ValueError):
            recovery.prepare(self.source, self.dest, ["/etc/vdr"])
        self.assertFalse(self.dest.exists())

    def test_manifest_mismatch(self):
        path = self.source / "manifest.json"
        report = json.loads(path.read_text())
        report["entries"].pop()
        path.write_text(json.dumps(report))
        with self.assertRaises(ValueError):
            recovery.prepare(self.source)

    def test_no_overwrite_or_missing_selection(self):
        self.dest.mkdir()
        with self.assertRaises(FileExistsError):
            recovery.prepare(self.source, self.dest, ["/etc/vdr"])
        with self.assertRaises(ValueError):
            recovery.prepare(self.source, self.dest, ["/not-archived"])
        self.assertEqual(list(self.dest.iterdir()), [])

    def test_traversal_even_with_matching_checksum(self):
        archive = self.source / "configuration.tar"
        with tarfile.open(archive, "w") as tar:
            info = tarfile.TarInfo("../outside")
            info.size = 1
            tar.addfile(info, io.BytesIO(b"x"))
        path = self.source / "manifest.json"
        report = json.loads(path.read_text())
        report["archive_sha256"] = backup.digest(archive)
        report["entries"] = [{"path": "/../outside", "kind": "file"}]
        path.write_text(json.dumps(report))
        with self.assertRaises(ValueError):
            recovery.prepare(self.source, self.dest, ["/../outside"])
        self.assertFalse(self.dest.exists())
