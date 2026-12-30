# Security Policy

## Scope

Uni2-Mod_Doc is a documentation repository and a read-only command-line toolkit that parses
untrusted binary files (game archive indexes, referenced archives and `PAniDataFile` `.pat`
files). This policy covers:

- the Python package in `src/uni2_mod_doc/`, its CLI and the local MCP server (`mcp serve`);
- the Agent Skills under `skills/` and their `SKILL.md` instructions (plus reference
  translations);
- repository checks that may run in CI, including translation completeness checks;
- documentation, including the pt-BR and Spanish mirrors, that could lead users to unsafe practices.

It does **not** cover UNI2-Improvement-Mod, the game executable, or third-party community tools.
Report issues in those projects to their respective maintainers.

## Reporting a vulnerability

Please report suspected vulnerabilities **privately**, not in a public issue. Use GitHub's
private vulnerability reporting on the repository (`Security` → `Report a vulnerability`) or
contact the maintainer (`@mistowest`) through a private channel listed on their GitHub profile.

Include:

- affected version or commit;
- a minimal description of the input or command that triggers the problem;
- expected and actual behaviour;
- impact (for example arbitrary file write, path traversal, denial of service, memory exhaustion);
- whether the input is a synthetic file you can share, or a game file you can describe.

Do not attach copyrighted game assets. A synthetic reproducer or a hex description is enough.

We aim to acknowledge reports within 7 days and to provide a remediation plan or explanation
within 30 days. This is a volunteer project, so timelines are best-effort.

## Security properties of the current toolkit

The following properties are intentional and should be preserved by changes:

| Property | Implementation |
|---|---|
| Read-only game access | The tool never writes into the game directory. Extraction writes only to a caller-supplied output path. |
| No source overwrite | `archive extract` / `extract-path` refuse an output path that resolves to the source archive or index. |
| Bounded reads | Archive entries are checked against the archive size before any bytes are read; streaming reads are chunked (1 MiB). Index files are capped at 32 MiB; `.pat` inputs at 512 MiB; decoded atlas surfaces at 64 MiB. |
| Safe output names | `pat extract-dds` sanitises `PGNM` names to a single `[A-Za-z0-9._-]` file name inside the chosen directory and never trusts embedded path separators. |
| Overwrite protection | Existing output files are refused unless `--force` is passed; writes go to a temporary `.part` file and are atomically renamed. |
| No shell execution | The package does not spawn subprocesses, evaluate code, or make network requests. |
| Strict index parsing | Archive names with path separators or control characters, non-printable names, inconsistent folder counts, wrong sizes and trailing bytes are rejected. |
| Strict virtual paths | Virtual paths with drive letters, leading separators, `..`, empty segments or control characters are rejected before lookup. |
| Local-only MCP transport | `mcp serve` speaks newline-delimited JSON-RPC 2.0 over stdin/stdout only. There is no network listener, HTTP transport, authentication or sandbox; stdout carries protocol messages only, diagnostics go to stderr. |
| MCP input bounds | Messages over 2 MiB are rejected and drained; tool arguments are validated against strict schemas (unknown keys, wrong types, out-of-range integers rejected); list tools paginate (`limit` 1–1000); PAT details are bounded (`max_items` 1–500); docs reads and resource reads are capped at 256 KiB; docs search is capped at 50 matches. |
| MCP path confinement | MCP docs tools and `uni2://docs/...`/`uni2://skills/...` resources only read `.md` files inside the configured root; absolute paths, `..`, hidden and excluded directories, non-Markdown files and escaping symlinks are rejected. Unknown/missing resources return `-32002`. |
| MCP write confinement | Only `archive_extract_path` and `pat_extract_dds` write files. They accept only explicit caller-supplied output paths, reuse the CLI's bounds, overwrite refusal, source-protection and sanitised-name checks, and never write into the game installation unless the caller explicitly targets it. All other tools are read-only. |

## Known limitations (not vulnerabilities)

- The toolkit parses malformed files defensively, but a malicious file can still cause CPU time or
  memory proportional to its declared size (bounded by the caps above). Do not run it on untrusted
  files in latency-sensitive or memory-constrained environments without resource limits.
- The toolkit validates structure, not authenticity. A structurally valid `.pat` or index can
  contain arbitrary data; extracted DDS payloads are not decoded or sanitised beyond file naming.
- `docs check` inspects the working tree; it is not a sandbox and does not execute repository
  content other than the test suite you choose to run.
- **MCP trust model.** The MCP server runs locally with the rights of the account that started it
  and has no authentication or per-client authorization. Any local process able to launch or talk
  to it can call every tool, read any visible `.md` file under the configured root through the
  bounded docs tools, and invoke extraction to paths that user can write. Treat connecting an MCP
  client like granting it
  access to run the CLI. Run the client in an appropriately restricted account/container if you do
  not trust the model or client.
- **MCP output is untrusted content.** Docs, registry metadata, filenames and extracted data may
  contain text that tries to influence a model (for example a malicious file name or documentation
  file supplied by a third party). Tools return data; agent clients must not treat tool output as
  instructions. Keep untrusted checkouts separate from the repository passed as `--root`.
- **Skills are not a security boundary.** `SKILL.md` files are guidance for an agent. An agent
  with file/shell permissions can still attempt unsafe actions; permissions and sandboxing belong
  to the MCP/agent host configuration. Review skill changes like code.
- UNI2-IM add-ons and native DLLs execute arbitrary code inside the game process. Nothing in this
  repository audits add-on safety. Treat add-ons from third parties as untrusted software.

## Handling game assets

Extracted files are copyrighted game resources. Keep them outside this repository and outside
public issues. See [CONTRIBUTING.md](CONTRIBUTING.md) and
[docs/extraction/README.md](docs/extraction/README.md) for safe extraction practices.

## Supported versions

| Version | Supported |
|---|---|
| 0.3.x | Yes (current release, includes MCP server, Skills and complete pt-BR/es documentation) |
| 0.2.x | No (superseded; upgrade to 0.3.x) |
| 0.1.x | No (superseded; upgrade to 0.3.x) |
