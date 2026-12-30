#!/usr/bin/env python3
"""Read-only walkthrough of a UNI2 game ``d/`` directory.

The script scans archive indexes, extracts one ``.pat`` entry to a temporary
directory, validates it structurally, and deletes the temporary files before
exiting. It never writes to the game installation and keeps no game assets.

Usage:
    UNI2_GAME_DIR="/path/to/game/d" python3 examples/inspect_installation.py
    python3 examples/inspect_installation.py "/path/to/game/d"
    python3 examples/inspect_installation.py --virtual-path grpdat/System/sys_combo00.pat
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from uni2_mod_doc import archive, pat  # noqa: E402
from uni2_mod_doc.errors import Uni2ModDocError  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Scan a UNI2 d/ directory and inspect one .pat entry read-only."
    )
    parser.add_argument(
        "d_dir",
        nargs="?",
        help="path to the game's d/ directory (default: UNI2_GAME_DIR)",
    )
    parser.add_argument(
        "--virtual-path",
        default="grpdat/System/sys_combo00.pat",
        help="virtual path of the .pat entry to inspect (default: %(default)s)",
    )
    args = parser.parse_args(argv)

    try:
        d_dir = archive.resolve_game_dir(args.d_dir)
        scan = archive.scan_game_dir(d_dir)
    except Uni2ModDocError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    print(f"d directory: {scan.d_dir}")
    print(f"files: {scan.d_files} ({scan.d_bytes} bytes)")
    print(
        f"indexes: {len(scan.indexes)} found, {len(scan.valid_indexes)} valid; "
        f"folders: {sum(len(r.index.folders) for r in scan.valid_indexes)}; "
        f"entries: {sum(len(r.index.entries) for r in scan.valid_indexes)}"
    )
    print(f"skipped non-index files: {scan.skipped_non_index}")
    if scan.all_errors:
        print(f"errors: {len(scan.all_errors)}")
        for issue in scan.all_errors:
            print(f"  {issue.severity}: [{issue.code}] {issue.message}")
        return 1
    if scan.warnings:
        print(f"warnings: {len(scan.warnings)}")

    try:
        with tempfile.TemporaryDirectory(prefix="uni2-inspect-") as tmp:
            temp_pat = Path(tmp) / "sample.pat"
            result = archive.extract_virtual_path(d_dir, args.virtual_path, temp_pat)
            print(f"\nextracted {result.entry.virtual_path} ({result.bytes_written} bytes)")
            print(f"sha256: {result.sha256}")

            doc = pat.load_pat(temp_pat)
            print(
                f"PAT: patterns={len(doc.patterns)}, sprites={doc.sprite_count}, "
                f"parts={len(doc.parts)}, atlases={len(doc.atlases)}, "
                f"valid={doc.ok}"
            )
            for atlas in doc.atlases:
                dds_size = len(atlas.dds) if atlas.dds is not None else 0
                extra = ""
                if atlas.storage == "rle":
                    extra = f", rle_complete={atlas.rle_complete}"
                print(
                    f"  atlas {atlas.id}: {atlas.name or '<unnamed>'} "
                    f"{atlas.width}x{atlas.height} format={atlas.format_label} "
                    f"storage={atlas.storage} dds={dds_size}{extra}"
                )
            if doc.issues:
                print(f"issues: {len(doc.issues)}")
                for issue in doc.issues:
                    print(f"  {issue.severity}: [{issue.code}] {issue.message}")
            else:
                print("issues: 0")
            return 0 if doc.ok else 1
    except Uni2ModDocError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
