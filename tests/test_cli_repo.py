from __future__ import annotations

import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from uni2_mod_doc import cli
from tests.fixtures import FixtureEntry, build_pat_bytes, write_archive_fixture

REPO_ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args: str) -> tuple[int, str, str]:
    out = io.StringIO()
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(list(args))
    return code, out.getvalue(), err.getvalue()


class CliTests(unittest.TestCase):
    def test_archive_scan_extract_and_pat_pipeline(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pat_bytes = build_pat_bytes()
            entries = [
                FixtureEntry("grpdat\\System", "demo.pat", pat_bytes),
                FixtureEntry("data\\chr000", "chr000.ha6", b"data"),
            ]
            write_archive_fixture(root, entries=entries, extra_files={"stray.bin": b"x" * 80})

            code, out, err = run_cli("archive", "scan", str(root), "--json")
            self.assertEqual(code, 0, err)
            payload = json.loads(out)
            self.assertEqual(payload["indexes_valid"], 1)
            self.assertEqual(payload["entries"], 2)

            code, out, _ = run_cli("archive", "list", str(root / "Idx0"), "--json")
            self.assertEqual(code, 0)
            folders = json.loads(out)
            self.assertEqual({folder["name"] for folder in folders}, {"grpdat\\System", "data\\chr000"})

            code, out, _ = run_cli(
                "archive", "list", str(root / "Idx0"), "--folder", "grpdat\\System", "--json"
            )
            self.assertEqual(code, 0)
            listed = json.loads(out)
            self.assertEqual(len(listed), 1)
            self.assertEqual(listed[0]["name"], "demo.pat")

            out_pat = root / "extracted.pat"
            code, out, err = run_cli(
                "archive", "extract-path", str(root), "grpdat/System/demo.pat", str(out_pat), "--json"
            )
            self.assertEqual(code, 0, err)
            result = json.loads(out)
            self.assertEqual(result["bytes_written"], len(pat_bytes))
            self.assertEqual(out_pat.read_bytes(), pat_bytes)

            # Without --force, overwrite is refused with exit code 2.
            code, _, err = run_cli(
                "archive", "extract-path", str(root), "grpdat/System/demo.pat", str(out_pat)
            )
            self.assertEqual(code, 2)
            self.assertIn("already exists", err)
            code, _, _ = run_cli(
                "archive", "extract-path", str(root), "grpdat/System/demo.pat", str(out_pat), "--force"
            )
            self.assertEqual(code, 0)

            code, out, _ = run_cli("pat", "validate", str(out_pat), "--json")
            self.assertEqual(code, 0)
            validation = json.loads(out)
            self.assertTrue(validation["ok"])
            self.assertEqual(validation["counts"]["atlases"], 2)

            code, out, _ = run_cli("pat", "inspect", str(out_pat), "--json")
            self.assertEqual(code, 0)
            inspected = json.loads(out)
            self.assertEqual(inspected["counts"]["patterns"], 1)
            self.assertEqual(inspected["atlases"][1]["storage"], "rle")

            code, out, err = run_cli("pat", "inspect", str(out_pat))
            self.assertEqual(code, 0, err)
            self.assertIn("patterns: 1 (1 sprites)", out)

            dds_dir = root / "dds"
            code, out, err = run_cli("pat", "extract-dds", str(out_pat), str(dds_dir), "--json")
            self.assertEqual(code, 0, err)
            extracted = json.loads(out)
            self.assertEqual(len(extracted["extracted"]), 2)
            self.assertTrue((dds_dir / "test.dds").is_file())
            self.assertTrue((dds_dir / "rle.dds").is_file())

    def test_archive_d_dir_env_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pat_bytes = build_pat_bytes()
            write_archive_fixture(root, entries=[FixtureEntry("grpdat\\System", "demo.pat", pat_bytes)])
            out_pat = root / "from-env.pat"

            with mock.patch.dict(os.environ, {"UNI2_GAME_DIR": str(root)}, clear=False):
                code, out, err = run_cli("archive", "scan", "--json")
                self.assertEqual(code, 0, err)
                self.assertEqual(json.loads(out)["entries"], 1)
                code, out, err = run_cli(
                    "archive", "extract-path", "grpdat/System/demo.pat", str(out_pat), "--json"
                )
                self.assertEqual(code, 0, err)
                self.assertTrue(out_pat.is_file())

            env = {key: value for key, value in os.environ.items() if key != "UNI2_GAME_DIR"}
            with mock.patch.dict(os.environ, env, clear=True):
                code, _, err = run_cli("archive", "scan")
                self.assertEqual(code, 2)
                self.assertIn("UNI2_GAME_DIR", err)

    def test_archive_info_and_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_archive_fixture(root)
            code, out, _ = run_cli("archive", "info", str(root / "Idx0"), "--json")
            self.assertEqual(code, 0)
            info = json.loads(out)
            self.assertTrue(info["valid"])
            self.assertEqual(info["archive"], "Arc0")

            bad = root / "bad.pat"
            bad.write_bytes(b"not a PAT file")
            code, _, _ = run_cli("pat", "validate", str(bad))
            self.assertEqual(code, 1)
            code, out, _ = run_cli("pat", "validate", str(bad), "--json")
            self.assertEqual(code, 1)
            self.assertFalse(json.loads(out)["ok"])

            code, _, err = run_cli("pat", "inspect", str(root / "missing.pat"))
            self.assertEqual(code, 2)
            self.assertIn("error:", err)

    def test_registry_and_docs_checks_on_repository(self) -> None:
        code, out, err = run_cli("registry", "validate", "--root", str(REPO_ROOT), "--json")
        self.assertEqual(code, 0, out + err)
        self.assertTrue(json.loads(out)["ok"])

        code, out, err = run_cli("registry", "list", "--root", str(REPO_ROOT), "--json")
        self.assertEqual(code, 0, err)
        formats = json.loads(out)
        ids = {item["id"] for item in formats}
        self.assertIn("data-archive-index", ids)
        self.assertIn("panidatafile-pat", ids)
        self.assertIn("ha6", ids)

        code, out, err = run_cli("docs", "check", "--root", str(REPO_ROOT), "--json")
        self.assertEqual(code, 0, out + err)
        self.assertTrue(json.loads(out)["ok"])

    def test_registry_validation_detects_bad_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "schemas" / "resource-formats").mkdir(parents=True)
            (root / "docs" / "formats").mkdir(parents=True)
            (root / "docs" / "formats" / "demo.md").write_text("# Demo\n", encoding="utf-8")
            registry = {
                "schema_version": 1,
                "confidence_levels": {
                    "confirmed": "x",
                    "strongly_supported": "x",
                    "experimental": "x",
                    "unknown": "x",
                    "unsupported": "x",
                },
                "formats": [
                    {
                        "id": "demo",
                        "name": "Demo",
                        "metadata": "demo.json",
                        "confidence": "confirmed",
                        "tooling": ["inspect"],
                        "spec": "docs/formats/demo.md",
                    }
                ],
            }
            (root / "schemas" / "resource-formats" / "registry.json").write_text(
                json.dumps(registry), encoding="utf-8"
            )
            metadata = {
                "id": "demo",
                "name": "Demo",
                "category": "demo",
                "confidence": "confirmed",
                "summary": "Demo format",
                "specification": "docs/formats/demo.md",
                "tooling": {"read": True, "reconstruct": True},
                "evidence": ["synthetic"],
                "limits": ["none"],
                "reconstruction_implied": True,
            }
            (root / "schemas" / "resource-formats" / "demo.json").write_text(
                json.dumps(metadata), encoding="utf-8"
            )
            code, out, _ = run_cli("registry", "validate", "--root", str(root), "--json")
            self.assertEqual(code, 1)
            codes = {issue["code"] for issue in json.loads(out)["issues"]}
            self.assertIn("format_reconstruction_implied", codes)
            self.assertIn("format_tooling_forbidden", codes)


if __name__ == "__main__":
    unittest.main()
