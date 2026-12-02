import importlib.machinery
import importlib.util
import io
from contextlib import closing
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
        with closing(sqlite3.connect(database)) as db, db:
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
        with closing(sqlite3.connect(self.dest / "payload" / backup.DB.lstrip("/"))) as db:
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

    def test_offline_restore_preserves_previous_and_unselected_files(self):
        target = Path(self.temp.name) / "offline"
        (target / "etc/vdr").mkdir(parents=True)
        (target / "etc/vdr/channels.conf").write_text("OLD")
        (target / "etc/vdr/timers.conf").write_text("UNTOUCHED")
        recovery.prepare(self.source, self.dest, ["/etc/vdr/channels.conf"])
        result = recovery.offline_restore(self.dest, target)
        self.assertEqual(result["state"], "offline-restored")
        self.assertEqual((target / "etc/vdr/channels.conf").read_text(), "CHANNELS")
        self.assertEqual((target / "etc/vdr/timers.conf").read_text(), "UNTOUCHED")
        with tarfile.open(self.dest / "previous.tar") as tar:
            self.assertEqual(tar.extractfile("etc/vdr/channels.conf").read(), b"OLD")

    def test_offline_restore_link_and_database_sidecars(self):
        target = Path(self.temp.name) / "offline"
        (target / "etc/vdr").mkdir(parents=True)
        db = target / backup.DB.lstrip("/")
        db.parent.mkdir(parents=True)
        db.write_text("OLD DB")
        wal = Path(str(db) + "-wal")
        wal.write_text("OLD WAL")
        recovery.prepare(self.source, self.dest, ["/etc/vdr", backup.DB])
        result = recovery.offline_restore(self.dest, target)
        self.assertEqual(result["removed_saved_sqlite_sidecars"], 1)
        self.assertFalse(wal.exists())
        self.assertEqual((target / "etc/vdr/external").readlink(), Path("/srv/recordings"))
        with closing(sqlite3.connect(db)) as conn:
            self.assertEqual(conn.execute("SELECT value FROM state").fetchall(), [("committed",)])
        with tarfile.open(self.dest / "previous.tar") as tar:
            self.assertEqual(tar.extractfile(backup.DB.lstrip("/") + "-wal").read(), b"OLD WAL")

    def test_offline_restore_rejects_linked_ancestor_before_mutation(self):
        target = Path(self.temp.name) / "offline"
        target.mkdir()
        (target / "etc").symlink_to(self.root / "etc")
        recovery.prepare(self.source, self.dest, ["/etc/vdr/channels.conf"])
        with self.assertRaises(ValueError):
            recovery.offline_restore(self.dest, target)
        self.assertFalse((self.dest / "previous.tar").exists())
        self.assertEqual((self.root / "etc/vdr/channels.conf").read_text(), "CHANNELS")

    def test_offline_restore_does_not_target_live_root(self):
        recovery.prepare(self.source, self.dest, ["/etc/vdr/channels.conf"])
        with self.assertRaises(ValueError):
            recovery.offline_restore(self.dest, Path("/"))
