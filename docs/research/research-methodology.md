# Research methodology

This page defines how evidence is gathered, labelled and recorded in Uni2-Mod_Doc. The goal is
that any reader can tell *how* a claim is known and *how far* it can be trusted.

## 1. Confidence labels

The five labels are defined in
[`schemas/resource-formats/registry.json`](../../schemas/resource-formats/registry.json) and used
consistently in documentation and metadata.

| Label | Definition | Typical evidence |
|---|---|---|
| **CONFIRMED** | Verified directly against installed game files and/or primary source code, with reproducible evidence recorded in [evidence-log.md](evidence-log.md). | Exact byte layouts checked against real files; source code path + line; counts and hashes reproduced by a tool in this repository. |
| **STRONGLY SUPPORTED** | Supported by multiple independent observations or primary sources, but not exhaustively verified across all variants. | Two real files plus source code, without a full census; or a well-corroborated community observation plus one local check. |
| **EXPERIMENTAL** | Observed in limited cases or inferred from partial evidence; tooling must label results experimental. | One sample; a hypothesis that fits current observations; behaviour that depends on runtime conditions not yet isolated. |
| **UNKNOWN** | Known to exist (for example by file extension) but layout or semantics are not verified by this project. | Inventory shows 143 `.ha6` entries; header/raw-byte observations do not establish a grammar. |
| **UNSUPPORTED** | Claimed elsewhere but not supported by evidence available to this project; not implemented. | A guide or community claim contradicted by source or unverifiable with current evidence. |

Rules:

- A label applies to a **specific claim**, not to a whole format. For example, the PAT structural
  subset read by `PatReader.cpp` is CONFIRMED, while the meaning of sprite flags is UNKNOWN.
- "CONFIRMED" for a format page never implies that all variants or all files have been checked.
  The page must state the sample and the limits.
- Tooling claims follow the same rule: `tooling` in the registry lists only what the code in this
  repository actually implements and tests.

## 2. Source classes

Evidence is always attributed to one of four classes:

1. **Game** — the installed game files (`uni2.exe`, `d/` indexes and archives, loose files) as
   installed by Steam on the research machine. Game evidence is recorded as hashes, sizes, counts
   and command output; the files themselves are never committed.
2. **UNI2-IM** — the source code of `Zanaylo/UNI2-Improvement-Mod` at a pinned commit, plus its
   own documentation (`README.md`, `MODDING_GUIDE.md`, `wiki/`). Source code and documentation
   are kept separate: documentation is a *claim about* the source or the game, and is checked
   against source. Discrepancies go to [doc-source-discrepancies.md](doc-source-discrepancies.md).
3. **Community** — third-party tools, wikis, videos or posts. These are leads, not evidence. We
   may cite that a claim exists, but a community claim is never labelled CONFIRMED without direct
   verification. Community code and assets are not copied.
4. **This project** — experiments run with the toolkit in this repository or ad-hoc read-only
   scripts, recorded in [evidence-log.md](evidence-log.md).

A finding may combine classes (for example, source code plus a real-file check). The evidence log
entry lists each class used.

## 3. Pinning

- **UNI2-IM** is pinned to commit `0fb16f9d8b8fee1d8dddbad1803f4929442a8f1b` (2026-12-27, version
  1.1.4 per `src/Core/info.h:4-8`). Every UNI2-IM citation uses paths and line numbers at that
  commit. If upstream changes, affected pages and the discrepancy list must be re-verified.
- **Game** evidence is tied to the installed build on the research machine: Steam app `2076010`,
  `appmanifest_2076010.acf` buildid `26038165`, and `uni2.exe` SHA-256
  `0c3e86429ff1239f98eed1570fb90139a79bac3484de684e228927b30ce4d2ba`. A game update may change
  counts and contents; the layout is expected to be re-verified against the new build.
- **Toolkit** evidence states the version (0.4.0 at this release) and the command used.

## 4. Evidence protocol

For each experiment:

1. **Work read-only.** Never modify files in the game installation. Extract to a temporary
   directory outside the repository (for example `/tmp/opencode/verify`).
2. **Record the inputs.** File names, byte sizes and SHA-256 hashes. For archive entries, record
   the index file, archive name, folder, entry name, offset and size.
3. **Record the procedure.** The exact command or a minimal description of the script, and the
   toolkit version.
4. **Record the result.** Counts, structural fields, decoded sizes, hashes of extracted outputs,
   validation issues.
5. **State what was not checked.** Sample size, other files not examined, fields not interpreted.
6. **Never commit extracted content.** Only the metadata and hashes go into the evidence log.

Cross-checking rule: when source code and real files disagree, or when a stricter reader rejects
something UNI2-IM accepts, record both behaviours. Do not silently adjust one to match the other.
The toolkit's intentional differences from `PatReader.cpp` and `GameArchive.cpp` are listed in the
format pages and in [project-architecture.md](../introduction/project-architecture.md).

## 5. Evidence vs. interpretation

Some fields are visible in files but not understood. Example: every entry record in the installed
game's indexes has a first 32-bit field that is zero and a second field that often matches a DDS
surface size. We record these as **observations** and explicitly do not assign meaning to them.
Likewise, the header's third dword and the folder records' two unknown dwords are recorded but not
interpreted.

When a field's meaning is inferred from source code alone (for example, sprite fields read by
`PatReader.cpp`), the field's *existence and position* can be CONFIRMED while its *runtime effect*
remains UNKNOWN or STRONGLY SUPPORTED.

## 6. Documentation vs. source

UNI2-IM's `MODDING_GUIDE.md` and `wiki/` are useful but lag behind the code. Our rule:

- Verify every actionable statement (API version, manifest keys, Lua functions, module list,
  asset loading, update flow) against source.
- When they differ, document the source behaviour as CONFIRMED (source) and log the discrepancy
  with both line ranges.
- Do not edit or "fix" UNI2-IM's docs in this repository; report discrepancies upstream where
  appropriate.

## 7. Security and licensing discipline

- No GPL code is copied from UNI2-IM. Behaviour is described and independently implemented.
- No game assets are committed. Tests use synthetic fixtures; `docs check` rejects files with
  asset or binary extensions.
- Community tools are not executed or vendored. A lead is only a pointer for future verification.
- Extraction features validate bounds, sanitise names, refuse overwrites without an explicit flag
  and write only to caller-chosen locations. See [SECURITY.md](../../SECURITY.md).
- The MCP server is a local stdio process with no network listener or authentication; its tools
  and resources reuse the same checks and stay read-only except for explicit extraction outputs.
  Skills are instructions, not evidence or permissions; claims still need cited sources.
- **Localized documentation.** Every English page under `docs/` is mirrored in Brazilian
  Portuguese (`docs/pt-BR/`) and Spanish (`docs/es/`), with localized root policy documents and
  skill reference copies. `docs check` enforces completeness and link validity, but the English
  page remains authoritative if a translation lags or conflicts.

## 8. Limitations of this methodology

- **Sample bias.** The installed `d/` index set and the 0.4.0 surveys cover one build on one
  machine; the 29 stage directories, 591 `.pat` entries, 2,809 loose `.dds`, 143 `.ha6`, 114
  `.pal`, 112 `.cg`, 84 `.img` and 11,907 `.wav` entries were scanned read-only in aggregate.
  Counts and header relations are build-specific; other platforms, languages or game versions may
  use variants not seen here. The full `.pat` census is structural (0 parse issues); field
  semantics and runtime behaviour remain UNKNOWN.
- **Source ≠ runtime.** Reading UNI2-IM source confirms what the code intends and implements in
  C++; it does not prove how the game behaves at runtime on Windows, or that a particular mod
  works. Runtime behaviour that was not executed is labelled as source-confirmed or UNKNOWN
  accordingly. Binary string-token scans of `uni2.exe` (E-020) establish only that the bytes occur
  in the file, not that the engine uses them; absence in an ASCII scan is not proof of absence
  from the binary.
- **External survey scripts.** The 0.4.0 full-entry surveys were run with read-only scripts kept
  outside this repository (aggregate JSON results on the research machine). Their counts are
  recorded in [evidence-log.md](evidence-log.md), but the scripts are not part of the CLI,
  tests or registry. No registry tooling flag is set for surveyed-only formats.
- **Unknown tags and semantics.** `.pat`, `.ha6`, `.pal`, `fbxex`, `.cg`, `.img`, `.lst` and other
  surveyed structures still contain uninterpreted fields. A successful parse or a header match is
  not a complete grammar, and no writer/reconstructor is implied.
- **PII and asset handling.** Replay and save-adjacent files may contain player identifiers; only
  aggregate counts are recorded. Survey paths and hashes may be logged, never game payloads, text
  contents or player names.
- **Platform.** The toolkit is tested on Linux (0.4.0 additions on Linux only) and the 0.3.0
  suite with Windows Python 3.13.5 under Wine 10 (E-008, E-009), reading the Linux Steam
  installation of the Windows game. Native Windows, macOS, in-game UNI2-IM runtime and add-on
  execution were not tested. Path handling in UNI2-IM is Windows-specific; our tool's path rules
  are documented separately and are not claimed to match Windows semantics exactly.
- **Convenience configuration.** `.env.example` documents the optional `UNI2_GAME_DIR` variable;
  copying it to `.env` is a local convenience only. The repository never loads `.env`
  automatically and `.env` is ignored by git; shell commands must source it explicitly.

## 9. Reproducing a verification

```bash
# 0. Optional: avoid repeating the game path by configuring UNI2_GAME_DIR
#    cp .env.example .env && edit it, then: set -a; . ./.env; set +a

# 1. Scan the installation (read-only; d_dir defaults to UNI2_GAME_DIR)
PYTHONPATH=src python3 -m uni2_mod_doc archive scan "/path/to/game/d"

# 2. Extract one PAT file to a temporary directory
PYTHONPATH=src python3 -m uni2_mod_doc archive extract-path \
  "/path/to/game/d" "grpdat/System/sys_combo00.pat" /tmp/uni2/sys_combo00.pat

# 3. Validate and inspect it
PYTHONPATH=src python3 -m uni2_mod_doc pat validate /tmp/uni2/sys_combo00.pat
PYTHONPATH=src python3 -m uni2_mod_doc pat inspect /tmp/uni2/sys_combo00.pat --json

# 4. Extract DDS payloads (game assets: keep outside the repository)
PYTHONPATH=src python3 -m uni2_mod_doc pat extract-dds /tmp/uni2/sys_combo00.pat /tmp/uni2/dds
```

Expected results for the research build are in [evidence-log.md](evidence-log.md).
