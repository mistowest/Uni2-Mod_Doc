"""Read-only Markdown listing, search and full-text reads.

These helpers back the MCP documentation tools and keep all paths confined to
the repository root. They never follow a path outside the root and only read
``.md`` files. No network access or external index is involved.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.parse import unquote

from .errors import DocsToolError

EXCLUDED_TOP_LEVEL = ("out", "extracted", "build", "dist")
DEFAULT_READ_BYTES = 128 * 1024
MAX_READ_BYTES = 256 * 1024
DEFAULT_SEARCH_LIMIT = 10
MAX_SEARCH_LIMIT = 50
SNIPPET_CHARS = 300


def _root_path(root: str | Path) -> Path:
    base = Path(root).resolve()
    if not base.is_dir():
        raise DocsToolError(f"repository root is not a directory: {root}")
    return base


def _relative_parts(path: Path, base: Path) -> tuple[str, ...]:
    try:
        return path.resolve().relative_to(base).parts
    except ValueError as exc:
        raise DocsToolError(f"path escapes repository root: {path}") from exc


def _is_excluded(parts: tuple[str, ...]) -> bool:
    if not parts:
        return True
    if any(part.startswith(".") for part in parts):
        return True
    if parts[0] in EXCLUDED_TOP_LEVEL:
        return True
    return False


def _resolve_prefix(base: Path, path_prefix: str | None) -> Path:
    if path_prefix is None:
        return base
    if not isinstance(path_prefix, str) or not path_prefix.strip():
        raise DocsToolError("path_prefix must be a non-empty relative path")
    normalised = path_prefix.replace("\\", "/")
    if normalised.startswith("/") or ":" in normalised:
        raise DocsToolError(f"path_prefix must be relative: {path_prefix!r}")
    parts = tuple(part for part in normalised.split("/") if part not in ("", "."))
    if not parts or any(part == ".." for part in parts):
        raise DocsToolError(f"path_prefix contains an unsafe segment: {path_prefix!r}")
    candidate = (base / Path(*parts)).resolve()
    try:
        relative = candidate.relative_to(base)
    except ValueError as exc:
        raise DocsToolError(f"path_prefix escapes repository root: {path_prefix!r}") from exc
    if _is_excluded(relative.parts):
        raise DocsToolError(f"path_prefix points at an excluded directory: {path_prefix!r}")
    if not candidate.exists():
        raise DocsToolError(f"path_prefix does not exist: {path_prefix!r}")
    return candidate


def iter_markdown_files(
    root: str | Path, *, path_prefix: str | None = None
) -> list[Path]:
    """Return Markdown files under ``root`` (optionally under ``path_prefix``).

    Hidden directories, VCS metadata and build/output directories are skipped,
    matching :mod:`uni2_mod_doc.checks`.
    """

    base = _root_path(root)
    target = _resolve_prefix(base, path_prefix)

    candidates: list[Path]
    if target.is_file():
        if target.suffix.lower() != ".md":
            return []
        candidates = [target]
    elif target.is_dir():
        candidates = list(target.rglob("*.md"))
    else:
        return []

    files: list[Path] = []
    for path in candidates:
        if not path.is_file() or path.suffix.lower() != ".md":
            continue
        try:
            relative = path.resolve().relative_to(base)
        except ValueError:
            continue
        if _is_excluded(relative.parts):
            continue
        files.append(path)
    files.sort(key=lambda item: item.relative_to(base).as_posix())
    return files


def list_markdown(
    root: str | Path, *, path_prefix: str | None = None
) -> list[dict[str, Any]]:
    """Return metadata for every visible Markdown file under ``root``."""

    base = _root_path(root)
    result: list[dict[str, Any]] = []
    for path in iter_markdown_files(base, path_prefix=path_prefix):
        relative = path.relative_to(base).as_posix()
        try:
            size = path.stat().st_size
        except OSError as exc:
            raise DocsToolError(f"cannot stat {relative}: {exc}") from exc
        result.append({"path": relative, "bytes": size})
    return result


def search_markdown(
    root: str | Path,
    query: str,
    *,
    limit: int = DEFAULT_SEARCH_LIMIT,
    path_prefix: str | None = None,
) -> dict[str, Any]:
    """Search visible Markdown files case-insensitively.

    All whitespace-separated terms must occur on the same line. Matching lines
    are returned in sorted path and line order, bounded by ``limit``.
    """

    if not isinstance(query, str) or not query.strip():
        raise DocsToolError("query must be non-empty text")
    cleaned_query = query.strip()
    if len(cleaned_query) > 200:
        raise DocsToolError("query must be at most 200 characters")
    if not isinstance(limit, int) or isinstance(limit, bool) or not (1 <= limit <= MAX_SEARCH_LIMIT):
        raise DocsToolError(f"limit must be an integer in 1..{MAX_SEARCH_LIMIT}")

    terms = cleaned_query.lower().split()
    base = _root_path(root)
    matches: list[dict[str, Any]] = []
    total = 0

    for path in iter_markdown_files(base, path_prefix=path_prefix):
        relative = path.relative_to(base).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise DocsToolError(f"cannot read {relative}: {exc}") from exc
        if len(text.encode("utf-8")) > 4 * 1024 * 1024:
            raise DocsToolError(f"refusing to search oversized Markdown file: {relative}")
        for line_number, line in enumerate(text.splitlines(), start=1):
            lowered = line.lower()
            if not all(term in lowered for term in terms):
                continue
            total += 1
            if len(matches) >= limit:
                continue
            snippet = line.strip()
            if len(snippet) > SNIPPET_CHARS:
                snippet = snippet[: SNIPPET_CHARS - 3] + "..."
            matches.append({"path": relative, "line": line_number, "text": snippet})

    return {
        "query": cleaned_query,
        "terms": terms,
        "path_prefix": path_prefix,
        "matches": matches,
        "total": total,
        "truncated": total > len(matches),
    }


def read_markdown(
    root: str | Path,
    relative_path: str,
    *,
    max_bytes: int = DEFAULT_READ_BYTES,
) -> dict[str, Any]:
    """Read one Markdown file relative to ``root`` with a byte cap.

    Absolute paths, ``..`` segments, hidden/excluded paths and non-Markdown
    files are rejected. When the file exceeds ``max_bytes`` the returned text is
    truncated and ``truncated`` is true.
    """

    if not isinstance(relative_path, str) or not relative_path.strip():
        raise DocsToolError("path must be a non-empty relative path")
    if not isinstance(max_bytes, int) or isinstance(max_bytes, bool) or not (
        1 <= max_bytes <= MAX_READ_BYTES
    ):
        raise DocsToolError(f"max_bytes must be an integer in 1..{MAX_READ_BYTES}")

    normalised = relative_path.replace("\\", "/")
    if normalised.startswith("/") or ":" in normalised:
        raise DocsToolError(f"path must be relative: {relative_path!r}")
    raw_parts = normalised.split("/")
    if any(part in ("", ".", "..") for part in raw_parts):
        raise DocsToolError(f"path contains an unsafe segment: {relative_path!r}")
    if any(part.startswith(".") for part in raw_parts):
        raise DocsToolError(f"path contains a hidden segment: {relative_path!r}")
    if not normalised.lower().endswith(".md"):
        raise DocsToolError(f"only Markdown files can be read: {relative_path!r}")
    if _is_excluded(tuple(raw_parts)):
        raise DocsToolError(f"path is in an excluded directory: {relative_path!r}")

    base = _root_path(root)
    candidate = (base / Path(*raw_parts)).resolve()
    try:
        relative = candidate.relative_to(base)
    except ValueError as exc:
        raise DocsToolError(f"path escapes repository root: {relative_path!r}") from exc
    if _is_excluded(relative.parts):
        raise DocsToolError(f"path is in an excluded directory: {relative_path!r}")
    if not candidate.is_file():
        raise DocsToolError(f"Markdown file not found: {relative_path!r}")

    try:
        total_bytes = candidate.stat().st_size
        with candidate.open("rb") as stream:
            raw = stream.read(max_bytes + 1)
    except OSError as exc:
        raise DocsToolError(f"cannot read {relative.as_posix()}: {exc}") from exc

    truncated = len(raw) > max_bytes or total_bytes > max_bytes
    if len(raw) > max_bytes:
        raw = raw[:max_bytes]
    text = raw.decode("utf-8", errors="replace")

    return {
        "path": relative.as_posix(),
        "file_bytes": total_bytes,
        "returned_bytes": len(raw),
        "truncated": truncated,
        "max_bytes": max_bytes,
        "text": text,
    }


def resource_relative_path(uri: str, kind: str) -> str:
    """Extract the path part of ``uni2://<kind>/...`` resources."""

    prefix = f"uni2://{kind}/"
    if not isinstance(uri, str) or not uri.startswith(prefix):
        raise DocsToolError(f"unsupported resource URI: {uri!r}")
    relative = unquote(uri[len(prefix) :])
    if not relative or not relative.lower().endswith(".md"):
        raise DocsToolError(f"resource URI must point to a Markdown file: {uri!r}")
    return relative
