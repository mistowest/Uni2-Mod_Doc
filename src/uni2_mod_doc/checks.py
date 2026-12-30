"""Repository documentation and hygiene checks."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable
from urllib.parse import unquote

from .issues import Issue
from .registry import validate_registry

REQUIRED_FILES = (
    "README.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "ROADMAP.md",
    "CHANGELOG.md",
    "LICENSE",
    "pyproject.toml",
    "schemas/resource-formats/registry.json",
    "opencode.json",
    "docs/README.md",
    "docs/introduction/project-vision.md",
    "docs/introduction/project-architecture.md",
    "docs/research/research-methodology.md",
    "docs/research/research-status.md",
    "docs/improvement-mod/overview.md",
    "docs/mcp/README.md",
    "docs/skills/README.md",
)

REQUIRED_DOC_SECTIONS = (
    "docs/formats",
    "docs/improvement-mod",
    "docs/research",
    "docs/game-structure",
    "docs/extraction",
    "docs/sprites",
    "docs/palettes",
    "docs/animation",
    "docs/audio",
    "docs/characters",
    "docs/stages",
    "docs/reconstruction",
    "docs/addon-development",
    "docs/troubleshooting",
    "docs/glossary",
    "docs/mcp",
    "docs/skills",
)

REQUIRED_SKILLS = (
    "uni2-archive-research",
    "uni2-pat-inspection",
    "uni2-improvement-mod-addons",
    "uni2-mod-doc-contributor",
)
TRANSLATION_LOCALES = (
    ("pt-BR", "Brazilian Portuguese", ".pt-BR.md"),
    ("es", "Spanish", ".es.md"),
)
REQUIRED_ROOT_DOCUMENTS = (
    "README.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "ROADMAP.md",
    "CHANGELOG.md",
)
SKILL_ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_SKILL_DESCRIPTION = 1024

# Extensions that would indicate copyrighted game assets or build artefacts
# committed to the knowledge base by mistake.
FORBIDDEN_EXTENSIONS = {
    ".pat",
    ".dds",
    ".wav",
    ".ogg",
    ".mp3",
    ".ha6",
    ".pal",
    ".fbx",
    ".exe",
    ".dll",
    ".zip",
    ".d",
    ".dat",
    ".cg",
    ".bmp",
    ".png",
    ".jpg",
    ".jpeg",
}

_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
_INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def _relative_posix(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def _strip_code(text: str) -> str:
    text = _FENCE_RE.sub("", text)
    return _INLINE_CODE_RE.sub("", text)


def _markdown_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(root.rglob("*.md")):
        relative_parts = path.relative_to(root).parts
        if any(part.startswith(".") for part in relative_parts):
            continue
        if relative_parts[0] in ("out", "extracted", "build", "dist"):
            continue
        files.append(path)
    return files


def _iter_links(markdown: str) -> Iterable[str]:
    cleaned = _strip_code(markdown)
    for match in _LINK_RE.finditer(cleaned):
        target = match.group(1).strip()
        if target.startswith("<") and ">" in target:
            target = target[1 : target.index(">")]
        else:
            # Drop an optional markdown title: [text](path "title")
            target = target.split()[0] if target.split() else ""
        yield target


def check_links(root: Path) -> list[Issue]:
    issues: list[Issue] = []
    for md_file in _markdown_files(root):
        try:
            text = md_file.read_text(encoding="utf-8")
        except OSError as exc:
            issues.append(
                Issue("error", "markdown_unreadable", f"{_relative_posix(md_file, root)}: {exc}")
            )
            continue
        for target in _iter_links(text):
            if not target or target.startswith("#"):
                continue
            lowered = target.lower()
            if lowered.startswith(("http://", "https://", "mailto:", "ftp://")):
                continue
            path_part = unquote(target.split("#", 1)[0])
            if not path_part:
                continue
            if path_part.startswith("/"):
                candidate = root / path_part.lstrip("/")
            else:
                candidate = md_file.parent / path_part
            if not candidate.exists():
                issues.append(
                    Issue(
                        "error",
                        "broken_link",
                        f"{_relative_posix(md_file, root)} links to missing path {target!r}",
                    )
                )
    return issues


def _parse_skill_frontmatter(text: str) -> tuple[dict[str, str] | None, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    closing = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            closing = index
            break
    if closing is None:
        return None, text
    data: dict[str, str] = {}
    for line in lines[1:closing]:
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
            value = value[1:-1]
        if key:
            data[key] = value
    body = "\n".join(lines[closing + 1 :]).strip()
    return data, body


def check_skills(root: Path) -> list[Issue]:
    """Validate skill directories, frontmatter and required skill IDs."""

    issues: list[Issue] = []
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        return [Issue("error", "missing_skills_dir", "required directory is missing: skills/")]

    for required in REQUIRED_SKILLS:
        manifest = skills_dir / required / "SKILL.md"
        if not manifest.is_file():
            issues.append(
                Issue(
                    "error",
                    "missing_skill",
                    f"required skill is missing: skills/{required}/SKILL.md",
                )
            )

    skill_dirs = sorted(
        path for path in skills_dir.iterdir() if path.is_dir() and not path.name.startswith(".")
    )
    for directory in skill_dirs:
        manifest = directory / "SKILL.md"
        if not manifest.is_file():
            issues.append(
                Issue(
                    "error",
                    "missing_skill_manifest",
                    f"skill directory has no SKILL.md: {_relative_posix(directory, root)}",
                )
            )

    manifests = sorted(skills_dir.glob("*/SKILL.md"))
    if not manifests:
        issues.append(Issue("error", "no_skills", "skills/ contains no */SKILL.md files"))
    for manifest in manifests:
        relative = _relative_posix(manifest, root)
        skill_id = manifest.parent.name
        if len(skill_id) > 64 or not SKILL_ID_RE.match(skill_id):
            issues.append(
                Issue(
                    "error",
                    "skill_id_invalid",
                    f"{relative} directory id must be lowercase kebab-case (1-64 chars)",
                )
            )
        try:
            text = manifest.read_text(encoding="utf-8")
        except OSError as exc:
            issues.append(Issue("error", "skill_unreadable", f"{relative}: {exc}"))
            continue
        if not text.strip():
            issues.append(Issue("error", "skill_empty", f"{relative} is empty"))
            continue
        frontmatter, body = _parse_skill_frontmatter(text)
        if frontmatter is None:
            issues.append(
                Issue(
                    "error",
                    "skill_frontmatter_missing",
                    f"{relative} must start with YAML frontmatter delimited by ---",
                )
            )
            continue
        if not frontmatter.get("name"):
            issues.append(
                Issue("error", "skill_name_missing", f"{relative} frontmatter needs name")
            )
        description = frontmatter.get("description", "")
        if not description:
            issues.append(
                Issue(
                    "error",
                    "skill_description_missing",
                    f"{relative} frontmatter needs description",
                )
            )
        elif len(description) > MAX_SKILL_DESCRIPTION:
            issues.append(
                Issue(
                    "error",
                    "skill_description_too_long",
                    f"{relative} description exceeds {MAX_SKILL_DESCRIPTION} characters",
                )
            )
        if not body:
            issues.append(
                Issue("error", "skill_body_empty", f"{relative} has no instructions after frontmatter")
            )
        for _locale, label, suffix in TRANSLATION_LOCALES:
            translated = manifest.with_name("SKILL" + suffix)
            translated_relative = _relative_posix(translated, root)
            if not translated.is_file():
                issues.append(
                    Issue(
                        "error",
                        "missing_skill_translation",
                        f"{relative} is missing {label} reference copy {translated_relative}",
                    )
                )
                continue
            try:
                translated_text = translated.read_text(encoding="utf-8")
            except OSError as exc:
                issues.append(
                    Issue(
                        "error",
                        "skill_translation_unreadable",
                        f"{translated_relative}: {exc}",
                    )
                )
                continue
            if not translated_text.strip():
                issues.append(
                    Issue(
                        "error",
                        "empty_skill_translation",
                        f"{translated_relative} is empty",
                    )
                )
            elif _translation_text(translated_text) == _translation_text(text):
                issues.append(
                    Issue(
                        "error",
                        "untranslated_skill_translation",
                        f"{translated_relative} is identical to {relative}",
                    )
                )
    return issues


def _translation_text(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n").strip()


def _check_translation_file(
    source: Path,
    translated: Path,
    label: str,
    root: Path,
    issues: list[Issue],
) -> None:
    relative = _relative_posix(translated, root)
    if not translated.is_file():
        issues.append(
            Issue(
                "error",
                "missing_translation",
                f"missing {label} translation {relative} for {_relative_posix(source, root)}",
            )
        )
        return
    try:
        translated_text = translated.read_text(encoding="utf-8")
    except OSError as exc:
        issues.append(
            Issue("error", "translation_unreadable", f"{relative}: {exc}")
        )
        return
    if not translated_text.strip():
        issues.append(
            Issue("error", "empty_translation", f"{relative} is empty")
        )
        return
    if source.is_file():
        try:
            source_text = source.read_text(encoding="utf-8")
        except OSError:
            return
        if _translation_text(source_text) == _translation_text(translated_text):
            issues.append(
                Issue(
                    "error",
                    "untranslated_translation",
                    f"{relative} is identical to {_relative_posix(source, root)}",
                )
            )


def check_translations(root: Path) -> list[Issue]:
    """Check localized root documents and complete docs/pt-BR and docs/es mirrors."""

    issues: list[Issue] = []
    for document in REQUIRED_ROOT_DOCUMENTS:
        source = root / document
        stem = Path(document).stem
        for _locale, label, suffix in TRANSLATION_LOCALES:
            localized_name = stem + suffix
            _check_translation_file(
                source, root / localized_name, label, root, issues
            )

    docs_root = root / "docs"
    locale_parts = {locale for locale, _label, _suffix in TRANSLATION_LOCALES}
    if docs_root.is_dir():
        english_pages = sorted(
            path
            for path in docs_root.rglob("*.md")
            if path.relative_to(docs_root).parts[0] not in locale_parts
        )
        for page in english_pages:
            relative = page.relative_to(docs_root)
            for locale, label, _suffix in TRANSLATION_LOCALES:
                translated = docs_root / locale / relative
                _check_translation_file(page, translated, label, root, issues)
        for locale, label, _suffix in TRANSLATION_LOCALES:
            locale_root = docs_root / locale
            if not locale_root.is_dir():
                continue
            for translated in sorted(locale_root.rglob("*.md")):
                relative = translated.relative_to(locale_root)
                source = docs_root / relative
                if not source.is_file():
                    issues.append(
                        Issue(
                            "error",
                            "orphan_translation",
                            f"{_relative_posix(translated, root)} has no {label} source page "
                            f"{_relative_posix(source, root)}",
                        )
                    )
    return issues


def check_forbidden_assets(root: Path) -> list[Issue]:
    issues: list[Issue] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative_parts = path.relative_to(root).parts
        if any(part in (".git", ".venv", "__pycache__", "out", "extracted", "build", "dist") for part in relative_parts):
            continue
        if path.suffix.lower() in FORBIDDEN_EXTENSIONS:
            issues.append(
                Issue(
                    "error",
                    "forbidden_asset_extension",
                    f"{_relative_posix(path, root)} has a game-asset or binary extension "
                    f"({path.suffix}); do not commit game resources",
                )
            )
    return issues


def check_repository(root: str | Path) -> list[Issue]:
    root_path = Path(root).resolve()
    issues: list[Issue] = []

    for relative in REQUIRED_FILES:
        path = root_path / relative
        if not path.is_file():
            issues.append(Issue("error", "missing_file", f"required file is missing: {relative}"))
        elif path.stat().st_size == 0:
            issues.append(Issue("error", "empty_file", f"required file is empty: {relative}"))

    for section in REQUIRED_DOC_SECTIONS:
        directory = root_path / section
        if not directory.is_dir():
            issues.append(
                Issue("error", "missing_doc_section", f"required docs section is missing: {section}/")
            )
            continue
        if not any(directory.glob("*.md")):
            issues.append(
                Issue("error", "empty_doc_section", f"docs section has no markdown files: {section}/")
            )

    issues.extend(validate_registry(root_path))
    issues.extend(check_skills(root_path))
    issues.extend(check_translations(root_path))
    issues.extend(check_links(root_path))
    issues.extend(check_forbidden_assets(root_path))
    return issues
