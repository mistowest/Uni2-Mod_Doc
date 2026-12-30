"""Minimal stdlib-only MCP server over stdio.

The server exposes the verified, read-only capabilities of
:mod:`uni2_mod_doc` as Model Context Protocol (MCP) tools and resources. It
speaks newline-delimited JSON-RPC 2.0 on stdin/stdout (the MCP stdio
transport), supports the classic ``initialize`` handshake (protocol revisions
2024-11-05, 2025-03-26 and 2025-06-18), and never logs to stdout.

There is no network listener and no authentication: the process runs locally
under the user's account. Extraction tools write only to the explicit output
paths supplied by the caller; all other tools are read-only.
"""

from __future__ import annotations

import json
import sys
import traceback
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable
from urllib.parse import quote

from . import __version__
from . import archive, checks, docs, pat, registry
from .errors import DocsToolError, Uni2ModDocError

SUPPORTED_PROTOCOL_VERSIONS = ("2024-11-05", "2025-03-26", "2025-06-18")
DEFAULT_PROTOCOL_VERSION = "2025-06-18"
MAX_MESSAGE_BYTES = 2 * 1024 * 1024
MAX_RESOURCE_BYTES = docs.MAX_READ_BYTES

# JSON-RPC 2.0 / MCP error codes.
PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603
RESOURCE_NOT_FOUND = -32002

READ_ONLY_ANNOTATIONS = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": False,
}
WRITES_FILES_ANNOTATIONS = {
    "readOnlyHint": False,
    "destructiveHint": True,
    "idempotentHint": False,
    "openWorldHint": False,
}

SERVER_INSTRUCTIONS = (
    "Read-only research server for UNDER NIGHT IN-BIRTH II Sys:Celes modding. "
    "Ground claims in docs_search/docs_read and registry_* results and preserve "
    "confidence labels (CONFIRMED, STRONGLY SUPPORTED, EXPERIMENTAL, UNKNOWN, "
    "UNSUPPORTED). archive_* and pat_* inspect a user-supplied game d/ directory "
    "or extracted files without modifying them; extraction tools write only to "
    "explicitly supplied output paths. Extracted files are copyrighted game "
    "assets: keep them outside repositories and delete them when no longer "
    "needed. No tool writes or reconstructs PAT/archive files, decodes pixels, "
    "edits the game or UNI2-IM, or executes add-ons."
)


class McpError(Exception):
    """A protocol-level JSON-RPC error."""

    def __init__(self, code: int, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


class ToolExecutionError(Exception):
    """A tool ran but failed in a way reported with ``isError: true``."""


@dataclass(frozen=True)
class Tool:
    name: str
    title: str
    description: str
    input_schema: dict[str, Any]
    handler: Callable[[dict[str, Any]], dict[str, Any]]
    annotations: dict[str, bool]

    def to_mcp(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "title": self.title,
            "description": self.description,
            "inputSchema": self.input_schema,
            "annotations": dict(self.annotations),
        }


def _schema_object(
    properties: dict[str, Any] | None = None,
    required: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "type": "object",
        "properties": properties or {},
        "required": required or [],
        "additionalProperties": False,
    }


def _string(description: str, *, min_length: int = 1, max_length: int = 4096) -> dict[str, Any]:
    return {
        "type": "string",
        "description": description,
        "minLength": min_length,
        "maxLength": max_length,
    }


def _integer(description: str, *, default: int, minimum: int, maximum: int) -> dict[str, Any]:
    return {
        "type": "integer",
        "description": description,
        "default": default,
        "minimum": minimum,
        "maximum": maximum,
    }


def _boolean(description: str, *, default: bool = False) -> dict[str, Any]:
    return {"type": "boolean", "description": description, "default": default}


def _validate_arguments(schema: dict[str, Any], arguments: Any) -> None:
    if not isinstance(arguments, dict):
        raise McpError(INVALID_PARAMS, "tool arguments must be a JSON object")
    properties: dict[str, Any] = schema.get("properties", {})
    for key in schema.get("required", []):
        if key not in arguments:
            raise McpError(INVALID_PARAMS, f"missing required argument: {key}")
    unknown = sorted(set(arguments) - set(properties))
    if unknown:
        raise McpError(
            INVALID_PARAMS,
            f"unknown argument(s): {', '.join(unknown)}",
        )
    for key, value in arguments.items():
        spec = properties[key]
        expected = spec.get("type")
        if expected == "string":
            if not isinstance(value, str):
                raise McpError(INVALID_PARAMS, f"argument {key!r} must be a string")
            min_length = spec.get("minLength")
            max_length = spec.get("maxLength")
            if min_length is not None and len(value) < min_length:
                raise McpError(
                    INVALID_PARAMS,
                    f"argument {key!r} must have length at least {min_length}",
                )
            if max_length is not None and len(value) > max_length:
                raise McpError(
                    INVALID_PARAMS,
                    f"argument {key!r} must have length at most {max_length}",
                )
        elif expected == "integer":
            if isinstance(value, bool) or not isinstance(value, int):
                raise McpError(INVALID_PARAMS, f"argument {key!r} must be an integer")
            minimum = spec.get("minimum")
            maximum = spec.get("maximum")
            if minimum is not None and value < minimum:
                raise McpError(INVALID_PARAMS, f"argument {key!r} must be >= {minimum}")
            if maximum is not None and value > maximum:
                raise McpError(INVALID_PARAMS, f"argument {key!r} must be <= {maximum}")
        elif expected == "boolean":
            if not isinstance(value, bool):
                raise McpError(INVALID_PARAMS, f"argument {key!r} must be a boolean")
        else:  # pragma: no cover - schema construction error
            raise McpError(INTERNAL_ERROR, f"unsupported schema type for {key!r}")


def _json_text(payload: dict[str, Any]) -> str:
    return json.dumps(payload, indent=2, ensure_ascii=False)


def _tool_success(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "content": [{"type": "text", "text": _json_text(payload)}],
        "isError": False,
    }


def _tool_error(message: str) -> dict[str, Any]:
    return {
        "content": [{"type": "text", "text": f"error: {message}"}],
        "isError": True,
    }


def _reject_constant(value: str) -> Any:
    raise ValueError(f"non-finite JSON constant: {value}")


class McpServer:
    """MCP request dispatcher and tool host."""

    def __init__(self, root: str | Path = ".") -> None:
        self.root = Path(root).resolve()
        self.tools: list[Tool] = self._build_tools()
        self._tool_map = {tool.name: tool for tool in self.tools}

    # ------------------------------------------------------------------ tools
    def _build_tools(self) -> list[Tool]:
        return [
            Tool(
                name="archive_scan",
                title="Scan game d/ archive indexes",
                description=(
                    "Read-only scan of a UNI2 game d/ directory. Validates every archive "
                    "index, referenced archive size, entry bounds and internal counts. "
                    "Returns summary counts, entry record sizes, errors and warnings; "
                    "set include_indexes=true for per-index details. d_dir may be omitted "
                    "when the server environment defines UNI2_GAME_DIR (see .env.example). "
                    "Never modifies the installation."
                ),
                input_schema=_schema_object(
                    {
                        "d_dir": _string(
                            "Path to the game's d/ directory (default: UNI2_GAME_DIR)."
                        ),
                        "include_indexes": _boolean(
                            "Include per-index summaries in the result.", default=False
                        ),
                    },
                    [],
                ),
                handler=self._tool_archive_scan,
                annotations=READ_ONLY_ANNOTATIONS,
            ),
            Tool(
                name="archive_index_info",
                title="Inspect one archive index",
                description=(
                    "Read-only inspection of one archive index file and its referenced "
                    "archive: folder/entry counts, entry record size, archive path/size, "
                    "validation status and issues. Use archive_list_folders and "
                    "archive_list_entries for contents."
                ),
                input_schema=_schema_object(
                    {"index_file": _string("Path to one index file inside d/.")},
                    ["index_file"],
                ),
                handler=self._tool_archive_index_info,
                annotations=READ_ONLY_ANNOTATIONS,
            ),
            Tool(
                name="archive_list_folders",
                title="List archive folders",
                description=(
                    "List folders in one archive index with declared entry counts and "
                    "unknown fields. Read-only and paginated (default limit 200, max 1000)."
                ),
                input_schema=_schema_object(
                    {
                        "index_file": _string("Path to one index file inside d/."),
                        "limit": _integer(
                            "Maximum folders to return.", default=200, minimum=1, maximum=1000
                        ),
                        "offset": _integer(
                            "Number of folders to skip.", default=0, minimum=0, maximum=100000
                        ),
                    },
                    ["index_file"],
                ),
                handler=self._tool_archive_list_folders,
                annotations=READ_ONLY_ANNOTATIONS,
            ),
            Tool(
                name="archive_list_entries",
                title="List archive entries",
                description=(
                    "List entries (virtual path, size, offset, field0/field4) from one "
                    "archive index, optionally filtered by exact folder name "
                    "(case-insensitive; '/' accepted). Read-only and paginated "
                    "(default limit 200, max 1000)."
                ),
                input_schema=_schema_object(
                    {
                        "index_file": _string("Path to one index file inside d/."),
                        "folder": _string(
                            "Optional exact virtual folder, for example grpdat\\System.",
                            max_length=512,
                        ),
                        "limit": _integer(
                            "Maximum entries to return.", default=200, minimum=1, maximum=1000
                        ),
                        "offset": _integer(
                            "Number of entries to skip.", default=0, minimum=0, maximum=1000000
                        ),
                    },
                    ["index_file"],
                ),
                handler=self._tool_archive_list_entries,
                annotations=READ_ONLY_ANNOTATIONS,
            ),
            Tool(
                name="archive_extract_path",
                title="Extract one archive entry by virtual path",
                description=(
                    "Extract one entry by virtual path (for example "
                    "grpdat/System/sys_combo00.pat) from a d/ directory to an explicit "
                    "output file. Streams bytes and returns size and SHA-256. d_dir may be "
                    "omitted when the server environment defines UNI2_GAME_DIR (see "
                    ".env.example). Refuses existing output unless force=true and refuses "
                    "overwriting the source archive. The game is never modified; extracted "
                    "files are game assets and must be kept outside the repository."
                ),
                input_schema=_schema_object(
                    {
                        "d_dir": _string(
                            "Path to the game's d/ directory (default: UNI2_GAME_DIR)."
                        ),
                        "virtual_path": _string(
                            "Virtual path, for example grpdat/System/sys_combo00.pat.",
                            max_length=1024,
                        ),
                        "output": _string("Destination file path (use a temporary directory)."),
                        "force": _boolean(
                            "Replace an existing output file.", default=False
                        ),
                    },
                    ["virtual_path", "output"],
                ),
                handler=self._tool_archive_extract_path,
                annotations=WRITES_FILES_ANNOTATIONS,
            ),
            Tool(
                name="pat_inspect",
                title="Inspect a .pat file",
                description=(
                    "Read-only structural inspection of a PAniDataFile (.pat): patterns, "
                    "sprites, parts, atlases, RLE completion, embedded DDS metadata and "
                    "validation issues. Returns a bounded summary by default; "
                    "include_details=true adds at most max_items parts and pattern "
                    "summaries. Does not decode pixels or rebuild files."
                ),
                input_schema=_schema_object(
                    {
                        "file": _string("Path to an extracted .pat file."),
                        "include_details": _boolean(
                            "Include bounded part and pattern summaries.", default=False
                        ),
                        "max_items": _integer(
                            "Maximum parts and patterns to include with details.",
                            default=50,
                            minimum=1,
                            maximum=500,
                        ),
                    },
                    ["file"],
                ),
                handler=self._tool_pat_inspect,
                annotations=READ_ONLY_ANNOTATIONS,
            ),
            Tool(
                name="pat_validate",
                title="Validate a .pat file",
                description=(
                    "Validate a .pat file's structure, RLE atlas completion and embedded "
                    "DDS headers. Returns ok plus counts and issues in the JSON payload; "
                    "validation errors do not fail the protocol call. Does not write files."
                ),
                input_schema=_schema_object(
                    {"file": _string("Path to an extracted .pat file.")},
                    ["file"],
                ),
                handler=self._tool_pat_validate,
                annotations=READ_ONLY_ANNOTATIONS,
            ),
            Tool(
                name="pat_extract_dds",
                title="Extract DDS payloads from a .pat file",
                description=(
                    "Validate a .pat file and write each atlas DDS payload into output_dir "
                    "using sanitised file names, returning sizes and SHA-256s. Refuses "
                    "documents with error-level issues and refuses existing .dds files "
                    "unless force=true. Extracted DDS files are game assets: use a "
                    "temporary directory outside the repository."
                ),
                input_schema=_schema_object(
                    {
                        "file": _string("Path to an extracted .pat file."),
                        "output_dir": _string(
                            "Destination directory for extracted .dds files."
                        ),
                        "force": _boolean(
                            "Replace existing .dds files in output_dir.", default=False
                        ),
                    },
                    ["file", "output_dir"],
                ),
                handler=self._tool_pat_extract_dds,
                annotations=WRITES_FILES_ANNOTATIONS,
            ),
            Tool(
                name="registry_list",
                title="List resource formats",
                description=(
                    "List resource formats from the repository's "
                    "schemas/resource-formats/registry.json with confidence, tooling, "
                    "specification path and summary. Read-only; read-only tooling does "
                    "not imply reconstruction support."
                ),
                input_schema=_schema_object(),
                handler=self._tool_registry_list,
                annotations=READ_ONLY_ANNOTATIONS,
            ),
            Tool(
                name="registry_get",
                title="Get one resource format",
                description=(
                    "Return one format's registry entry and full metadata (evidence, "
                    "limits, tooling booleans, reconstruction_implied). Read-only."
                ),
                input_schema=_schema_object(
                    {"id": _string("Registry format id, for example panidatafile-pat.", max_length=128)},
                    ["id"],
                ),
                handler=self._tool_registry_get,
                annotations=READ_ONLY_ANNOTATIONS,
            ),
            Tool(
                name="registry_validate",
                title="Validate resource registry",
                description=(
                    "Validate the repository registry and all per-format metadata files: "
                    "id/name/spec agreement, evidence/limits presence, "
                    "reconstruction_implied=false and tooling consistency. Read-only."
                ),
                input_schema=_schema_object(),
                handler=self._tool_registry_validate,
                annotations=READ_ONLY_ANNOTATIONS,
            ),
            Tool(
                name="docs_list",
                title="List documentation Markdown files",
                description=(
                    "List visible Markdown files in the repository (optionally under a "
                    "relative path prefix such as docs/formats) with byte sizes. Hidden "
                    "and build/output directories are excluded. Read-only."
                ),
                input_schema=_schema_object(
                    {
                        "path_prefix": _string(
                            "Optional relative directory or Markdown file path prefix.",
                            max_length=512,
                        )
                    }
                ),
                handler=self._tool_docs_list,
                annotations=READ_ONLY_ANNOTATIONS,
            ),
            Tool(
                name="docs_search",
                title="Search documentation",
                description=(
                    "Search repository Markdown case-insensitively; every whitespace-"
                    "separated term must appear on the same line. Returns bounded "
                    "path/line/snippet matches with total and truncated flags. Read-only."
                ),
                input_schema=_schema_object(
                    {
                        "query": _string("Search text (1-200 characters).", max_length=200),
                        "limit": _integer(
                            "Maximum matches to return.", default=10, minimum=1, maximum=50
                        ),
                        "path_prefix": _string(
                            "Optional relative directory or Markdown file path prefix.",
                            max_length=512,
                        ),
                    },
                    ["query"],
                ),
                handler=self._tool_docs_search,
                annotations=READ_ONLY_ANNOTATIONS,
            ),
            Tool(
                name="docs_read",
                title="Read a documentation file",
                description=(
                    "Read one Markdown file relative to the repository root (must end in "
                    ".md and stay inside the root). Returns text with file_bytes, "
                    "returned_bytes and truncated; max_bytes defaults to 131072."
                ),
                input_schema=_schema_object(
                    {
                        "path": _string(
                            "Repository-relative path to a Markdown file, for example docs/README.md."
                        ),
                        "max_bytes": _integer(
                            "Maximum bytes to return.",
                            default=docs.DEFAULT_READ_BYTES,
                            minimum=256,
                            maximum=docs.MAX_READ_BYTES,
                        ),
                    },
                    ["path"],
                ),
                handler=self._tool_docs_read,
                annotations=READ_ONLY_ANNOTATIONS,
            ),
            Tool(
                name="docs_check",
                title="Run repository documentation checks",
                description=(
                    "Run repository documentation and hygiene checks: required files and "
                    "sections, skills and translated skill copies, complete pt-BR/Spanish "
                    "documentation translations, internal Markdown links, registry validation "
                    "and forbidden game-asset extensions. Read-only."
                ),
                input_schema=_schema_object(),
                handler=self._tool_docs_check,
                annotations=READ_ONLY_ANNOTATIONS,
            ),
        ]

    # ------------------------------------------------------------ tool bodies
    def _tool_archive_scan(self, args: dict[str, Any]) -> dict[str, Any]:
        scan = archive.scan_game_dir(archive.resolve_game_dir(args.get("d_dir")))
        payload = scan.summary_dict(include_indexes=args.get("include_indexes", False))
        payload["ok"] = not scan.all_errors
        return payload

    def _tool_archive_index_info(self, args: dict[str, Any]) -> dict[str, Any]:
        return archive.inspect_index_file(args["index_file"], include_entries=False)

    def _tool_archive_list_folders(self, args: dict[str, Any]) -> dict[str, Any]:
        index = archive.ArchiveIndex.from_file(args["index_file"])
        limit = args.get("limit", 200)
        offset = args.get("offset", 0)
        total = len(index.folders)
        folders = [folder.to_dict() for folder in index.folders[offset : offset + limit]]
        return {
            "source": index.source,
            "archive": index.archive_name,
            "total": total,
            "offset": offset,
            "limit": limit,
            "folders": folders,
            "truncated": offset + len(folders) < total,
        }

    def _tool_archive_list_entries(self, args: dict[str, Any]) -> dict[str, Any]:
        index = archive.ArchiveIndex.from_file(args["index_file"])
        folder = args.get("folder")
        entries = list(index.entries)
        if folder is not None:
            wanted = folder.replace("/", "\\").lower()
            entries = [entry for entry in entries if entry.folder.lower() == wanted]
        limit = args.get("limit", 200)
        offset = args.get("offset", 0)
        total = len(entries)
        page = [entry.to_dict() for entry in entries[offset : offset + limit]]
        return {
            "source": index.source,
            "archive": index.archive_name,
            "folder": folder,
            "total": total,
            "offset": offset,
            "limit": limit,
            "entries": page,
            "truncated": offset + len(page) < total,
        }

    def _tool_archive_extract_path(self, args: dict[str, Any]) -> dict[str, Any]:
        result = archive.extract_virtual_path(
            archive.resolve_game_dir(args.get("d_dir")),
            args["virtual_path"],
            args["output"],
            force=args.get("force", False),
        )
        return result.to_dict()

    def _tool_pat_inspect(self, args: dict[str, Any]) -> dict[str, Any]:
        doc = pat.load_pat(args["file"])
        include_details = args.get("include_details", False)
        payload = doc.summary_dict(include_details=False)
        if include_details:
            max_items = args.get("max_items", 50)
            parts = list(doc.parts.values())
            patterns = doc.patterns
            payload["parts"] = [part.to_dict() for part in parts[:max_items]]
            payload["patterns"] = [pattern.summary_dict() for pattern in patterns[:max_items]]
            payload["details"] = {
                "max_items": max_items,
                "parts_total": len(parts),
                "patterns_total": len(patterns),
                "parts_truncated": len(parts) > max_items,
                "patterns_truncated": len(patterns) > max_items,
            }
        return payload

    def _tool_pat_validate(self, args: dict[str, Any]) -> dict[str, Any]:
        doc = pat.load_pat(args["file"])
        return {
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

    def _tool_pat_extract_dds(self, args: dict[str, Any]) -> dict[str, Any]:
        doc = pat.load_pat(args["file"])
        if not doc.ok:
            errors = [issue for issue in doc.issues if issue.is_error]
            summary = "; ".join(f"[{issue.code}] {issue.message}" for issue in errors[:5])
            if len(errors) > 5:
                summary += f"; ... ({len(errors) - 5} more error(s))"
            raise ToolExecutionError(
                f"PAT has validation errors; refusing to extract DDS: {summary}"
            )
        result = pat.extract_dds(doc, args["output_dir"], force=args.get("force", False))
        return {
            "source": doc.source,
            "output_dir": args["output_dir"],
            "extracted": result["extracted"],
            "skipped": result["skipped"],
            "warnings": [issue.to_dict() for issue in doc.issues if not issue.is_error],
            "ok": bool(result["extracted"]),
        }

    def _tool_registry_list(self, args: dict[str, Any]) -> dict[str, Any]:
        return {"root": str(self.root), "formats": registry.list_formats(self.root)}

    def _tool_registry_get(self, args: dict[str, Any]) -> dict[str, Any]:
        return registry.get_format(self.root, args["id"])

    def _tool_registry_validate(self, args: dict[str, Any]) -> dict[str, Any]:
        issues = registry.validate_registry(self.root)
        return {"ok": not issues, "issues": [issue.to_dict() for issue in issues]}

    def _tool_docs_list(self, args: dict[str, Any]) -> dict[str, Any]:
        path_prefix = args.get("path_prefix")
        files = docs.list_markdown(self.root, path_prefix=path_prefix)
        return {
            "root": str(self.root),
            "path_prefix": path_prefix,
            "files": files,
            "total": len(files),
        }

    def _tool_docs_search(self, args: dict[str, Any]) -> dict[str, Any]:
        return docs.search_markdown(
            self.root,
            args["query"],
            limit=args.get("limit", docs.DEFAULT_SEARCH_LIMIT),
            path_prefix=args.get("path_prefix"),
        )

    def _tool_docs_read(self, args: dict[str, Any]) -> dict[str, Any]:
        return docs.read_markdown(
            self.root,
            args["path"],
            max_bytes=args.get("max_bytes", docs.DEFAULT_READ_BYTES),
        )

    def _tool_docs_check(self, args: dict[str, Any]) -> dict[str, Any]:
        issues = checks.check_repository(self.root)
        return {"ok": not issues, "issues": [issue.to_dict() for issue in issues]}

    # --------------------------------------------------------------- protocol
    def handle_message(self, message: Any) -> dict[str, Any] | None:
        """Handle one decoded JSON-RPC message; return a response or ``None``."""

        if not isinstance(message, dict):
            return _error_response(None, INVALID_REQUEST, "Invalid Request")
        is_notification = "id" not in message
        request_id = message.get("id")
        if message.get("jsonrpc") != "2.0" or not isinstance(message.get("method"), str):
            if is_notification:
                return None
            return _error_response(request_id, INVALID_REQUEST, "Invalid Request")

        method = message["method"]
        if is_notification or method.startswith("notifications/"):
            return None
        params = message.get("params")
        try:
            result = self._dispatch(method, params)
        except McpError as exc:
            return _error_response(request_id, exc.code, exc.message)
        except Exception as exc:  # pragma: no cover - defensive boundary
            traceback.print_exc(file=sys.stderr)
            return _error_response(request_id, INTERNAL_ERROR, f"Internal error: {exc}")
        return {"jsonrpc": "2.0", "id": request_id, "result": result}

    def _dispatch(self, method: str, params: Any) -> dict[str, Any]:
        if method == "initialize":
            return self._initialize(params)
        if method == "ping":
            return {}
        if method == "tools/list":
            return {"tools": [tool.to_mcp() for tool in self.tools]}
        if method == "tools/call":
            return self._call_tool(params)
        if method == "resources/list":
            return {"resources": self._list_resources()}
        if method == "resources/read":
            return self._read_resource(params)
        if method == "resources/templates/list":
            return {"resourceTemplates": []}
        raise McpError(METHOD_NOT_FOUND, f"Method not found: {method}")

    def _initialize(self, params: Any) -> dict[str, Any]:
        if params is None:
            params = {}
        if not isinstance(params, dict):
            raise McpError(INVALID_PARAMS, "initialize params must be an object")
        requested = params.get("protocolVersion")
        protocol = (
            requested if requested in SUPPORTED_PROTOCOL_VERSIONS else DEFAULT_PROTOCOL_VERSION
        )
        return {
            "protocolVersion": protocol,
            "capabilities": {
                "tools": {"listChanged": False},
                "resources": {"subscribe": False, "listChanged": False},
            },
            "serverInfo": {"name": "uni2-mod-doc", "version": __version__},
            "instructions": SERVER_INSTRUCTIONS,
        }

    def _call_tool(self, params: Any) -> dict[str, Any]:
        if not isinstance(params, dict):
            raise McpError(INVALID_PARAMS, "tools/call params must be an object")
        name = params.get("name")
        if not isinstance(name, str) or not name:
            raise McpError(INVALID_PARAMS, "tools/call requires a tool name")
        tool = self._tool_map.get(name)
        if tool is None:
            raise McpError(INVALID_PARAMS, f"Unknown tool: {name}")
        arguments = params.get("arguments", {})
        if arguments is None:
            arguments = {}
        _validate_arguments(tool.input_schema, arguments)
        try:
            payload = tool.handler(arguments)
        except (ToolExecutionError, Uni2ModDocError, OSError, ValueError) as exc:
            return _tool_error(str(exc))
        return _tool_success(payload)

    # -------------------------------------------------------------- resources
    def _list_resources(self) -> list[dict[str, Any]]:
        resources: list[dict[str, Any]] = []
        for kind, label in (("docs", "Documentation"), ("skills", "Agent skill")):
            base = self.root / kind
            if not base.is_dir():
                continue
            for item in docs.list_markdown(self.root, path_prefix=kind):
                relative = item["path"][len(kind) + 1 :]
                uri = f"uni2://{kind}/{quote(relative, safe='/._-')}"
                resources.append(
                    {
                        "uri": uri,
                        "name": item["path"],
                        "description": f"{label}: {item['path']}",
                        "mimeType": "text/markdown",
                        "size": item["bytes"],
                    }
                )
        return resources

    def _read_resource(self, params: Any) -> dict[str, Any]:
        if not isinstance(params, dict) or not isinstance(params.get("uri"), str):
            raise McpError(INVALID_PARAMS, "resources/read requires a string uri")
        uri = params["uri"]
        for kind in ("docs", "skills"):
            if not uri.startswith(f"uni2://{kind}/"):
                continue
            try:
                relative = docs.resource_relative_path(uri, kind)
                result = docs.read_markdown(
                    self.root / kind, relative, max_bytes=MAX_RESOURCE_BYTES
                )
            except (DocsToolError, Uni2ModDocError) as exc:
                raise McpError(RESOURCE_NOT_FOUND, f"Resource not found: {uri}") from exc
            return {
                "contents": [
                    {
                        "uri": uri,
                        "mimeType": "text/markdown",
                        "text": result["text"],
                    }
                ]
            }
        raise McpError(RESOURCE_NOT_FOUND, f"Resource not found: {uri}")


def _error_response(
    request_id: Any, code: int, message: str
) -> dict[str, Any]:
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "error": {"code": code, "message": message},
    }


def _write_message(stream: Any, payload: dict[str, Any]) -> None:
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    stream.write(data + b"\n")
    stream.flush()


def serve_stdio(
    root: str | Path = ".",
    *,
    instream: Any | None = None,
    outstream: Any | None = None,
) -> int:
    """Run the MCP stdio loop until EOF.

    ``instream``/``outstream`` default to ``sys.stdin.buffer``/``sys.stdout.buffer``
    and must be binary newline-delimited streams. Returning ``0`` means the peer
    closed the input cleanly.
    """

    server = McpServer(root)
    incoming = instream if instream is not None else sys.stdin.buffer
    outgoing = outstream if outstream is not None else sys.stdout.buffer

    while True:
        raw = incoming.readline(MAX_MESSAGE_BYTES + 2)
        if not raw:
            return 0
        content = raw[:-1] if raw.endswith(b"\n") else raw
        if content.endswith(b"\r"):
            content = content[:-1]
        oversized = len(content) > MAX_MESSAGE_BYTES or (
            len(raw) == MAX_MESSAGE_BYTES + 2 and not raw.endswith(b"\n")
        )
        if oversized:
            while raw and not raw.endswith(b"\n"):
                raw = incoming.readline(MAX_MESSAGE_BYTES + 2)
            _write_message(
                outgoing,
                _error_response(None, INVALID_REQUEST, "Message too large"),
            )
            continue
        if not raw.strip():
            continue
        try:
            text = raw.decode("utf-8")
            message = json.loads(text, parse_constant=_reject_constant)
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
            _write_message(outgoing, _error_response(None, PARSE_ERROR, "Parse error"))
            continue
        response = server.handle_message(message)
        if response is not None:
            _write_message(outgoing, response)
