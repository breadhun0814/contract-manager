import hashlib
import json
import sqlite3
import struct
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import portalocker

from sqlite_snapshot import backup_local, restore_local


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.database = self.root / "input.sqlite"
        with closing(sqlite3.connect(self.database)) as connection, connection:
            connection.execute("CREATE TABLE fictional (value TEXT)")
            connection.execute("INSERT INTO fictional VALUES ('retained')")
        self.url = "sqlite:///" + self.database.as_posix()
        self.checkpoint = self.root / "analysis.sqlite"
        self.index = self.root / "index"

    def test_existing_backup_and_restore_paths_are_preserved(self):
        archive = self.root / "fiction.contract-backup.zip"
        backup_local(archive, self.url, self.checkpoint, self.index)
        before = archive.read_bytes()
        with self.assertRaises(ValueError):
            backup_local(archive, self.url, self.checkpoint, self.index)
        self.assertEqual(archive.read_bytes(), before)
        destination = self.root / "restored"
        destination.mkdir()
        (destination / "marker.txt").write_bytes(b"keep")
        with self.assertRaises(ValueError):
            restore_local(archive, destination)
        self.assertEqual((destination / "marker.txt").read_bytes(), b"keep")

    def test_rejects_locked_qdrant_index(self):
        self.index.mkdir()
        (self.index / "meta.json").write_text("{}", encoding="utf-8")
        lock = self.index / ".lock"
        lock.touch()
        with portalocker.Lock(lock, mode="rb+", timeout=0):
            with self.assertRaisesRegex(ValueError, "Qdrant를 사용 중입니다"):
                backup_local(self.root / "locked.zip", self.url, self.checkpoint, self.index)

    def test_unsafe_and_damaged_archives_are_not_restored(self):
        data = self.database.read_bytes()
        for name, value, sha_override in (
            ("qdrant/../../escape", b"bad", None),
            ("qdrant/CON", b"bad", None),
            ("qdrant/data.json", b"bad", "a" * 64),
        ):
            with self.subTest(name=name):
                files = {"database.sqlite": data, name: value}
                expected = {key: {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}
                            for key, raw in files.items()}
                if sha_override:
                    expected[name]["sha256"] = sha_override
                archive = self.root / "bad.zip"
                with ZipFile(archive, "w") as package:
                    package.writestr("manifest.json", json.dumps({"format": 1, "files": expected}))
                    for key, raw in files.items():
                        package.writestr(key, raw)
                target = self.root / "restored"
                with self.assertRaises(ValueError):
                    restore_local(archive, target)
                self.assertFalse(target.exists())
        self.assertFalse((self.root / "escape").exists())

    def test_unsupported_archive_headers_fail_cleanly_before_restore(self):
        archive = self.root / "unsupported.zip"
        backup_local(archive, self.url, self.checkpoint, self.index)
        original = archive.read_bytes()
        # Change only the database's central directory header. This represents
        # an encrypted or unsupported third-party ZIP, without a password tool.
        for offset, value in ((8, 1), (10, 99)):
            with self.subTest(header_offset=offset):
                raw = bytearray(original)
                entry = raw.index(b"PK\x01\x02")
                entry = raw.index(b"PK\x01\x02", entry + 4)
                struct.pack_into("<H", raw, entry + offset, value)
                archive.write_bytes(raw)
                target = self.root / "restored"
                with self.assertRaisesRegex(ValueError, "백업 ZIP"):
                    restore_local(archive, target)
                self.assertFalse(target.exists())
                self.assertEqual(sorted(path.name for path in self.root.iterdir()), ["input.sqlite", "unsupported.zip"])

    def test_file_directory_conflicts_are_rejected_before_copying(self):
        for names in (("qdrant/cache", "qdrant/cache/data"), ("qdrant/CACHE/data", "qdrant/cache")):
            with self.subTest(names=names):
                files = {"database.sqlite": self.database.read_bytes(), **{name: b"synthetic" for name in names}}
                manifest = {"format": 1, "files": {name: {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
                                                      for name, raw in files.items()}}
                archive = self.root / "conflict.zip"
                with ZipFile(archive, "w") as package:
                    package.writestr("manifest.json", json.dumps(manifest))
                    for name, raw in files.items():
                        package.writestr(name, raw)
                target = self.root / "restored"
                with self.assertRaisesRegex(ValueError, "파일 경로"):
                    restore_local(archive, target)
                self.assertFalse(target.exists())
