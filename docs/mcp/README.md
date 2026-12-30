# MCP server

**Status (since 0.2.0; Windows Python under Wine verified in 0.3.0; `UNI2_GAME_DIR` fallback in 0.4.0):**
`uni2-mod-doc mcp serve` runs a local, stdlib-only Model Context Protocol server over
stdio. It exposes only capabilities that already exist in the read-only toolkit: archive
scanning/listing/extraction, PAT inspection/validation/DDS extraction, registry
inspection/validation and repository documentation tools.

It does **not** add new format knowledge or any writer/reconstruction capability. The
same limitations as the CLI apply; see
[reconstruction readiness](../reconstruction/readiness-matrix.md).

## Running

From the repository root:

```bash
PYTHONPATH=src python3 -m uni2_mod_doc mcp serve --root .
```

After `pip install -e .`, use `uni2-mod-doc mcp serve --root /path/to/Uni2-Mod_Doc`.
Use `--root` to point documentation and registry tools at a checkout of this
repository. Archive and PAT tools take explicit file/directory paths in their arguments,
so they work even when `--root` points elsewhere.

`archive_scan` and `archive_extract_path` accept an omitted `d_dir` and fall back to the
server process's `UNI2_GAME_DIR` (documented in `.env.example`); an explicit `d_dir`
argument overrides it. `.env` is not loaded automatically — source it in the environment
that launches the server. The other archive tools still take an explicit index-file path.

The server speaks newline-delimited JSON-RPC 2.0 over stdin/stdout (the MCP stdio
transport). Diagnostics, if any, go to stderr; stdout carries only protocol messages.
It has no network listener and performs no network requests. Close stdin (EOF) to stop
it.

### OpenCode V2 example

Project or global config (`opencode.jsonc`) using the repository checkout:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "uni2-mod-doc": {
        "type": "local",
        "command": [
          "python3",
          "-m",
          "uni2_mod_doc",
          "mcp",
          "serve",
          "--root",
          "/path/to/Uni2-Mod_Doc"
        ],
        "environment": {
          "PYTHONPATH": "/path/to/Uni2-Mod_Doc/src"
        },
        "protocol": "legacy"
      }
    }
  }
}
```

`protocol: "legacy"` is optional: it skips the newer `server/discover` probe and uses
the classic `initialize` handshake described below. Tools are exposed under names such
as `uni2_mod_doc_archive_scan` (or grouped under `tools.uni2_mod_doc` in Code Mode).

### Generic stdio client example

Most MCP clients accept a command/args/env configuration like:

```json
{
  "mcpServers": {
    "uni2-mod-doc": {
      "command": "python3",
      "args": ["-m", "uni2_mod_doc", "mcp", "serve", "--root", "/path/to/Uni2-Mod_Doc"],
      "env": {
        "PYTHONPATH": "/path/to/Uni2-Mod_Doc/src"
      }
    }
  }
}
```

If the package is installed, `command` can be `"uni2-mod-doc"` with
`args: ["mcp", "serve", "--root", "..."]`.

## Protocol support

- **Transport:** stdio, one UTF-8 JSON object per line, no embedded newlines. Messages
  larger than 2 MiB are rejected with a JSON-RPC error.
- **Handshake:** classic `initialize` request, `notifications/initialized`, `ping`, then
  normal operation. Supported protocol revisions are `2024-11-05`, `2025-03-26` and
  `2025-06-18`; a client requesting a supported revision receives that revision echoed,
  otherwise the server replies with `2025-06-18`.
- **Capabilities advertised:** `tools` (static list) and `resources` (static list, no
  subscriptions). There are no `prompts`, `completions`, `logging`, `sampling` or
  `elicitation` capabilities. The newer `server/discover` / 2026-07-28 flow is not
  implemented.
- **Server identity:** `serverInfo.name` is `uni2-mod-doc`; `serverInfo.version` matches
  the package version.
- **Errors:** unknown methods return JSON-RPC `-32601`; malformed requests `-32600`;
  invalid parameters or unknown tools `-32602`; parse failures `-32700`; unknown
  resource URIs `-32002`. Expected tool execution failures (missing file, refused
  overwrite, invalid PAT for extraction) return a normal result with `isError: true`
  and a text message. Validation tools such as `pat_validate` return their findings in
  the JSON payload instead of a protocol error.
- **Tool output:** each successful tool result has one `text` content item containing
  pretty-printed JSON. Responses are deterministic for the same inputs and files.

### Manual smoke test

```bash
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"shell","version":"0"}}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' |
  PYTHONPATH=src python3 -m uni2_mod_doc mcp serve --root .
```

## Tools

Fifteen tools are exposed. Thirteen are read-only; the two extraction tools write files
only to explicit caller-supplied paths. Annotations mark read-only tools with
`readOnlyHint: true`; extraction tools advertise `readOnlyHint: false` and
`destructiveHint: true` because `force` can replace an existing output.

| Tool | Access | What it does | Bounds / notes |
|---|---|---|---|
| `archive_scan` | read-only | Scan and validate every index in a game `d/` directory; optional per-index summaries. | `d_dir` defaults to `UNI2_GAME_DIR`; default omits per-index detail. Returns `ok`, counts, entry sizes, errors, warnings. |
| `archive_index_info` | read-only | Inspect one index file, its referenced archive and entry bounds. | Summary plus `valid` and `issues`. |
| `archive_list_folders` | read-only | List folders in one index with declared counts and unknown fields. | `limit` 1–1000 (default 200), `offset` ≥ 0. |
| `archive_list_entries` | read-only | List entries in one index, optionally filtered by exact folder (case-insensitive). | `limit` 1–1000 (default 200), `offset` ≥ 0; returns `total` and `truncated`. |
| `archive_extract_path` | writes output file | Extract one entry by virtual path from `d/` to an explicit output file. | `d_dir` defaults to `UNI2_GAME_DIR`; refuses existing output unless `force=true`; refuses overwriting the source archive; returns SHA-256. |
| `pat_inspect` | read-only | Structural PAT summary: counts, atlases, RLE completion, DDS metadata, issues. | `include_details=false` by default; details are bounded by `max_items` 1–500 (default 50) with totals/truncation flags. |
| `pat_validate` | read-only | Validate PAT structure, RLE completion and DDS headers. | Returns `ok`, counts, issues; errors are payload data. |
| `pat_extract_dds` | writes output files | Validate a PAT and write atlas DDS payloads to `output_dir` with sanitised names. | Refuses error-level PATs and existing `.dds` files unless `force=true`. |
| `registry_list` | read-only | List registered formats with confidence, tooling, spec and summary. | Uses server `--root`. |
| `registry_get` | read-only | Return one registry entry and full metadata (evidence, limits, flags). | `id` from `registry_list`. |
| `registry_validate` | read-only | Validate registry and metadata consistency/contracts. | Returns `ok` and issues. |
| `docs_list` | read-only | List visible Markdown files with byte sizes. | Optional relative `path_prefix`; hidden/build/output paths excluded. |
| `docs_search` | read-only | Case-insensitive line search; all terms must appear on the same line. | `query` 1–200 chars; `limit` 1–50 (default 10); returns `total`/`truncated`. |
| `docs_read` | read-only | Read one repository Markdown file by relative path. | `max_bytes` 256–262144 (default 131072); rejects non-`.md`, hidden, excluded or escaping paths. |
| `docs_check` | read-only | Run repository required-file/section, skills, link, registry and asset-hygiene checks. | Returns `ok` and issues. |

Tool input schemas use `additionalProperties: false`; unknown or mistyped arguments are
rejected with JSON-RPC `-32602`. All path arguments accept absolute or relative paths as
interpreted by the server process; the caller is responsible for permissions. Extraction
tools never modify the game installation and never delete unrelated files.

## Resources

The server exposes read-only Markdown resources for clients that support MCP resources:

| URI prefix | Contents |
|---|---|
| `uni2://docs/...` | Files under `docs/` in the configured repository root, including the `pt-BR/` and `es/` mirrors. |
| `uni2://skills/...` | Files under `skills/` in the configured repository root, including localized reference copies. |

Examples: `uni2://docs/README.md`, `uni2://docs/pt-BR/README.md`,
`uni2://docs/es/formats/panidatafile-pat.md`,
`uni2://skills/uni2-pat-inspection/SKILL.md`.

`resources/list` returns URI, repository-relative name, `text/markdown` MIME type and
byte size for each file. `resources/read` returns one `text` content item (up to
262,144 bytes) and rejects paths outside those directories, non-Markdown files and
missing files with `-32002`.
`resources/templates/list` returns an empty list; there are no resource subscriptions.
Skills are also available as ordinary local skill files (see
[Skills](../skills/README.md)); the MCP server does not claim the
`io.modelcontextprotocol/skills` extension.

## Safety and limitations

- **Local trust only.** There is no authentication, authorization or multi-user
  isolation. Any local process that can launch the server can call its tools with the
  rights of the account running it. Treat it like a local CLI.
- **Not a sandbox.** File reads/writes use ordinary OS permissions and the toolkit's
  path checks. Never point extraction at the game directory or repository; use a
  temporary directory.
- **Assets stay out of the repository.** Extracted `.pat`/`.dds` files are copyrighted
  game data. `docs check` and the repository policy reject asset extensions.
- **No reconstruction.** No tool writes archives or PAT files, encodes RLE, decodes
  pixels, modifies the game or UNI2-IM, executes add-ons or accesses the network.
- **Wine-tested (0.3.0), not native Windows or in-game.** The 0.3.0 suite, CLI and this MCP
  stdio server passed under Windows Python 3.13.5 via Wine 10 (E-008), including a real-game
  `archive_scan`; the 0.4.0 PAT/MCP/env-fallback additions were verified on Linux (E-021).
  Native Windows, GUI MCP clients and in-game UNI2-IM runtime/add-on behaviour were not tested
  here.
- **Documentation/registry tools need `--root`.** If the package is installed outside a
  repository checkout, point `--root` at a checkout containing `docs/` and
  `schemas/resource-formats/`.

## Testing

`tests/test_mcp.py` starts the real server over stdio as a subprocess and verifies the
`initialize` handshake, `ping`, tool/resource listings, protocol and argument errors,
resource reads and traversal rejection, `UNI2_GAME_DIR` fallback (and its missing-variable
error), and end-to-end calls of every tool class against synthetic archive/PAT fixtures and
this repository. No third-party MCP SDK is required; the CI matrix runs the tests on Linux
Python 3.11, 3.12 and 3.13. The same tests, plus an
MCP smoke test spawning `mcp serve` and scanning the real `d/`, were also run with
Windows Python 3.13.5 under Wine 10 (E-008).

## See also

- [Skills guide](../skills/README.md)
- [Extraction guide](../extraction/README.md)
- [Troubleshooting](../troubleshooting/README.md)
- [Project architecture](../introduction/project-architecture.md)
- [Security policy](../../SECURITY.md)
