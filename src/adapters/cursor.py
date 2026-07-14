"""Cursor 适配器."""

from pathlib import Path
from .base import BaseAgentAdapter


class CursorAdapter(BaseAgentAdapter):
    key = "cursor"
    display_name = "Cursor"
    global_skills_dir = ".cursor/skills"
    project_skills_dir = ".cursor/skills"
    detect_dir = ".cursor"

    def is_installed(self) -> bool:
        return self.detect_path.exists()

    def validate_skill(self, skill_dir: Path) -> bool:
        skill_md = skill_dir / "SKILL.md"
        return skill_md.exists()
