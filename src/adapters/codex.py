"""Codex 适配器."""

from pathlib import Path
from .base import BaseAgentAdapter


class CodexAdapter(BaseAgentAdapter):
    key = "codex"
    display_name = "Codex"
    global_skills_dir = ".codex/skills"
    project_skills_dir = ".codex/skills"
    detect_dir = ".codex"

    def is_installed(self) -> bool:
        return self.detect_path.exists()

    def validate_skill(self, skill_dir: Path) -> bool:
        skill_md = skill_dir / "SKILL.md"
        return skill_md.exists()
