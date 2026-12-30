# Troubleshooting

Common problems with the `uni2-mod-doc` toolkit, its local MCP server and Agent Skills, repository
checks and UNI2-IM integration. Each entry separates what is **CONFIRMED** from source or this
project's code from runtime issues that were **not** reproduced on Windows here.

## Toolkit and repository

### `python3 -m uni2_mod_doc` says "No module named uni2_mod_doc"

The package lives under `src/`. Either set `PYTHONPATH=src` or install it:

```bash
PYTHONPATH=src python3 -m uni2_mod_doc --version
# or
python3 -m pip install -e .
uni2-mod-doc --version
```

Requires Python 3.11 or newer; there are no third-party dependencies.

### `archive scan` finds 0 indexes

Pass the game's **`d/` directory**, not the game root, or configure `UNI2_GAME_DIR`:

```bash
uni2-mod-doc archive scan "/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d"
# or copy .env.example to .env, set UNI2_GAME_DIR, source it, then:
uni2-mod-doc archive scan
```

The scanner only looks at regular files directly in the directory you pass or the
environment variable supplies. Files smaller than
64 bytes or larger than 32 MiB, and files that do not satisfy the index header/size rules, are
counted as skipped non-index files (CONFIRMED: `src/uni2_mod_doc/archive.py`).

### `archive scan` says `d/ directory not given`

Neither a `d_dir` argument nor `UNI2_GAME_DIR` was provided. Pass the game's `d/`
directory explicitly or set `UNI2_GAME_DIR` (copy `.env.example` to `.env`, edit it, and
source it with `set -a; . ./.env; set +a`). `.env` is never loaded automatically, and the
CLI, example and MCP archive tools all return an error when neither source is present.

### `archive extract` refuses to overwrite

Existing outputs are refused unless `--force` is passed. The tool also refuses to write over the
source archive or index even with `--force`. Choose a new output path or pass `--force` only when
replacing your own temporary copy.

### `archive extract-path` says the path is invalid or not found

- The virtual path must be relative and contain a folder and a file name, for example
  `grpdat/System/sys_combo00.pat`. `/` is normalised to `\`.
- Absolute paths, drive colons, control characters, empty segments and `.`/`..` segments are
  rejected by design.
- Lookup tries exact folder name first, then folder-name suffix, case-insensitively (mirroring
  UNI2-IM). Our `extract-path` searches valid indexes in sorted index-file-name order and picks
  the first match; it does not claim to reproduce UNI2-IM's global folder order across archives.
- Run `archive scan <d_dir> --indexes --json` to see which indexes and folders exist.

### `pat validate` reports errors

`pat validate` exits with code 1 when error-level issues exist. Common codes:

- `missing_signature` / `file_too_short` (errors): the file does not start with `PAniDataFile` or
  is shorter than the `0x20` body offset. Our parser checks the signature at offset 0 and expects
  `_END`; `PatReader.cpp` itself does not check the signature.
- `missing_end_marker` / `trailing_bytes_after_end` (warnings): the top-level scan stopped without
  seeing `_END`, or bytes follow `_END`. These are reported by `pat inspect` and `pat validate` JSON
  but do not by themselves make `pat validate` exit non-zero. Truncated pattern/part/atlas headers
  are errors (`pattern_header_truncated`, `pattern_name_truncated`, `part_name_truncated`,
  `atlas_data_outside_file`).
- `rle_incomplete` (error) / `rle_stream_truncated` (warning): the RLE stream ended before
  `plainLen` bytes were written, or the declared stream length runs past end of file;
  `atlas_data_outside_file` (error) means the stream starts beyond the file. `pat inspect` shows
  `rle_complete`, `rle_written`, `rle_consumed`, `stream_bytes` and `plain_bytes`.
- `atlas_dds_header_invalid` (error): an atlas payload does not begin with a 128-byte `DDS `
  header with `dwSize == 124`.
- `atlas_dds_dimension_mismatch` / `atlas_dds_size_mismatch` (warnings): the DDS header
  dimensions or payload length disagree with the atlas header.

`pat inspect` always exits 0 and prints issues; use `pat validate` for a non-zero exit on errors.
Check the issue severity in the output or JSON, not just the presence of an issue.

### `pat extract-dds` refuses to run or extracts nothing

- It refuses documents with any error-level issue. Run `pat validate` first.
- Atlases with an unsupported format (anything other than DXT1, DXT5 or numeric 21/22/23/25/26)
  or an empty payload produce no DDS and are reported in `skipped`.
- Existing `.dds` outputs are refused unless `--force`. Use a fresh output directory under
  `/tmp` or `%TEMP%`.
- Extracted `.dds` files are game assets. Do not place them in this repository; `docs check`
  rejects `.dds` files.

### `docs check` fails with `forbidden_asset_extension`

A file with an asset/binary extension (for example `.pat`, `.dds`, `.wav`, `.png`, `.dll`, `.zip`,
`.dat`, `.d`) exists in the tree outside ignored output directories. Delete or move it outside the
repository. The check is intentional; see [SECURITY.md](../../SECURITY.md).

### `docs check` fails with `broken_link`

A relative Markdown link points to a path that does not exist. Anchors (`#...`) and external
`http(s)://` URLs are ignored. Note that code spans and fenced blocks are stripped before link
checking.

### `registry validate` fails

Check that `schemas/resource-formats/registry.json` and each metadata JSON agree on `id`, `name`,
`confidence` and `spec`/`specification`, that `reconstruction_implied` is `false`, that no
`write`/`reconstruct` flag is true, and that registry `tooling` is non-empty exactly when a
metadata tooling flag is true. See [formats/README.md](../formats/README.md).

### The MCP client cannot start or connect to `uni2-mod-doc`

- `mcp serve` is a **stdio** process, not a network server: it writes protocol messages to stdout
  and reads newline-delimited JSON-RPC from stdin, then exits on EOF. There is no port or URL to
  connect to.
- Launch it with `PYTHONPATH=src python3 -m uni2_mod_doc mcp serve --root /path/to/Uni2-Mod_Doc`
  from the repository root, or install the package (`pip install -e .`) and use
  `uni2-mod-doc mcp serve --root ...`. The `--root` must point at a checkout containing `docs/`
  and `schemas/resource-formats/` for docs/registry tools; archive/PAT tools take explicit paths.
- The server implements the classic `initialize` handshake (`2024-11-05`, `2025-03-26`,
  `2025-06-18`). It does not implement `server/discover` or the 2026-07-28 draft. If a client probes
  that first, configure the classic handshake; for OpenCode V2 add `"protocol": "legacy"` to the
  server entry in `mcp.servers`. See [MCP server](../mcp/README.md) for configurations.
- If you run the server manually, remember it waits for input and produces nothing until it
  receives a line; close stdin (Ctrl-D) to stop it. Logs or tracebacks go to stderr only.

### MCP tool returns `isError: true` or a JSON-RPC error

- `isError: true` is an expected **tool execution failure**: missing file, invalid `.pat` refusing
  DDS extraction, refused overwrite (pass `force: true` only for your own temporary output),
  unsafe path, oversized input, or a docs path that is not a visible `.md` file. The text content
  starts with `error:` and explains the cause.
- `-32602` (invalid params) means the request shape is wrong: unknown tool, missing required
  argument, unknown extra argument, wrong type, or an out-of-range integer. Check the tool table
  and bounds in [MCP server](../mcp/README.md).
- `-32002` means an unknown, missing or excluded `uni2://docs/...` / `uni2://skills/...` resource.
- `-32601` means the method is not implemented (for example prompts or completions); only
  `initialize`, `ping`, `tools/*` and `resources/*` are supported.
- `pat_validate` and `registry_validate` return their findings in the JSON payload (`ok: false`
  and `issues`) with `isError: false`; a failed validation is not a protocol failure.

### `docs_read`, `docs_search` or a resource behaves unexpectedly

- `docs_read` paths are repository-relative, must end in `.md`, and may not be absolute, contain
  `..`, or point into hidden directories or `out/`, `extracted/`, `build/`, `dist/`. Reads are
  capped at `max_bytes` (default 128 KiB, maximum 256 KiB) and report `truncated`.
- `docs_search` requires **every** whitespace-separated term to appear on the **same line**
  (case-insensitive), returns at most `limit` matches (default 10, max 50) and reports `total` and
  `truncated`. Use `path_prefix` to narrow to a folder such as `docs/formats`.
- MCP resources only cover `docs/` and `skills/`. `resources/list` shows the exact URIs; use
  `resources/read` with one of them rather than constructing a path.

### An Agent Skill is not discovered by OpenCode

- Skill IDs come from the path, not from the frontmatter `name`: `skills/uni2-pat-inspection/SKILL.md`
  has ID `uni2-pat-inspection`. Files must be named exactly `SKILL.md` inside the skill directory
  (or be a root-level `.md` in a configured source).
- A missing or empty `description` prevents OpenCode from advertising the skill. `docs check`
  requires `name`, `description` (≤1024 characters) and a non-empty body.
- OpenCode resolves the relative `"./skills"` entry in `opencode.json` from the **active working
  directory**, not from the config file. Start OpenCode in the repository root or use an absolute
  path in a global config. Check `skill` permissions and look for a later source overriding the
  same ID. See [Skills](../skills/README.md).

### `docs check` fails with skill errors

The check requires `opencode.json`, `docs/mcp/README.md`, `docs/skills/README.md` and the four
skills in `REQUIRED_SKILLS`. Typical codes: `missing_skills_dir`, `missing_skill`,
`missing_skill_manifest`, `skill_id_invalid` (must be lowercase kebab-case, 1–64 chars),
`skill_frontmatter_missing` (must start with `---`), `skill_name_missing`,
`skill_description_missing`, `skill_description_too_long`, `skill_body_empty`. Fix the
`skills/<id>/SKILL.md` file or refer to [Skills authoring rules](../skills/README.md).

### The real-game test is skipped

`tests/test_real_game.py` runs only when `UNI2_GAME_DIR` is set to the game's `d/` directory:

```bash
UNI2_GAME_DIR="/path/to/UNDER NIGHT IN-BIRTH II Sys Celes/d" \
  PYTHONPATH=src python3 -m unittest tests.test_real_game -v
```

The same variable can be stored in `.env` (ignored by git) and sourced before running.
The three opt-in tests are read-only, extract sample/edge-case `.pat` files to temporary
directories and delete them. Without the variable they skip cleanly so CI never needs game
files.

## UNI2-IM behaviour

These items come from reading UNI2-IM source at commit
`0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b`; see
[doc-source-discrepancies.md](../research/doc-source-discrepancies.md). Runtime symptoms on
Windows were not reproduced here.

### A module enabled by an add-on is not active

- Module activation happens before the startup freeze. Enabling an add-on after launch requires a
  restart for module activation.
- Add-on activation is in-memory: it does not write `Modules.ini`. Check the module's own
  `[Modules]` value in `UNI2-IM\Config\Modules.ini`.
- Unknown module tokens are ignored. Use one of the 14 catalogue keys; internal enum names such as
  `Id_Training` are not accepted.
- Streamer mode suppresses `Music`, `Subtitles`, `Palettes`, `Stages`, `VoicesAndSound`,
  `GamePatches`, `CharacterArt` and `ModPacks` at freeze, even if requested by an add-on.
- Fresh installs and repaired configs can have different defaults (all 14 on vs. 7 on/7 off);
  do not assume a repaired `Modules.ini` matches a fresh one (D-10).

### Disabling an add-on did not switch its module off

`AddonManager::SetEnabled` updates configuration and reloads Lua where applicable, but it does
not rewrite `Modules.ini` or clear frozen flags; disabling an add-on with modules sets a restart
requirement (D-05). After restart, the module follows `Modules.ini` unless another enabled add-on
requests it.

### An asset in an add-on's `Assets = ...` list is not loaded

`Assets` in `addon.ini` is stored and displayed only; no consumer reads it (D-04). Place files in
the conventional folder (`BasePals/`, `Patches/`, `StageIcons/`, `Shaders/`) inside an enabled
add-on. Asset consumers cache or scan once per process, so restart after changing assets.

### Shader changes in an add-on do not take effect

An add-on's `Shaders/` folder is only a seed. `ShaderPack::InstallBundled` copies files into
`UNI2-IM\Shaders` once per version stamp and never overwrites existing files. Edit files in
`UNI2-IM\Shaders` or remove/rename the installed copy, then restart.

### A native add-on does not load

Source-confirmed failure paths (`src/Addons/AddonManager.cpp:976-1013`):

- DLL path escapes the add-on folder or is absolute (`AddonPaths::ResolveContained` rejects it).
- `LoadLibraryA` fails (wrong architecture, missing dependency, corrupt file). The game is x86;
  the DLL must be 32-bit x86.
- `UNI2_AddonInit` export is missing, or the function returns `false`.
- `addon.ini` lacks a readable `[Addon]` section or has no `Native`/`Dll` key.
- The add-on is disabled in `Config\Addons.ini`.
- If both `Entry` and `Native` are declared, native loading happens only if the Lua entry loaded
  successfully.

Note that the loader does not pre-check the API version; the add-on must inspect
`host->apiVersion` itself. Source says version 7; the guide's v2 example is stale (D-01).

### Installing from a GitHub repository fails

GitHub installs require the latest release to expose a parseable `addon-manifest.json` (or
fallback `manifest.json`) and a release ZIP asset. There is no branch/`main` zipball fallback
(D-06). Publish a release with the manifest and ZIP. Direct URLs and Google Drive links require a
ZIP and always show the unsigned-download warning and confirmation (D-11).

### `repo.txt` / add-on updates behave unexpectedly

- The in-game check starts when the game directory has a non-empty `repo.txt` or when
  `[Mod] CheckAddonUpdates` (default `1`) is enabled and at least one add-on is installed.
- `repo.txt` accepts `owner/repo`, GitHub URLs and direct links; comments start with `#` or `;`.
  The parser accepts `http://` direct URLs, but install paths require HTTPS, so plain-HTTP entries
  are effectively unusable.
- The loader merges `repo.txt` from the game directory and loader directory; the in-game check
  reads only the game directory.
- Version comparison is numeric up to four integers or case-insensitive tag comparison, not full
  semver with prerelease ordering. A remote non-empty version/tag can be treated as an update.
- Update extraction copies over the target without deleting stale files; pure Lua add-ons can
  reload, others need a restart.
- Missing/malformed checksums on normal add-on installs warn and ask for confirmation; mismatches
  fail. Official asset bootstrap aborts on any inspection warning.

### Update check or privacy expectations

UNI2-IM's README's network list is incomplete (D-09). Source shows network activity for core
updates, add-on update checks (`CheckAddonUpdates` default `1`), `repo.txt` sync, loader
catalog/manifest/icon/ZIP downloads and optional `UpdateOnStart`. No telemetry was found in the
audited code, but this is a source audit, not a network capture. There is no code signing; SHA-256
is checked against manifests fetched over HTTPS/GitHub.

### General safety

- UNI2-IM is a game modification with hooks and native/Lua execution; there is no sandbox. Keep
  backups and test in a copy if possible.
- Never edit `d/` archives directly for research. Use extraction to a temporary directory and
  leave the installation read-only.
- See [SECURITY.md](../../SECURITY.md) for reporting tool vulnerabilities.

## Still stuck?

Check [research/open-questions.md](../research/open-questions.md) for known unknowns, then open
an issue with the exact command, tool version, Python version and output. Do not attach game
assets or extracted files; hashes and counts are enough.
