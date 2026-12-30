# Security Policy

## Scope

Uni2-Mod_Doc is a documentation repository and a read-only command-line toolkit that parses
untrusted binary files (game archive indexes, referenced archives and `PAniDataFile` `.pat`
files). This policy covers:

- the Python package in `src/uni2_mod_doc/` and its CLI;
- repository checks that may run in CI;
- documentation that could lead users to unsafe practices.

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

## Known limitations (not vulnerabilities)

- The toolkit parses malformed files defensively, but a malicious file can still cause CPU time or
  memory proportional to its declared size (bounded by the caps above). Do not run it on untrusted
  files in latency-sensitive or memory-constrained environments without resource limits.
- The toolkit validates structure, not authenticity. A structurally valid `.pat` or index can
  contain arbitrary data; extracted DDS payloads are not decoded or sanitised beyond file naming.
- `docs check` inspects the working tree; it is not a sandbox and does not execute repository
  content other than the test suite you choose to run.
- UNI2-IM add-ons and native DLLs execute arbitrary code inside the game process. Nothing in this
  repository audits add-on safety. Treat add-ons from third parties as untrusted software.

## Handling game assets

Extracted files are copyrighted game resources. Keep them outside this repository and outside
public issues. See [CONTRIBUTING.md](CONTRIBUTING.md) and
[docs/extraction/README.md](docs/extraction/README.md) for safe extraction practices.

## Supported versions

| Version | Supported |
|---|---|
| 0.1.x | Yes (foundation release) |
