"""Claude Code 适配器."""

from pathlib import Path
from .base import BaseAgentAdapter


class ClaudeCodeAdapter(BaseAgentAdapter):
    key = "claude_code"
    display_name = "Claude Code"
    global_skills_dir = ".claude/skills"
    project_skills_dir = ".claude/skills"
    detect_dir = ".claude"

    def is_installed(self) -> bool:
        return self.detect_path.exists()

    def validate_skill(self, skill_dir: Path) -> bool:
        skill_md = skill_dir / "SKILL.md"
        return skill_md.exists()
