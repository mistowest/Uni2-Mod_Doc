from __future__ import annotations

import json
import struct
import tempfile
import unittest
from pathlib import Path

from uni2_mod_doc import pat
from uni2_mod_doc.errors import PatError, PatExtractionError
from tests.fixtures import (
    _atlas_block,
    _part_block,
    _pgt2_direct,
    _pgt2_rle,
    build_pat_bytes,
    make_dds_header,
    rle_encode,
)


class PatParserTests(unittest.TestCase):
    def test_parse_synthetic_pat(self) -> None:
        blob = build_pat_bytes()
        doc = pat.parse_pat(blob, source="synthetic.pat")
        self.assertTrue(doc.ok, doc.issues)
        self.assertTrue(doc.signature_ok)
        self.assertTrue(doc.saw_end)
        self.assertEqual(doc.trailing_bytes, 0)
        self.assertEqual(len(doc.patterns), 1)
        self.assertEqual(doc.sprite_count, 1)
        self.assertEqual(len(doc.parts), 1)
        self.assertEqual(len(doc.atlases), 2)
        self.assertEqual(doc.atlases_with_dds, 2)

        pattern = doc.patterns[0]
        self.assertEqual(pattern.name, "combo_test")
        self.assertEqual(pattern.name_bytes, len("combo_test"))
        sprite = pattern.sprites[0]
        self.assertEqual(sprite.id, 7)
        self.assertEqual(sprite.part, 1)
        self.assertEqual((sprite.x, sprite.y), (10, -20))
        self.assertAlmostEqual(sprite.zoom_x, 1.5)
        self.assertAlmostEqual(sprite.zoom_y, 0.5)
        self.assertEqual(sprite.tint, 0x11223344)
        self.assertEqual(sprite.priority, 3)
        self.assertEqual(sprite.blend, 2)
        self.assertAlmostEqual(sprite.pitch, 1.0)
        self.assertAlmostEqual(sprite.yaw, 2.0)
        self.assertAlmostEqual(sprite.turns, 3.0)

        part = doc.parts[1]
        self.assertEqual(part.name, "part_test")
        self.assertEqual((part.u, part.v, part.w, part.h), (1, 2, 3, 4))
        self.assertEqual((part.pivot_x, part.pivot_y), (5, 6))
        self.assertEqual((part.width, part.height), (7, 8))
        self.assertEqual(part.atlas, 0)

        direct, rle = doc.atlases
        self.assertEqual(direct.id, 0)
        self.assertEqual(direct.name, "test.dds")
        self.assertEqual(direct.storage, "direct")
        self.assertEqual(direct.format_label, "21")
        self.assertEqual(direct.surface_bytes, 64)
        self.assertEqual(len(direct.dds or b""), 128 + 64)
        self.assertTrue(direct.dds_header_ok)
        self.assertIsNone(direct.rle_complete)

        self.assertEqual(rle.id, 1)
        self.assertEqual(rle.name, "rle.dds")
        self.assertEqual(rle.storage, "rle")
        self.assertEqual(rle.format_label, "23")
        self.assertEqual(rle.surface_bytes, 32)
        self.assertEqual(rle.plain_bytes, 160)
        self.assertTrue(rle.rle_complete)
        self.assertEqual(rle.rle_written, 160)
        self.assertEqual(rle.rle_consumed, rle.stream_bytes)
        self.assertEqual(len(rle.dds or b""), 160)
        self.assertTrue(rle.dds_header_ok)

        payload = doc.summary_dict()
        json.dumps(payload)
        self.assertEqual(payload["counts"]["sprites"], 1)

    def test_extract_dds_and_sanitize_names(self) -> None:
        blob = build_pat_bytes(direct_name="..\\..\\evil.dds", rle_name="rle.dds")
        doc = pat.parse_pat(blob)
        self.assertTrue(doc.ok, doc.issues)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "nested" / "dds"
            result = pat.extract_dds(doc, out_dir)
            self.assertEqual(len(result["extracted"]), 2)
            names = sorted(item["output"] for item in result["extracted"])
            self.assertEqual(
                names,
                sorted([str(out_dir / "evil.dds"), str(out_dir / "rle.dds")]),
            )
            self.assertFalse((root / "evil.dds").exists())
            self.assertEqual((out_dir / "evil.dds").read_bytes(), doc.atlases[0].dds)
            self.assertEqual((out_dir / "rle.dds").read_bytes(), doc.atlases[1].dds)

            with self.assertRaises(PatExtractionError):
                pat.extract_dds(doc, out_dir)
            (out_dir / "evil.dds").write_bytes(b"old")
            pat.extract_dds(doc, out_dir, force=True)
            self.assertEqual((out_dir / "evil.dds").read_bytes(), doc.atlases[0].dds)

    def test_extract_dds_skips_atlas_without_payload(self) -> None:
        # Direct atlas truncated after its 28-byte PGT2 header: no DDS payload.
        blob = bytearray(b"PAniDataFile".ljust(0x20, b"\0") + b"_STR")
        blob += b"P_ST" + struct.pack("<I", 1) + b"PANA" + bytes([1]) + b"x" + b"P_ED"
        pgt2 = b"PGT2" + struct.pack("<I", 128 + 64) + struct.pack("<ii", 4, 4)
        pgt2 += struct.pack("<I", 21) + struct.pack("<II", 4, 3)
        blob += _atlas_block(0, "broken.dds", pgt2) + b"_END"
        doc = pat.parse_pat(bytes(blob))
        self.assertFalse(doc.ok)
        codes = {issue.code for issue in doc.issues}
        self.assertIn("atlas_data_outside_file", codes)
        self.assertIn("atlas_without_dds", codes)
        with tempfile.TemporaryDirectory() as tmp:
            result = pat.extract_dds(doc, Path(tmp))
            self.assertEqual(result["extracted"], [])
            self.assertEqual(len(result["skipped"]), 1)

    def test_malformed_inputs_report_errors(self) -> None:
        short = pat.parse_pat(b"not a pat")
        self.assertFalse(short.ok)
        codes = {issue.code for issue in short.issues}
        self.assertIn("missing_signature", codes)
        self.assertIn("file_too_short", codes)

        garbage = pat.parse_pat(b"PAniDataFile".ljust(0x20, b"\0") + b"\x00" * 64)
        self.assertFalse(garbage.ok)
        codes = {issue.code for issue in garbage.issues}
        self.assertIn("no_pat_blocks", codes)
        self.assertIn("missing_end_marker", codes)

        bad_header = pat.parse_pat(
            b"PAniDataFile".ljust(0x20, b"\0") + b"_STR_END"
        )
        self.assertFalse(bad_header.ok)
        self.assertIn("no_pat_blocks", {issue.code for issue in bad_header.issues})

    def test_optional_pana_pras_ppte_and_pgte(self) -> None:
        blob = bytearray(b"PAniDataFile".ljust(0x20, b"\0") + b"_STR")
        # Unnamed P_ST pattern: no PANA header, goes straight to sprite tags.
        blob += b"P_ST" + struct.pack("<I", 4)
        blob += b"PRST" + struct.pack("<i", 9)
        blob += b"PRFL" + bytes([1])
        blob += b"PRAS" + struct.pack("<ii", 0, -200)
        blob += b"PRZM" + struct.pack("<ff", 1.0, 1.0)
        blob += b"PRED"
        blob += b"P_ED"
        blob += b"P_ST" + struct.pack("<I", 5)
        blob += b"PANA" + bytes([5]) + b"named"
        blob += b"PRST" + struct.pack("<i", 10) + b"PRED" + b"P_ED"

        part = _part_block()
        part = part[:-4] + b"PPTE" + struct.pack("<HH", 2048, 1024) + b"PPED"
        blob += part

        dds = make_dds_header(4, 4) + bytes(range(64))
        pgt2 = _pgt2_direct(dds, 4, 4)
        atlas = _atlas_block(0, "test.dds", pgt2).replace(
            b"PGTE\x00\x01\x00\x01", b"PGTE" + struct.pack("<HH", 2048, 1024)
        )
        blob += atlas + b"_END"

        doc = pat.parse_pat(bytes(blob))
        self.assertTrue(doc.ok, [issue.to_dict() for issue in doc.issues])
        self.assertEqual(len(doc.patterns), 2)
        unnamed, named = doc.patterns
        self.assertFalse(unnamed.has_pana)
        self.assertEqual(unnamed.name, "")
        self.assertEqual(unnamed.name_bytes, 0)
        self.assertEqual(unnamed.sprites[0].id, 9)
        self.assertEqual(unnamed.sprites[0].pras, (0, -200))
        self.assertTrue(named.has_pana)
        self.assertEqual(named.name, "named")
        self.assertEqual(doc.parts[1].ref_width, 2048)
        self.assertEqual(doc.parts[1].ref_height, 1024)
        self.assertEqual(doc.atlases[0].ref_width, 2048)
        self.assertEqual(doc.atlases[0].ref_height, 1024)

        summary = doc.summary_dict()
        self.assertEqual(summary["counts"]["patterns"], 2)
        self.assertEqual(summary["counts"]["patterns_without_pana"], 1)
        self.assertEqual(summary["parts"][0]["reference_size"], [2048, 1024])
        self.assertEqual(summary["atlases"][0]["reference_size"], [2048, 1024])
        json.dumps(summary)

    def test_invalid_dds_header_and_size_mismatch(self) -> None:
        blob = bytearray(b"PAniDataFile".ljust(0x20, b"\0") + b"_STR")
        blob += b"P_ST" + struct.pack("<I", 1) + b"PANA" + bytes([1]) + b"x" + b"P_ED"
        bad_dds = b"XXXX" + b"\0" * 188
        pgt2 = (
            b"PGT2"
            + struct.pack("<I", len(bad_dds))
            + struct.pack("<ii", 4, 4)
            + struct.pack("<I", 21)
            + struct.pack("<II", 4, 3)
            + bad_dds
        )
        blob += _atlas_block(0, "bad.dds", pgt2) + b"_END"
        doc = pat.parse_pat(bytes(blob))
        self.assertFalse(doc.ok)
        self.assertIn("atlas_dds_header_invalid", {issue.code for issue in doc.issues})
        self.assertFalse(doc.atlases[0].dds_header_ok)

        # Valid header but a DDS payload shorter than header + surface.
        header = make_dds_header(4, 4)
        short_dds = header + b"\0" * 10
        pgt2 = (
            b"PGT2"
            + struct.pack("<I", 128 + 64)
            + struct.pack("<ii", 4, 4)
            + struct.pack("<I", 21)
            + struct.pack("<II", 4, 3)
            + short_dds
        )
        blob = bytearray(b"PAniDataFile".ljust(0x20, b"\0") + b"_STR")
        blob += b"P_ST" + struct.pack("<I", 1) + b"PANA" + bytes([1]) + b"x" + b"P_ED"
        blob += _atlas_block(0, "short.dds", pgt2) + b"_END"
        doc = pat.parse_pat(bytes(blob))
        # The PGT2 declares a 192-byte direct payload, so reading past EOF is an error.
        self.assertIn("atlas_data_outside_file", {issue.code for issue in doc.issues})

    def test_incomplete_rle_is_an_error(self) -> None:
        header = make_dds_header(4, 4, rgb_bits=16)
        plain = header + b"\x7f\xaa" * 16
        stream = rle_encode(plain)[:5]  # truncated mid-stream
        blob = bytearray(b"PAniDataFile".ljust(0x20, b"\0") + b"_STR")
        blob += b"P_ST" + struct.pack("<I", 1) + b"PANA" + bytes([1]) + b"x" + b"P_ED"
        blob += _atlas_block(0, "rle.dds", _pgt2_rle(stream, len(plain), 4, 4, 23))
        blob += b"_END"
        doc = pat.parse_pat(bytes(blob))
        self.assertFalse(doc.ok)
        self.assertIn("rle_incomplete", {issue.code for issue in doc.issues})
        self.assertFalse(doc.atlases[0].rle_complete)


class RleTests(unittest.TestCase):
    def test_roundtrip_with_zero_runs(self) -> None:
        sample = bytes([0] * 10 + [1, 2, 0, 0, 0, 0, 0, 5, 5, 5, 9] + [0] * 20)
        stream = rle_encode(sample)
        decoded, info = pat.rle_decode(stream, 0, len(stream), len(sample))
        self.assertEqual(decoded, sample)
        self.assertTrue(info.complete)
        self.assertTrue(info.stream_consumed)
        self.assertTrue(info.within_stream)
        self.assertEqual(info.written, len(sample))

    def test_truncated_and_zero_count_runs(self) -> None:
        decoded, info = pat.rle_decode(b"\x00\x05", 0, 2, 4)
        self.assertEqual(decoded, b"\0\0\0\0")
        self.assertFalse(info.complete)
        self.assertEqual(info.written, 0)

        decoded, info = pat.rle_decode(b"\x00\x05\x00\x01", 0, 4, 4)
        self.assertEqual(decoded, b"\x01\0\0\0")
        self.assertEqual(info.written, 1)
        self.assertFalse(info.complete)

        decoded, info = pat.rle_decode(b"\x00\x09\xff", 0, 3, 4)
        self.assertEqual(decoded, b"\x09" * 4)
        self.assertTrue(info.complete)

    def test_plain_size_limit(self) -> None:
        with self.assertRaises(PatError):
            pat.rle_decode(b"", 0, 0, pat.MAX_SURFACE_BYTES + 1)


if __name__ == "__main__":
    unittest.main()
