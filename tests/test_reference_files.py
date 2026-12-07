"""Reference data the scripts and the skill rely on."""
from conftest import SKILL, load


def test_reason_codes_are_consistent():
    codes = load(SKILL / "references" / "reason-codes.json")
    assert isinstance(codes["max_attempts"], int) and codes["max_attempts"] > 0
    assert codes.get("version")
    for code, spec in codes["eligible"].items():
        assert spec["checks"] and spec["request"], code
        assert code not in codes["restricted"], code


def test_skill_frontmatter():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert text.startswith("---\nname: kyc-kyb-program-design\n")
    desc = text.split("description: ", 1)[1].split("\n", 1)[0]
    assert len(desc) <= 1024 and "<" not in desc and ">" not in desc


def test_every_referenced_file_exists():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    import re
    for path in set(re.findall(r"`((?:references|scripts|assets)/[^`\s]+)`", text)):
        assert (SKILL / path).exists(), path


def test_governance_covers_oversight_expectations():
    text = (SKILL / "references" / "ai-governance.md").read_text(encoding="utf-8")
    for heading in ("## Change control", "## Efficiency is not effectiveness", "## Reconstruction",
                    "## Human oversight that works", "## AI provided by vendors", "## Reporting to leadership"):
        assert heading in text, heading
    assert "Autonomy level" in text


def test_us_notes_and_tool_rules_present():
    notes = (SKILL / "references" / "country-notes.md").read_text(encoding="utf-8")
    for entry in ("US-1", "US-2", "US-4", "US-5", "US-6", "US-7", "US-8", "US-9", "US-10"):
        assert f"**{entry} " in notes, entry
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert "Use tools lightly" in skill and "When research fails" in skill
