"""Agent 适配器基类."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional


class BaseAgentAdapter(ABC):
    """Agent 适配器抽象基类.

    每个支持的 agent 实现此基类，处理：
    - 检测 agent 是否已安装
    - skill 格式验证
    - 同步前后的钩子函数
    """

    key: str
    display_name: str
    global_skills_dir: str   # 相对于 HOME
    project_skills_dir: str  # 相对于项目根目录
    detect_dir: str          # 检测路径（相对于 HOME）

    @property
    def global_path(self) -> Path:
        return Path.home() / self.global_skills_dir

    @property
    def detect_path(self) -> Path:
        return Path.home() / self.detect_dir

    @abstractmethod
    def is_installed(self) -> bool:
        """检测 agent 是否已安装."""
        ...

    @abstractmethod
    def validate_skill(self, skill_dir: Path) -> bool:
        """验证 skill 目录对此 agent 是否有效."""
        ...

    def pre_sync_hook(self, skill_dir: Path, target: Path) -> None:
        """同步前钩子 —— 子类可按需覆写."""
        pass

    def post_sync_hook(self, skill_dir: Path, target: Path) -> None:
        """同步后钩子 —— 子类可按需覆写."""
        pass

    def adapt_skill(self, skill_dir: Path) -> Optional[Path]:
        """格式转换（如有需要）—— 返回转换后的目录路径.

        大多数 agent 直接使用 SKILL.md，无需转换。
        如需转换（如 Cursor rules .mdc），子类覆写此方法。
        """
        return skill_dir
