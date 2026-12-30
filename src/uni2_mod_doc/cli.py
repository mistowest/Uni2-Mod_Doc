"""Command-line interface for uni2-mod-doc."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence

from . import __version__
from . import archive, checks, mcp, pat, registry
from .errors import Uni2ModDocError
from .issues import Issue


def _emit_json(data: Any) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def _print_issues(issues: Sequence[Issue | dict[str, Any]]) -> None:
    for issue in issues:
        if isinstance(issue, dict):
            print(f"{issue['severity']}: [{issue['code']}] {issue['message']}")
        else:
            print(f"{issue.severity}: [{issue.code}] {issue.message}")


def _resolve_d_dir(value: str | None) -> str:
    return archive.resolve_game_dir(value)


# ------------------------------------------------------------------- archive
def _cmd_archive_scan(args: argparse.Namespace) -> int:
    scan = archive.scan_game_dir(_resolve_d_dir(args.d_dir))
    payload = scan.summary_dict(include_indexes=args.indexes)
    if args.json:
        _emit_json(payload)
    else:
        print(f"d directory: {scan.d_dir}")
        print(f"files in d/: {scan.d_files} ({scan.d_bytes} bytes)")
        valid = scan.valid_indexes
        print(
            f"indexes: {len(scan.indexes)} found, {len(valid)} valid "
            f"(entry sizes: {', '.join(str(size) for size in payload['entry_sizes']) or 'none'})"
        )
        print(
            f"folders: {payload['folders']}, entries: {payload['entries']}, "
            f"declared bytes: {payload['declared_bytes']}"
        )
        print(f"skipped non-index files: {scan.skipped_non_index}")
        if args.indexes:
            print("indexes:")
            for report in scan.indexes:
                index = report.index
                status = "valid" if report.valid else "invalid"
                print(
                    f"  {index.source} -> {index.archive_name} "
                    f"[{index.entry_size}-byte records, {len(index.folders)} folders, "
                    f"{len(index.entries)} entries, archive {report.archive_size}, {status}]"
                )
        _print_issues(scan.all_errors)
        _print_issues(scan.warnings)
    return 1 if scan.all_errors else 0


def _cmd_archive_info(args: argparse.Namespace) -> int:
    payload = archive.inspect_index_file(args.index_file, include_entries=args.entries)
    if args.json:
        _emit_json(payload)
    else:
        print(f"index: {payload['source']} ({payload['file_size']} bytes)")
        print(f"archive: {payload['archive']}")
        print(f"entry record size: {payload['entry_size']}")
        print(f"folders: {payload['folders']}, entries: {payload['entries']}")
        print(f"header unknown field: {payload['header_unknown']}")
        if args.entries:
            for entry in payload.get("entries_detail", []):
                print(
                    f"  {entry['virtual_path']}  size={entry['size']} "
                    f"offset={entry['offset']} field0={entry['field0']} "
                    f"field4={entry['field4']}"
                )
        _print_issues(payload["issues"])
    return 1 if any(issue["severity"] == "error" for issue in payload["issues"]) else 0


def _cmd_archive_list(args: argparse.Namespace) -> int:
    index = archive.ArchiveIndex.from_file(args.index_file)
    if args.folder:
        wanted = args.folder.replace("/", "\\").lower()
        entries = [entry for entry in index.entries if entry.folder.lower() == wanted]
        payload = [entry.to_dict() for entry in entries]
        if args.json:
            _emit_json(payload)
        else:
            for entry in entries:
                print(f"{entry.virtual_path}\t{entry.size}\t{entry.offset}")
        return 0

    payload = [folder.to_dict() for folder in index.folders]
    if args.json:
        _emit_json(payload)
    else:
        for folder in index.folders:
            print(f"{folder.declared_count}\t{folder.name}")
    return 0


def _cmd_archive_extract(args: argparse.Namespace) -> int:
    index = archive.ArchiveIndex.from_file(args.index_file)
    result = archive.extract_entry(
        index,
        args.folder,
        args.file,
        args.output,
        force=args.force,
    )
    if args.json:
        _emit_json(result.to_dict())
    else:
        print(
            f"extracted {result.entry.virtual_path} -> {result.output} "
            f"({result.bytes_written} bytes, sha256 {result.sha256})"
        )
    return 0


def _cmd_archive_extract_path(args: argparse.Namespace) -> int:
    result = archive.extract_virtual_path(
        _resolve_d_dir(args.d_dir),
        args.virtual_path,
        args.output,
        force=args.force,
    )
    if args.json:
        _emit_json(result.to_dict())
    else:
        print(
            f"extracted {result.entry.virtual_path} from {result.entry.archive} -> "
            f"{result.output} ({result.bytes_written} bytes, sha256 {result.sha256})"
        )
    return 0


# ----------------------------------------------------------------------- pat
def _print_pat_summary(doc: pat.PatDocument) -> None:
    print(f"file: {doc.source}")
    print(f"size: {doc.file_size} bytes")
    print(f"sha256: {doc.sha256}")
    print(
        f"signature: {'ok' if doc.signature_ok else 'MISSING'}; "
        f"end marker: {'yes' if doc.saw_end else 'no'}; trailing bytes: {doc.trailing_bytes}"
    )
    print(f"patterns: {len(doc.patterns)} ({doc.sprite_count} sprites)")
    print(f"parts: {len(doc.parts)}")
    print(f"atlases: {len(doc.atlases)} ({doc.atlases_with_dds} with DDS)")
    for atlas in doc.atlases:
        dds_bytes = len(atlas.dds) if atlas.dds is not None else 0
        rle = ""
        if atlas.storage == "rle":
            rle = f" rle_complete={atlas.rle_complete} rle_written={atlas.rle_written}"
        print(
            f"  atlas {atlas.id}: {atlas.name or '<unnamed>'} {atlas.width}x{atlas.height} "
            f"format={atlas.format_label} storage={atlas.storage} packed={atlas.packed_size} "
            f"dds={dds_bytes}{rle}"
        )
    if doc.issues:
        print(f"issues: {len(doc.issues)}")
        _print_issues(doc.issues)
    else:
        print("issues: 0")


def _cmd_pat_inspect(args: argparse.Namespace) -> int:
    doc = pat.load_pat(args.file)
    if args.json:
        _emit_json(doc.summary_dict(include_details=not args.no_details))
    else:
        _print_pat_summary(doc)
    return 0


def _cmd_pat_validate(args: argparse.Namespace) -> int:
    doc = pat.load_pat(args.file)
    payload = {
        "source": doc.source,
        "file_size": doc.file_size,
        "sha256": doc.sha256,
        "ok": doc.ok,
        "counts": {
            "patterns": len(doc.patterns),
            "sprites": doc.sprite_count,
            "parts": len(doc.parts),
            "atlases": len(doc.atlases),
            "atlases_with_dds": doc.atlases_with_dds,
        },
        "issues": [issue.to_dict() for issue in doc.issues],
    }
    if args.json:
        _emit_json(payload)
    else:
        status = "OK" if doc.ok else "FAILED"
        print(f"{status}: {doc.source} ({doc.file_size} bytes, sha256 {doc.sha256})")
        _print_issues(doc.issues)
    return 0 if doc.ok else 1


def _cmd_pat_extract_dds(args: argparse.Namespace) -> int:
    doc = pat.load_pat(args.file)
    if not doc.ok:
        _print_issues(doc.issues)
        print("error: PAT has validation errors; refusing to extract DDS", file=sys.stderr)
        return 1
    result = pat.extract_dds(doc, args.output_dir, force=args.force)
    payload = {
        "source": doc.source,
        "output_dir": str(args.output_dir),
        "extracted": result["extracted"],
        "skipped": result["skipped"],
        "warnings": [issue.to_dict() for issue in doc.issues if not issue.is_error],
    }
    if args.json:
        _emit_json(payload)
    else:
        for item in result["extracted"]:
            print(
                f"extracted atlas {item['atlas_id']} -> {item['output']} "
                f"({item['bytes_written']} bytes, sha256 {item['sha256']})"
            )
        for item in result["skipped"]:
            print(f"skipped atlas {item['atlas_id']}: {item['reason']}")
        _print_issues([issue for issue in doc.issues if not issue.is_error])
    return 0 if result["extracted"] else 1


# ------------------------------------------------------------------ registry
def _cmd_registry_list(args: argparse.Namespace) -> int:
    formats = registry.list_formats(args.root)
    if args.json:
        _emit_json(formats)
    else:
        for item in formats:
            tooling = ", ".join(item["tooling"]) or "-"
            print(f"{item['id']}\t{item['confidence']}\t{tooling}\t{item['name']}")
    return 0


def _cmd_registry_validate(args: argparse.Namespace) -> int:
    issues = registry.validate_registry(args.root)
    payload = {"ok": not issues, "issues": [issue.to_dict() for issue in issues]}
    if args.json:
        _emit_json(payload)
    else:
        print("registry OK" if not issues else f"registry FAILED ({len(issues)} issue(s))")
        _print_issues(issues)
    return 0 if not issues else 1


# ---------------------------------------------------------------------- docs
def _cmd_docs_check(args: argparse.Namespace) -> int:
    issues = checks.check_repository(args.root)
    payload = {"ok": not issues, "issues": [issue.to_dict() for issue in issues]}
    if args.json:
        _emit_json(payload)
    else:
        print("docs check OK" if not issues else f"docs check FAILED ({len(issues)} issue(s))")
        _print_issues(issues)
    return 0 if not issues else 1


# ----------------------------------------------------------------------- mcp
def _cmd_mcp_serve(args: argparse.Namespace) -> int:
    return mcp.serve_stdio(args.root)


# ------------------------------------------------------------------- parser
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="uni2-mod-doc",
        description=(
            "Read-only inspection tools and evidence checks for UNDER NIGHT IN-BIRTH II "
            "Sys:Celes modding research."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    # archive --------------------------------------------------------------
    archive_parser = sub.add_parser("archive", help="inspect d/ data archive indexes")
    archive_sub = archive_parser.add_subparsers(dest="archive_command", required=True)

    p = archive_sub.add_parser("scan", help="validate every index file in a d/ directory")
    p.add_argument(
        "d_dir",
        nargs="?",
        help="path to the game's d/ folder (default: UNI2_GAME_DIR)",
    )
    p.add_argument("--json", action="store_true", help="emit JSON")
    p.add_argument("--indexes", action="store_true", help="include per-index details")
    p.set_defaults(func=_cmd_archive_scan)

    p = archive_sub.add_parser("info", help="show one index file and validate it")
    p.add_argument("index_file", help="path to an index file inside d/")
    p.add_argument("--json", action="store_true", help="emit JSON")
    p.add_argument("--entries", action="store_true", help="include every entry")
    p.set_defaults(func=_cmd_archive_info)

    p = archive_sub.add_parser("list", help="list folders or entries in an index")
    p.add_argument("index_file", help="path to an index file inside d/")
    p.add_argument("--folder", help="only list entries in this folder")
    p.add_argument("--json", action="store_true", help="emit JSON")
    p.set_defaults(func=_cmd_archive_list)

    p = archive_sub.add_parser("extract", help="extract one entry using an explicit index")
    p.add_argument("index_file", help="path to an index file inside d/")
    p.add_argument("folder", help="virtual folder, for example grpdat\\System")
    p.add_argument("file", help="file name inside the folder")
    p.add_argument("output", help="destination file")
    p.add_argument("--force", action="store_true", help="replace an existing output file")
    p.add_argument("--json", action="store_true", help="emit JSON")
    p.set_defaults(func=_cmd_archive_extract)

    p = archive_sub.add_parser(
        "extract-path", help="extract an entry by virtual path from a d/ directory"
    )
    p.add_argument(
        "d_dir",
        nargs="?",
        help="path to the game's d/ folder (default: UNI2_GAME_DIR)",
    )
    p.add_argument("virtual_path", help="virtual path, for example grpdat/System/sys_combo00.pat")
    p.add_argument("output", help="destination file")
    p.add_argument("--force", action="store_true", help="replace an existing output file")
    p.add_argument("--json", action="store_true", help="emit JSON")
    p.set_defaults(func=_cmd_archive_extract_path)

    # pat ------------------------------------------------------------------
    pat_parser = sub.add_parser("pat", help="inspect PAniDataFile (.pat) files read-only")
    pat_sub = pat_parser.add_subparsers(dest="pat_command", required=True)

    p = pat_sub.add_parser("inspect", help="print structural counts, atlases and issues")
    p.add_argument("file", help="path to a .pat file")
    p.add_argument("--json", action="store_true", help="emit JSON")
    p.add_argument("--no-details", action="store_true", help="omit parts/patterns from JSON")
    p.set_defaults(func=_cmd_pat_inspect)

    p = pat_sub.add_parser("validate", help="validate structure and atlas payloads")
    p.add_argument("file", help="path to a .pat file")
    p.add_argument("--json", action="store_true", help="emit JSON")
    p.set_defaults(func=_cmd_pat_validate)

    p = pat_sub.add_parser("extract-dds", help="extract atlas DDS payloads from a .pat file")
    p.add_argument("file", help="path to a .pat file")
    p.add_argument("output_dir", help="directory for extracted .dds files")
    p.add_argument("--force", action="store_true", help="replace existing .dds files")
    p.add_argument("--json", action="store_true", help="emit JSON")
    p.set_defaults(func=_cmd_pat_extract_dds)

    # registry -------------------------------------------------------------
    registry_parser = sub.add_parser("registry", help="work with the resource-format registry")
    registry_sub = registry_parser.add_subparsers(dest="registry_command", required=True)

    p = registry_sub.add_parser("list", help="list registered resource formats")
    p.add_argument("--root", default=".", help="repository root (default: .)")
    p.add_argument("--json", action="store_true", help="emit JSON")
    p.set_defaults(func=_cmd_registry_list)

    p = registry_sub.add_parser("validate", help="validate registry and per-format metadata")
    p.add_argument("--root", default=".", help="repository root (default: .)")
    p.add_argument("--json", action="store_true", help="emit JSON")
    p.set_defaults(func=_cmd_registry_validate)

    # docs -----------------------------------------------------------------
    docs_parser = sub.add_parser("docs", help="repository documentation checks")
    docs_sub = docs_parser.add_subparsers(dest="docs_command", required=True)

    p = docs_sub.add_parser("check", help="check required files, links, registry and assets")
    p.add_argument("--root", default=".", help="repository root (default: .)")
    p.add_argument("--json", action="store_true", help="emit JSON")
    p.set_defaults(func=_cmd_docs_check)

    # mcp ------------------------------------------------------------------
    mcp_parser = sub.add_parser("mcp", help="Model Context Protocol integration")
    mcp_sub = mcp_parser.add_subparsers(dest="mcp_command", required=True)

    p = mcp_sub.add_parser(
        "serve", help="run the read-only MCP server over stdio (newline-delimited JSON-RPC)"
    )
    p.add_argument(
        "--root",
        default=".",
        help="repository root for docs and registry tools (default: .)",
    )
    p.set_defaults(func=_cmd_mcp_serve)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except Uni2ModDocError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except BrokenPipeError:
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
