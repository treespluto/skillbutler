"""GitHub Copilot 适配器."""

from pathlib import Path
from .base import BaseAgentAdapter


class CopilotAdapter(BaseAgentAdapter):
    key = "copilot"
    display_name = "GitHub Copilot"
    global_skills_dir = ".copilot/skills"
    project_skills_dir = ".github/copilot-instructions.md"
    detect_dir = ".copilot"

    def is_installed(self) -> bool:
        # Copilot 通常通过 VSCode 扩展安装，检测 .copilot 目录
        return self.detect_path.exists()

    def validate_skill(self, skill_dir: Path) -> bool:
        skill_md = skill_dir / "SKILL.md"
        return skill_md.exists()
