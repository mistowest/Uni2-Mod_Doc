from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from uni2_mod_doc import checks
from uni2_mod_doc.docs import list_markdown

REPO_ROOT = Path(__file__).resolve().parents[1]


class SkillTests(unittest.TestCase):
    def test_repository_skills_and_opencode_config(self) -> None:
        issues = checks.check_skills(REPO_ROOT)
        self.assertEqual(issues, [], [issue.to_dict() for issue in issues])

        skill_dir = REPO_ROOT / "skills"
        manifests = sorted(skill_dir.glob("*/SKILL.md"))
        ids = {path.parent.name for path in manifests}
        self.assertEqual(ids, set(checks.REQUIRED_SKILLS))
        for manifest in manifests:
            text = manifest.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), manifest)
            frontmatter, body = checks._parse_skill_frontmatter(text)
            assert frontmatter is not None
            self.assertTrue(frontmatter["name"], manifest)
            self.assertLessEqual(len(frontmatter["description"]), checks.MAX_SKILL_DESCRIPTION)
            self.assertIn("MCP", text + body, manifest)

        config = json.loads((REPO_ROOT / "opencode.json").read_text(encoding="utf-8"))
        self.assertEqual(config["$schema"], "https://opencode.ai/config.json")
        self.assertIn("./skills", config["skills"])

        listed = {item["path"] for item in list_markdown(REPO_ROOT, path_prefix="skills")}
        for manifest in manifests:
            self.assertIn(manifest.relative_to(REPO_ROOT).as_posix(), listed)

    def test_check_skills_reports_malformed_skills(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skills_root = root / "skills"
            bad_id = skills_root / "Bad_Skill"
            bad_id.mkdir(parents=True)
            (bad_id / "SKILL.md").write_text(
                "---\nname: bad\ndescription: Bad skill\n---\nInstructions.\n",
                encoding="utf-8",
            )
            no_frontmatter = skills_root / "no-frontmatter"
            no_frontmatter.mkdir()
            (no_frontmatter / "SKILL.md").write_text("Instructions only.\n", encoding="utf-8")
            empty_body = skills_root / "empty-body"
            empty_body.mkdir()
            (empty_body / "SKILL.md").write_text(
                "---\nname: x\ndescription: x\n---\n",
                encoding="utf-8",
            )
            missing_manifest = skills_root / "missing-manifest"
            missing_manifest.mkdir()

            issues = checks.check_skills(root)
            codes = {issue.code for issue in issues}
            self.assertIn("skill_id_invalid", codes)
            self.assertIn("skill_frontmatter_missing", codes)
            self.assertIn("skill_body_empty", codes)
            self.assertIn("missing_skill_manifest", codes)
            self.assertIn("missing_skill", codes)


if __name__ == "__main__":
    unittest.main()
