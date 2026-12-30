from __future__ import annotations

import hashlib
import json
import struct
import tempfile
import unittest
from pathlib import Path

from uni2_mod_doc import archive
from uni2_mod_doc.errors import (
    ArchiveExtractionError,
    ArchiveIntegrityError,
    NotAnIndexError,
)
from tests.fixtures import FixtureEntry, build_index_bytes, write_archive_fixture


class ArchiveIndexTests(unittest.TestCase):
    def test_parse_find_and_extract_80_byte_records(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            index_path, _, entries = write_archive_fixture(
                root,
                extra_files={"stray.bin": b"not an index"},
            )
            index = archive.ArchiveIndex.from_file(index_path)
            self.assertEqual(index.archive_name, "Arc0")
            self.assertEqual(index.entry_size, 80)
            self.assertEqual(len(index.folders), 2)
            self.assertEqual(len(index.entries), 3)
            self.assertEqual(index.header_unknown, 0)
            self.assertEqual(index.file_size, 64 + 2 * 128 + 3 * 80)

            found = index.find("grpdat\\System", "hello.pat")
            self.assertIsNotNone(found)
            assert found is not None
            self.assertEqual(found.size, len(entries[0].data))
            self.assertEqual(found.field4, 11)
            self.assertEqual(found.record_size, 80)

            # Case-insensitive exact folder match.
            self.assertEqual(index.find("GRPDAT\\system", "HELLO.PAT"), found)
            # UNI2-IM suffix-folder fallback.
            self.assertEqual(index.find("System", "hello.pat"), found)
            self.assertEqual(index.find_virtual("grpdat/System/hello.pat"), found)
            self.assertIsNone(index.find("grpdat\\System", "missing.pat"))

            output = root / "out.bin"
            result = archive.extract_entry(index, "grpdat\\System", "hello.pat", output)
            self.assertEqual(output.read_bytes(), entries[0].data)
            self.assertEqual(result.bytes_written, len(entries[0].data))
            self.assertEqual(result.sha256, hashlib.sha256(entries[0].data).hexdigest())

            # Refuses overwrite unless forced.
            with self.assertRaises(ArchiveExtractionError):
                archive.extract_entry(index, "grpdat\\System", "hello.pat", output)
            output.write_bytes(b"old")
            archive.extract_entry(index, "grpdat\\System", "hello.pat", output, force=True)
            self.assertEqual(output.read_bytes(), entries[0].data)

            # Summary is JSON serializable.
            payload = index.summary_dict(include_entries=True)
            json.dumps(payload)
            self.assertEqual(payload["entries"], 3)

    def test_parse_64_byte_records(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            entries = [
                FixtureEntry("folder", "short.bin", b"payload-64", field4=99),
                FixtureEntry("folder", "other.bin", b"second", field4=100),
            ]
            index_path, _, _ = write_archive_fixture(
                root,
                entries=entries,
                entry_size=64,
            )
            index = archive.ArchiveIndex.from_file(index_path)
            self.assertEqual(index.entry_size, 64)
            entry = index.find("folder", "short.bin")
            self.assertIsNotNone(entry)
            assert entry is not None
            self.assertEqual(entry.record_size, 64)
            out = root / "short.bin"
            archive.extract_entry(index, "folder", "short.bin", out)
            self.assertEqual(out.read_bytes(), b"payload-64")

    def test_header_rejections(self) -> None:
        with self.assertRaises(NotAnIndexError):
            archive.ArchiveIndex.from_bytes(b"")
        with self.assertRaises(NotAnIndexError):
            archive.ArchiveIndex.from_bytes(b"\0" * 64)
        # Wrong exact size equation.
        bad = struct.pack("<III", 1, 1, 0) + b"Arc0".ljust(52, b"\0") + b"\0" * 128
        with self.assertRaises(NotAnIndexError):
            archive.ArchiveIndex.from_bytes(bad)
        # Non-printable archive name.
        header = struct.pack("<III", 1, 1, 0) + b"\x01".ljust(52, b"\0")
        folder = struct.pack("<III", 1, 0, 0) + b"f".ljust(116, b"\0")
        entry = struct.pack("<IIII", 0, 0, 1, 0) + b"x".ljust(64, b"\0")
        with self.assertRaises(NotAnIndexError):
            archive.ArchiveIndex.from_bytes(header + folder + entry)
        # Archive name with path separator is rejected for safety.
        header = struct.pack("<III", 1, 1, 0) + b"..\\evil".ljust(52, b"\0")
        with self.assertRaises(NotAnIndexError):
            archive.ArchiveIndex.from_bytes(header + folder + entry)

    def test_folder_count_mismatch_is_integrity_error(self) -> None:
        header = struct.pack("<III", 1, 2, 0) + b"Arc0".ljust(52, b"\0")
        folder = struct.pack("<III", 1, 0, 0) + b"f".ljust(116, b"\0")
        entries = (
            struct.pack("<IIII", 0, 0, 1, 0) + b"a".ljust(64, b"\0")
            + struct.pack("<IIII", 0, 0, 1, 1) + b"b".ljust(64, b"\0")
        )
        data = header + folder + entries
        self.assertEqual(len(data), 64 + 128 + 2 * 80)
        with self.assertRaises(ArchiveIntegrityError):
            archive.ArchiveIndex.from_bytes(data)

    def test_scan_valid_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            index_path, _, entries = write_archive_fixture(
                root,
                extra_files={"stray.bin": b"x" * 100},
            )
            scan = archive.scan_game_dir(root)
            self.assertEqual(scan.d_files, 3)
            self.assertEqual(len(scan.indexes), 1)
            self.assertEqual(len(scan.valid_indexes), 1)
            self.assertEqual(scan.skipped_non_index, 2)
            self.assertEqual(scan.all_errors, [])
            summary = scan.summary_dict()
            json.dumps(summary)
            self.assertEqual(summary["folders"], 2)
            self.assertEqual(summary["entries"], 3)
            self.assertEqual(summary["entry_sizes"], [80])
            self.assertEqual(summary["declared_bytes"], sum(len(e.data) for e in entries))

            out = root / "by-path.pat"
            result = archive.extract_virtual_path(root, "grpdat/System/hello.pat", out)
            self.assertEqual(out.read_bytes(), b"HELLO-PAT-DATA")
            self.assertEqual(result.entry.archive, "Arc0")

    def test_scan_reports_missing_archive_and_out_of_bounds(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            index_path, archive_path, _ = write_archive_fixture(root)
            archive_path.write_bytes(b"HI")  # all entries now out of bounds
            scan = archive.scan_game_dir(root)
            self.assertEqual(len(scan.indexes), 1)
            self.assertEqual(scan.valid_indexes, [])
            codes = {issue.code for issue in scan.all_errors}
            self.assertIn("entry_out_of_bounds", codes)
            with self.assertRaises(ArchiveExtractionError):
                archive.extract_virtual_path(root, "grpdat/System/hello.pat", root / "out.bin")

            archive_path.unlink()
            scan = archive.scan_game_dir(root)
            self.assertEqual(scan.valid_indexes, [])
            codes = {issue.code for issue in scan.all_errors}
            self.assertIn("archive_missing", codes)

    def test_zero_size_and_empty_name_are_warnings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            entries = [
                FixtureEntry("folder", "zero.bin", b""),
                FixtureEntry("folder", "", b"abc"),
                FixtureEntry("folder", "good.bin", b"good"),
            ]
            index_path, archive_path, _ = write_archive_fixture(root, entries=entries)
            index = archive.ArchiveIndex.from_file(index_path)
            issues = index.validate_entries(archive_path.stat().st_size)
            codes = {issue.code for issue in issues}
            self.assertIn("zero_size_entry", codes)
            self.assertIn("empty_entry_name", codes)
            self.assertTrue(all(not issue.is_error for issue in issues))

            with self.assertRaises(ArchiveExtractionError):
                archive.extract_entry(index, "folder", "zero.bin", root / "zero.bin")
            with self.assertRaises(ArchiveExtractionError):
                archive.extract_entry(index, "folder", "", root / "empty.bin")

    def test_virtual_path_validation(self) -> None:
        for bad in [
            "",
            "onlyfile.pat",
            "\\absolute\\path.pat",
            "C:/drive/file.pat",
            "../escape/file.pat",
            "folder/../file.pat",
            "folder//file.pat",
            "folder\\file\x01.pat",
        ]:
            with self.assertRaises(ArchiveExtractionError, msg=bad):
                archive.normalize_virtual_path(bad)
        self.assertEqual(
            archive.normalize_virtual_path("grpdat/System/sys_combo00.pat"),
            ("grpdat\\System", "sys_combo00.pat"),
        )


if __name__ == "__main__":
    unittest.main()
