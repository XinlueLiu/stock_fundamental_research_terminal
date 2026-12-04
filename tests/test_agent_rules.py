from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_agent_instruction_files_match():
    # Different tools read different files (OpenCode and most agents: AGENTS.md; Claude
    # Code: CLAUDE.md). Every model must get the same rules, including the code guidelines.
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    claude = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    assert agents == claude
    assert "docs/project/07-code-guidelines.md" in agents
    assert (ROOT / "docs" / "project" / "07-code-guidelines.md").exists()
