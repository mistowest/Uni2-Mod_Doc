"""Opt-in tests against a real game installation.

Set ``UNI2_GAME_DIR`` (or copy ``.env.example`` to ``.env`` and source it) to
the game's ``d/`` directory to enable these tests. They are read-only, extract
only to temporary directories, and skip cleanly when the environment variable
is not set (for example in CI).
"""

from __future__ import annotations

import hashlib
import os
import tempfile
import unittest
from pathlib import Path

from uni2_mod_doc import archive, pat

GAME_D = os.environ.get("UNI2_GAME_DIR")


@unittest.skipUnless(GAME_D, "set UNI2_GAME_DIR to the game's d/ directory to run real-game tests")
class RealGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        assert GAME_D is not None
        cls.d_dir = Path(GAME_D)
        if not cls.d_dir.is_dir():
            raise AssertionError(f"UNI2_GAME_DIR is not a directory: {cls.d_dir}")

    def test_scan_installation_indexes(self) -> None:
        scan = archive.scan_game_dir(self.d_dir)
        self.assertGreater(len(scan.indexes), 0, "no archive indexes found")
        self.assertEqual(
            len(scan.valid_indexes),
            len(scan.indexes),
            f"invalid indexes found: {[i.to_dict() for i in scan.all_errors]}",
        )
        self.assertEqual(scan.all_errors, [])
        self.assertGreater(scan.d_files, 0)
        entries = sum(len(report.index.entries) for report in scan.valid_indexes)
        folders = sum(len(report.index.folders) for report in scan.valid_indexes)
        self.assertGreater(entries, 0)
        self.assertGreater(folders, 0)
        for report in scan.valid_indexes:
            self.assertIsNotNone(report.archive_path)
            self.assertTrue(report.archive_path.is_file())
            self.assertIn(report.index.entry_size, (64, 80))

    def test_extract_validate_and_extract_dds_from_sample_pat(self) -> None:
        scan = archive.scan_game_dir(self.d_dir)
        target = None
        for report in scan.valid_indexes:
            for entry in report.index.entries:
                if entry.folder.lower() == "grpdat\\system" and entry.name.lower() == "sys_combo00.pat":
                    target = (report.index, entry)
                    break
            if target is not None:
                break

        if target is None:
            self.skipTest("grpdat\\System\\sys_combo00.pat is not present in this installation")

        index, entry = target
        with tempfile.TemporaryDirectory(prefix="uni2-real-test-") as tmp:
            root = Path(tmp)
            extracted = root / "sys_combo00.pat"
            result = archive.extract_entry(
                index, entry.folder, entry.name, extracted
            )
            self.assertEqual(result.bytes_written, entry.size)
            self.assertEqual(hashlib.sha256(extracted.read_bytes()).hexdigest(), result.sha256)

            doc = pat.load_pat(extracted)
            self.assertTrue(doc.signature_ok)
            self.assertTrue(doc.saw_end)
            self.assertEqual(doc.trailing_bytes, 0)
            self.assertTrue(doc.ok, [issue.to_dict() for issue in doc.issues])
            self.assertGreater(len(doc.patterns), 0)
            self.assertGreater(doc.sprite_count, 0)
            self.assertGreater(len(doc.parts), 0)
            self.assertGreater(len(doc.atlases), 0)
            for atlas in doc.atlases:
                if atlas.storage == "rle":
                    self.assertTrue(atlas.rle_complete)
                    self.assertEqual(atlas.rle_written, atlas.plain_bytes)

            dds_dir = root / "dds"
            extraction = pat.extract_dds(doc, dds_dir)
            self.assertEqual(len(extraction["extracted"]), doc.atlases_with_dds)
            for item in extraction["extracted"]:
                output = Path(item["output"])
                self.assertTrue(output.is_file())
                data = output.read_bytes()
                self.assertEqual(len(data), item["bytes_written"])
                self.assertEqual(hashlib.sha256(data).hexdigest(), item["sha256"])
                self.assertTrue(data.startswith(b"DDS "))
                self.assertGreaterEqual(len(data), 128)


    def test_edge_file_unnamed_patterns_and_reference_sizes(self) -> None:
        scan = archive.scan_game_dir(self.d_dir)
        targets = (
            ("data\\_coloredit", "edit_chr024.pat", 6),
            ("data\\_csel", "csel_chr007.pat", 3),
            ("grpdat\\Network\\new\\avater", "ava_chr007.pat", 3),
            ("data\\_coloredit", "edit_chr027.pat", 0),
        )
        found: dict[str, tuple[object, object]] = {}
        for folder, name, _expected_unnamed in targets:
            for report in scan.valid_indexes:
                for entry in report.index.entries:
                    if entry.folder.lower() == folder.lower() and entry.name.lower() == name.lower():
                        found[name] = (report.index, entry)
                        break
                if name in found:
                    break

        if len(found) != len(targets):
            missing = [name for _folder, name, _count in targets if name not in found]
            self.skipTest(f"edge PAT files not present in this installation: {missing}")

        with tempfile.TemporaryDirectory(prefix="uni2-real-edge-") as tmp:
            root = Path(tmp)
            hashes: dict[str, str] = {}
            for folder, name, expected_unnamed in targets:
                index, entry = found[name]
                output = root / name
                result = archive.extract_entry(index, entry.folder, entry.name, output)
                self.assertEqual(result.bytes_written, entry.size)
                hashes[name] = result.sha256
                doc = pat.load_pat(output)
                self.assertTrue(doc.ok, [issue.to_dict() for issue in doc.issues])
                unnamed = [pattern for pattern in doc.patterns if not pattern.has_pana]
                self.assertEqual(len(unnamed), expected_unnamed)
                self.assertTrue(all(pattern.name == "" for pattern in unnamed))
                self.assertEqual(doc.summary_dict()["counts"]["patterns_without_pana"], expected_unnamed)
                self.assertTrue(any(part.ref_width or part.ref_height for part in doc.parts.values()))
                for atlas in doc.atlases:
                    self.assertTrue(atlas.ref_width or atlas.ref_height)
                if name == "edit_chr027.pat":
                    pras = [
                        sprite.pras
                        for pattern in doc.patterns
                        for sprite in pattern.sprites
                        if sprite.pras is not None
                    ]
                    self.assertEqual(len(pras), 882)
                    self.assertTrue(all(first == 0 for first, _second in pras))
            self.assertEqual(hashes["csel_chr007.pat"], hashes["ava_chr007.pat"])


if __name__ == "__main__":
    unittest.main()
