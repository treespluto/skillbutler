"""Windsurf 适配器."""

from pathlib import Path
from .base import BaseAgentAdapter


class WindsurfAdapter(BaseAgentAdapter):
    key = "windsurf"
    display_name = "Windsurf"
    global_skills_dir = ".codeium/windsurf/skills"
    project_skills_dir = ".windsurf/rules"
    detect_dir = ".codeium/windsurf"

    def is_installed(self) -> bool:
        return self.detect_path.exists()

    def validate_skill(self, skill_dir: Path) -> bool:
        skill_md = skill_dir / "SKILL.md"
        return skill_md.exists()
