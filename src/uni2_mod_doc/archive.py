"""Read-only inspection and extraction for Sys:Celes ``d/`` data archives.

The layout implemented here was verified against the 27 index files in an
installed game's ``d/`` folder and cross-checked with UNI2-IM's
``GameArchive.cpp`` (commit 0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b,
GPL-3.0). This module is an independent MIT-licensed implementation.

Index layout (little-endian):

* 64-byte header: ``folders`` u32, ``files`` u32, unknown u32, archive name
  (52 bytes, ASCII, NUL padded).
* ``folders`` records of 128 bytes: entry count u32, unknown u32, unknown u32,
  folder name (116 bytes, ASCII, NUL padded).
* ``files`` entry records: 80 bytes in the verified game data, 64 bytes
  accepted by UNI2-IM. Each record starts with four u32 fields
  (``field0``, ``field4``, ``size``, ``offset``) followed by the file name
  (64 bytes for 80-byte records, 48 bytes for 64-byte records).

The file size must equal ``64 + folders * 128 + files * entry_size`` exactly.
Archive payloads are never loaded into memory; extraction streams only the
requested byte range.
"""

from __future__ import annotations

import hashlib
import os
import struct
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

from .errors import (
    ArchiveError,
    ArchiveExtractionError,
    ArchiveIntegrityError,
    NotAnIndexError,
)
from .issues import Issue

HEADER_BYTES = 64
ARCHIVE_NAME_BYTES = 52
FOLDER_BYTES = 128
FOLDER_NAME_BYTES = 116
ENTRY_SIZES = (80, 64)
NAME_OFFSET = 16
MAX_FOLDERS = 20_000
MAX_FILES = 200_000
MAX_INDEX_BYTES = 32 * 1024 * 1024
CHUNK_BYTES = 1024 * 1024

_HEADER = struct.Struct("<III")
_FOLDER = struct.Struct("<III")
_ENTRY = struct.Struct("<IIII")


def _is_printable_ascii(text: str) -> bool:
    return bool(text) and all(32 <= ord(char) <= 126 for char in text)


def _decode_c_name(raw: bytes) -> str:
    """Decode a NUL-terminated fixed-width name field.

    Names observed in the installed game are ASCII. Non-ASCII bytes are
    replaced so that inspection never crashes; validation can still flag the
    replacement character.
    """

    return raw.split(b"\0", 1)[0].decode("ascii", errors="replace")


def _is_safe_archive_filename(name: str) -> bool:
    if not _is_printable_ascii(name):
        return False
    if name in (".", ".."):
        return False
    return not any(char in name for char in "/\\:")


def normalize_virtual_path(path: str) -> tuple[str, str]:
    """Split a virtual path such as ``grpdat\\Announce\\round_d00.pat``.

    ``/`` and ``\\`` are accepted as separators. Absolute paths, drive letters,
    empty segments, ``.``/``..`` segments and control characters are rejected.
    """

    if not isinstance(path, str) or not path:
        raise ArchiveExtractionError("virtual path is empty")

    normalised = path.replace("/", "\\")
    if normalised.startswith("\\") or ":" in normalised:
        raise ArchiveExtractionError(f"virtual path must be relative: {path!r}")
    if any(ord(char) < 0x20 or ord(char) == 0x7F for char in normalised):
        raise ArchiveExtractionError(f"virtual path contains control characters: {path!r}")

    segments = normalised.split("\\")
    if any(segment in ("", ".", "..") for segment in segments):
        raise ArchiveExtractionError(f"virtual path contains an unsafe segment: {path!r}")

    if len(segments) < 2:
        raise ArchiveExtractionError(
            f"virtual path needs a folder and a file name: {path!r}"
        )

    return "\\".join(segments[:-1]), segments[-1]


@dataclass(frozen=True)
class ArchiveFolder:
    name: str
    declared_count: int
    unknown1: int
    unknown2: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "declared_count": self.declared_count,
            "unknown1": self.unknown1,
            "unknown2": self.unknown2,
        }


@dataclass(frozen=True)
class ArchiveEntry:
    folder: str
    name: str
    size: int
    offset: int
    field0: int
    field4: int
    archive: str
    record_size: int

    @property
    def virtual_path(self) -> str:
        return f"{self.folder}\\{self.name}" if self.folder else self.name

    def to_dict(self) -> dict[str, Any]:
        return {
            "folder": self.folder,
            "name": self.name,
            "virtual_path": self.virtual_path,
            "size": self.size,
            "offset": self.offset,
            "field0": self.field0,
            "field4": self.field4,
            "archive": self.archive,
            "record_size": self.record_size,
        }


@dataclass
class ArchiveIndex:
    """A parsed data archive index file."""

    source: str
    file_size: int
    header_unknown: int
    archive_name: str
    entry_size: int
    folders: list[ArchiveFolder]
    entries: list[ArchiveEntry]
    path: Path | None = None

    # ------------------------------------------------------------------ parse
    @classmethod
    def from_bytes(cls, data: bytes, *, source: str = "<bytes>") -> "ArchiveIndex":
        size = len(data)
        if size > MAX_INDEX_BYTES:
            raise NotAnIndexError(
                f"file is larger than the {MAX_INDEX_BYTES}-byte index limit"
            )
        if size < HEADER_BYTES:
            raise NotAnIndexError("file is shorter than the 64-byte index header")

        folders_count, files_count, header_unknown = _HEADER.unpack_from(data, 0)
        if not (1 <= folders_count <= MAX_FOLDERS):
            raise NotAnIndexError(
                f"folder count {folders_count} is outside 1..{MAX_FOLDERS}"
            )
        if not (1 <= files_count <= MAX_FILES):
            raise NotAnIndexError(
                f"file count {files_count} is outside 1..{MAX_FILES}"
            )

        entry_size = 0
        for candidate in ENTRY_SIZES:
            expected = HEADER_BYTES + folders_count * FOLDER_BYTES + files_count * candidate
            if expected == size:
                entry_size = candidate
                break
        if entry_size == 0:
            raise NotAnIndexError(
                "file size does not match 64 + folders*128 + files*{80|64} "
                f"for {folders_count} folder(s) and {files_count} file(s)"
            )

        archive_raw = data[12 : 12 + ARCHIVE_NAME_BYTES]
        archive_name = _decode_c_name(archive_raw)
        if not _is_printable_ascii(archive_name):
            raise NotAnIndexError("archive name is empty or not printable ASCII")
        if not _is_safe_archive_filename(archive_name):
            raise NotAnIndexError(f"archive name is not a plain file name: {archive_name!r}")

        folders: list[ArchiveFolder] = []
        offset = HEADER_BYTES
        for _ in range(folders_count):
            count, unknown1, unknown2 = _FOLDER.unpack_from(data, offset)
            name_raw = data[offset + 12 : offset + FOLDER_BYTES]
            folders.append(
                ArchiveFolder(
                    name=_decode_c_name(name_raw),
                    declared_count=count,
                    unknown1=unknown1,
                    unknown2=unknown2,
                )
            )
            offset += FOLDER_BYTES

        declared_total = sum(folder.declared_count for folder in folders)
        if declared_total != files_count:
            raise ArchiveIntegrityError(
                f"folder entry counts sum to {declared_total}, header declares {files_count}"
            )

        entries: list[ArchiveEntry] = []
        name_bytes = entry_size - NAME_OFFSET
        for folder in folders:
            for _ in range(folder.declared_count):
                field0, field4, entry_size_value, entry_offset = _ENTRY.unpack_from(
                    data, offset
                )
                name_raw = data[offset + NAME_OFFSET : offset + NAME_OFFSET + name_bytes]
                entries.append(
                    ArchiveEntry(
                        folder=folder.name,
                        name=_decode_c_name(name_raw),
                        size=entry_size_value,
                        offset=entry_offset,
                        field0=field0,
                        field4=field4,
                        archive=archive_name,
                        record_size=entry_size,
                    )
                )
                offset += entry_size

        if offset != size:
            raise ArchiveIntegrityError(
                f"parsed {offset} of {size} bytes; trailing bytes remain"
            )

        return cls(
            source=source,
            file_size=size,
            header_unknown=header_unknown,
            archive_name=archive_name,
            entry_size=entry_size,
            folders=folders,
            entries=entries,
        )

    @classmethod
    def from_file(cls, path: str | os.PathLike[str]) -> "ArchiveIndex":
        index_path = Path(path)
        try:
            data = index_path.read_bytes()
        except OSError as exc:
            raise ArchiveError(f"cannot read index {index_path}: {exc}") from exc
        index = cls.from_bytes(data, source=str(index_path))
        index.path = index_path
        return index

    # ---------------------------------------------------------------- queries
    def find(self, folder: str, name: str) -> ArchiveEntry | None:
        """Find an entry using UNI2-IM's lookup semantics.

        Exact folder matches (case-insensitive) are tried first, then folders
        whose name ends with the requested folder text (case-insensitive),
        in index order. File names are compared case-insensitively.
        """

        wanted_folder = folder.replace("/", "\\").lower()
        wanted_name = name.replace("/", "\\").lower()

        for candidate in self.folders:
            if candidate.name.lower() != wanted_folder:
                continue
            entry = self._find_in_folder(candidate.name, wanted_name)
            if entry is not None:
                return entry

        for candidate in self.folders:
            if not candidate.name.lower().endswith(wanted_folder):
                continue
            entry = self._find_in_folder(candidate.name, wanted_name)
            if entry is not None:
                return entry

        return None

    def _find_in_folder(self, folder_name: str, wanted_name_lower: str) -> ArchiveEntry | None:
        for entry in self.entries:
            if entry.folder != folder_name:
                continue
            if entry.name.lower() == wanted_name_lower:
                return entry
        return None

    def find_virtual(self, virtual_path: str) -> ArchiveEntry | None:
        folder, name = normalize_virtual_path(virtual_path)
        return self.find(folder, name)

    def iter_folder(self, folder: str) -> Iterable[ArchiveEntry]:
        wanted = folder.replace("/", "\\").lower()
        for entry in self.entries:
            if entry.folder.lower() == wanted:
                yield entry

    # ------------------------------------------------------------- validation
    def validate_entries(self, archive_size: int) -> list[Issue]:
        """Check entry sizes and offsets against the archive's byte size."""

        issues: list[Issue] = []
        for entry in self.entries:
            label = entry.virtual_path or "<empty name>"
            if not entry.name:
                issues.append(
                    Issue(
                        "warning",
                        "empty_entry_name",
                        f"{label} (folder {entry.folder!r}) has an empty file name; "
                        "UNI2-IM ignores such records",
                    )
                )
            if entry.size == 0:
                issues.append(
                    Issue(
                        "warning",
                        "zero_size_entry",
                        f"{label} has size 0; UNI2-IM ignores such records",
                    )
                )
            if entry.offset + entry.size > archive_size:
                issues.append(
                    Issue(
                        "error",
                        "entry_out_of_bounds",
                        f"{label} spans {entry.offset}+{entry.size}, beyond archive "
                        f"{entry.archive} ({archive_size} bytes)",
                    )
                )
        return issues

    def summary_dict(self, *, include_entries: bool = False) -> dict[str, Any]:
        data: dict[str, Any] = {
            "source": self.source,
            "file_size": self.file_size,
            "archive": self.archive_name,
            "header_unknown": self.header_unknown,
            "entry_size": self.entry_size,
            "folders": len(self.folders),
            "entries": len(self.entries),
            "declared_bytes": sum(entry.size for entry in self.entries),
        }
        if include_entries:
            data["entries_detail"] = [entry.to_dict() for entry in self.entries]
        return data


@dataclass
class IndexReport:
    index: ArchiveIndex
    archive_path: Path | None
    archive_size: int | None
    issues: list[Issue] = field(default_factory=list)

    @property
    def has_errors(self) -> bool:
        return any(issue.is_error for issue in self.issues)

    @property
    def valid(self) -> bool:
        return self.archive_size is not None and not self.has_errors

    def to_dict(self) -> dict[str, Any]:
        return {
            **self.index.summary_dict(),
            "archive_path": str(self.archive_path) if self.archive_path else None,
            "archive_size": self.archive_size,
            "valid": self.valid,
            "issues": [issue.to_dict() for issue in self.issues],
        }


@dataclass
class ScanResult:
    d_dir: Path
    d_files: int
    d_bytes: int
    indexes: list[IndexReport]
    errors: list[Issue]
    skipped_non_index: int

    @property
    def valid_indexes(self) -> list[IndexReport]:
        return [report for report in self.indexes if report.valid]

    @property
    def warnings(self) -> list[Issue]:
        return [issue for report in self.indexes for issue in report.issues if not issue.is_error]

    @property
    def all_errors(self) -> list[Issue]:
        return self.errors + [
            issue for report in self.indexes for issue in report.issues if issue.is_error
        ]

    def summary_dict(self, *, include_indexes: bool = True) -> dict[str, Any]:
        valid = self.valid_indexes
        data: dict[str, Any] = {
            "d_dir": str(self.d_dir),
            "d_files": self.d_files,
            "d_bytes": self.d_bytes,
            "indexes_found": len(self.indexes),
            "indexes_valid": len(valid),
            "skipped_non_index_files": self.skipped_non_index,
            "folders": sum(len(report.index.folders) for report in valid),
            "entries": sum(len(report.index.entries) for report in valid),
            "declared_bytes": sum(
                entry.size for report in valid for entry in report.index.entries
            ),
            "entry_sizes": sorted({report.index.entry_size for report in valid}),
            "errors": [issue.to_dict() for issue in self.all_errors],
            "warnings": [issue.to_dict() for issue in self.warnings],
        }
        if include_indexes:
            data["indexes"] = [report.to_dict() for report in self.indexes]
        return data


GAME_DIR_ENV = "UNI2_GAME_DIR"


def resolve_game_dir(value: str | os.PathLike[str] | None = None) -> str:
    """Return an explicit game ``d/`` path or the ``UNI2_GAME_DIR`` fallback.

    An explicit argument always wins, so existing scripts can keep passing the
    path directly. When it is omitted, ``UNI2_GAME_DIR`` (documented in
    ``.env.example``) is used; the CLI, example script and MCP tools all share
    this resolution rule.
    """

    if value is not None:
        resolved = os.fspath(value)
    else:
        resolved = os.environ.get(GAME_DIR_ENV)
    if not resolved:
        raise ArchiveError(
            "d/ directory not given; pass it as an argument or set "
            f"{GAME_DIR_ENV} (see .env.example)"
        )
    return resolved


def scan_game_dir(d_dir: str | os.PathLike[str]) -> ScanResult:
    """Scan a game ``d/`` directory for data archive indexes.

    Like UNI2-IM, every regular file of at most 32 MiB is offered to the index
    parser and files that do not match the index header rules are skipped.
    Unlike UNI2-IM, each parsed index is additionally checked for internal
    consistency and for entries that fall outside its archive file.
    """

    root = Path(d_dir)
    if not root.is_dir():
        raise ArchiveError(f"not a directory: {root}")

    regular_files = sorted((path for path in root.iterdir() if path.is_file()), key=lambda p: p.name)
    d_bytes = sum(path.stat().st_size for path in regular_files)

    reports: list[IndexReport] = []
    top_errors: list[Issue] = []
    skipped = 0

    for path in regular_files:
        size = path.stat().st_size
        if size < HEADER_BYTES or size > MAX_INDEX_BYTES:
            skipped += 1
            continue
        try:
            data = path.read_bytes()
        except OSError as exc:
            top_errors.append(Issue("error", "index_unreadable", f"{path.name}: {exc}"))
            continue
        try:
            index = ArchiveIndex.from_bytes(data, source=path.name)
        except NotAnIndexError:
            skipped += 1
            continue
        except ArchiveError as exc:
            top_errors.append(Issue("error", "index_integrity", f"{path.name}: {exc}"))
            continue

        index.path = path
        archive_path = root / index.archive_name
        issues: list[Issue] = []
        archive_size: int | None = None
        if not archive_path.is_file():
            issues.append(
                Issue(
                    "error",
                    "archive_missing",
                    f"{path.name} references archive {index.archive_name!r}, which is missing",
                )
            )
        else:
            archive_size = archive_path.stat().st_size
            issues.extend(index.validate_entries(archive_size))
        reports.append(
            IndexReport(
                index=index,
                archive_path=archive_path if archive_size is not None else None,
                archive_size=archive_size,
                issues=issues,
            )
        )

    return ScanResult(
        d_dir=root,
        d_files=len(regular_files),
        d_bytes=d_bytes,
        indexes=reports,
        errors=top_errors,
        skipped_non_index=skipped,
    )


def inspect_index_file(
    index_file: str | os.PathLike[str], *, include_entries: bool = False
) -> dict[str, Any]:
    """Load one index file, validate its archive and entries, return metadata.

    Shared by the CLI ``archive info`` command and the MCP server so both
    surfaces report identical validation results.
    """

    index = ArchiveIndex.from_file(index_file)
    assert index.path is not None
    archive_path = index.path.parent / index.archive_name
    issues: list[Issue] = []
    if not archive_path.is_file():
        issues.append(
            Issue(
                "error",
                "archive_missing",
                f"referenced archive is missing: {archive_path}",
            )
        )
        archive_size: int | None = None
    else:
        archive_size = archive_path.stat().st_size
        issues.extend(index.validate_entries(archive_size))
    return {
        **index.summary_dict(include_entries=include_entries),
        "archive_path": str(archive_path),
        "archive_size": archive_size,
        "valid": not any(issue.is_error for issue in issues),
        "issues": [issue.to_dict() for issue in issues],
    }


# ------------------------------------------------------------------ extraction
@dataclass(frozen=True)
class ExtractionResult:
    entry: ArchiveEntry
    output: Path
    bytes_written: int
    sha256: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "entry": self.entry.to_dict(),
            "output": str(self.output),
            "bytes_written": self.bytes_written,
            "sha256": self.sha256,
        }


def _archive_file_for(index: ArchiveIndex) -> Path:
    if index.path is None:
        raise ArchiveExtractionError(
            "index has no source path; load it with ArchiveIndex.from_file()"
        )
    return index.path.parent / index.archive_name


def extract_entry(
    index: ArchiveIndex,
    folder: str,
    name: str,
    output: str | os.PathLike[str],
    *,
    force: bool = False,
    chunk_bytes: int = CHUNK_BYTES,
) -> ExtractionResult:
    """Stream one archive entry to ``output`` without loading the archive."""

    entry = index.find(folder, name)
    if entry is None:
        raise ArchiveExtractionError(
            f"entry not found: folder={folder!r} file={name!r} in {index.source}"
        )
    return _extract_resolved_entry(index, entry, output, force=force, chunk_bytes=chunk_bytes)


def _extract_resolved_entry(
    index: ArchiveIndex,
    entry: ArchiveEntry,
    output: str | os.PathLike[str],
    *,
    force: bool,
    chunk_bytes: int = CHUNK_BYTES,
) -> ExtractionResult:
    if not entry.name or entry.size == 0:
        raise ArchiveExtractionError(
            f"refusing to extract entry ignored by UNI2-IM: {entry.virtual_path!r} "
            f"(name={entry.name!r}, size={entry.size})"
        )
    if not _is_safe_archive_filename(index.archive_name):
        raise ArchiveExtractionError(f"unsafe archive name: {index.archive_name!r}")

    archive_path = _archive_file_for(index)
    try:
        archive_size = archive_path.stat().st_size
    except OSError as exc:
        raise ArchiveExtractionError(f"cannot access archive {archive_path}: {exc}") from exc

    if entry.offset + entry.size > archive_size:
        raise ArchiveExtractionError(
            f"entry {entry.virtual_path} spans {entry.offset}+{entry.size}, "
            f"beyond archive {archive_path} ({archive_size} bytes)"
        )

    out_path = Path(output)
    if out_path.exists() and not force:
        raise ArchiveExtractionError(f"output already exists (use --force to replace): {out_path}")
    try:
        if out_path.exists() and out_path.resolve() == archive_path.resolve():
            raise ArchiveExtractionError("refusing to overwrite the source archive")
    except OSError:
        pass

    out_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = out_path.with_name(out_path.name + ".part")
    digest = hashlib.sha256()
    remaining = entry.size
    written = 0

    try:
        with archive_path.open("rb") as source, temp_path.open("wb") as sink:
            source.seek(entry.offset)
            while remaining > 0:
                block = source.read(min(chunk_bytes, remaining))
                if not block:
                    raise ArchiveExtractionError(
                        f"unexpected end of archive {archive_path} while reading "
                        f"{entry.virtual_path}"
                    )
                sink.write(block)
                digest.update(block)
                remaining -= len(block)
                written += len(block)
        if out_path.exists() and force:
            out_path.unlink()
        os.replace(temp_path, out_path)
    except OSError as exc:
        raise ArchiveExtractionError(f"failed to extract {entry.virtual_path}: {exc}") from exc
    finally:
        if temp_path.exists():
            try:
                temp_path.unlink()
            except OSError:
                pass

    return ExtractionResult(
        entry=entry,
        output=out_path,
        bytes_written=written,
        sha256=digest.hexdigest(),
    )


def extract_virtual_path(
    d_dir: str | os.PathLike[str],
    virtual_path: str,
    output: str | os.PathLike[str],
    *,
    force: bool = False,
) -> ExtractionResult:
    """Locate a virtual path across all valid indexes in ``d/`` and extract it.

    When more than one index contains the path, the first valid index in
    sorted file-name order wins. Use :func:`extract_entry` with an explicit
    index when determinism matters for duplicated virtual paths.
    """

    folder, name = normalize_virtual_path(virtual_path)
    scan = scan_game_dir(d_dir)
    for report in scan.valid_indexes:
        entry = report.index.find(folder, name)
        if entry is not None:
            return _extract_resolved_entry(report.index, entry, output, force=force)

    detail = ""
    errors = scan.all_errors
    if errors:
        detail = f" ({len(errors)} index error(s) in {d_dir})"
    raise ArchiveExtractionError(
        f"virtual path not found in any valid index under {d_dir}: {virtual_path}{detail}"
    )
