from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from uni2_mod_doc import checks

REPO_ROOT = Path(__file__).resolve().parents[1]

TRANSLATED_TEXT = {
    "pt-BR": "# Documento traduzido\n\nConteúdo em português do Brasil.\n",
    "es": "# Documento traducido\n\nContenido en español.\n",
}


def _write(root: Path, relative: str, text: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_translation_fixture(root: Path) -> None:
    for name in checks.REQUIRED_ROOT_DOCUMENTS:
        stem = Path(name).stem
        _write(root, name, f"# {stem}\n\nEnglish text.\n")
        _write(root, stem + ".pt-BR.md", "# Documento\n\nTexto em português.\n")
        _write(root, stem + ".es.md", "# Documento\n\nTexto en español.\n")
    for relative in ("README.md", "nested/guide.md"):
        _write(root, "docs/" + relative, f"# {relative}\n\nEnglish docs page.\n")
        _write(root, "docs/pt-BR/" + relative, f"# {relative}\n\nPágina em português.\n")
        _write(root, "docs/es/" + relative, f"# {relative}\n\nPágina en español.\n")


def _write_skill(root: Path, skill_id: str, body: str = "Instructions.") -> None:
    manifest = (
        "---\n"
        f"name: {skill_id}\n"
        "description: Test skill.\n"
        "---\n\n"
        f"{body}\n"
    )
    _write(root, f"skills/{skill_id}/SKILL.md", manifest)
    _write(root, f"skills/{skill_id}/SKILL.pt-BR.md", f"Instruções em português. {skill_id}\n")
    _write(root, f"skills/{skill_id}/SKILL.es.md", f"Instrucciones en español. {skill_id}\n")


class TranslationTests(unittest.TestCase):
    def test_repository_translations_are_complete(self) -> None:
        issues = checks.check_translations(REPO_ROOT)
        self.assertEqual(issues, [], [issue.to_dict() for issue in issues])

        english_pages = sorted(
            path.relative_to(REPO_ROOT / "docs")
            for path in (REPO_ROOT / "docs").rglob("*.md")
            if path.relative_to(REPO_ROOT / "docs").parts[0] not in ("pt-BR", "es")
        )
        self.assertGreater(len(english_pages), 0)
        for relative in english_pages:
            for locale in ("pt-BR", "es"):
                mirror = REPO_ROOT / "docs" / locale / relative
                self.assertTrue(mirror.is_file(), mirror)
                self.assertTrue(mirror.read_text(encoding="utf-8").strip(), mirror)

    def test_check_translations_reports_missing_and_empty_mirrors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_translation_fixture(root)
            (root / "docs" / "pt-BR" / "nested" / "guide.md").unlink()
            _write(root, "docs/es/README.md", "  \n")

            issues = checks.check_translations(root)
            codes = {issue.code for issue in issues}
            self.assertIn("missing_translation", codes)
            self.assertIn("empty_translation", codes)
            messages = "\n".join(issue.message for issue in issues)
            self.assertIn("docs/pt-BR/nested/guide.md", messages)
            self.assertIn("docs/es/README.md", messages)

    def test_check_translations_reports_untranslated_and_orphans(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_translation_fixture(root)
            source = (root / "docs" / "README.md").read_text(encoding="utf-8")
            _write(root, "docs/pt-BR/README.md", source)
            _write(root, "README.es.md", (root / "README.md").read_text(encoding="utf-8"))
            _write(root, "docs/es/ghost.md", "# Fantasma\n\nSin original.\n")

            issues = checks.check_translations(root)
            codes = {issue.code for issue in issues}
            self.assertIn("untranslated_translation", codes)
            self.assertIn("orphan_translation", codes)
            messages = "\n".join(issue.message for issue in issues)
            self.assertIn("docs/pt-BR/README.md", messages)
            self.assertIn("README.es.md", messages)
            self.assertIn("docs/es/ghost.md", messages)

    def test_check_skills_reports_skill_translation_issues(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for skill_id in checks.REQUIRED_SKILLS:
                _write_skill(root, skill_id)
            self.assertEqual(checks.check_skills(root), [])

            first, second, third, _fourth = checks.REQUIRED_SKILLS
            (root / "skills" / first / "SKILL.es.md").unlink()
            _write(root, f"skills/{second}/SKILL.pt-BR.md", "\n")
            manifest = (root / "skills" / third / "SKILL.md").read_text(encoding="utf-8")
            _write(root, f"skills/{third}/SKILL.es.md", manifest)

            issues = checks.check_skills(root)
            codes = {issue.code for issue in issues}
            self.assertIn("missing_skill_translation", codes)
            self.assertIn("empty_skill_translation", codes)
            self.assertIn("untranslated_skill_translation", codes)


if __name__ == "__main__":
    unittest.main()
