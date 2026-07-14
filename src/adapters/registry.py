"""适配器注册表 —— 自动检测 + 管理所有 agent 适配器."""

from pathlib import Path
from typing import List, Dict, Type, Optional

from .base import BaseAgentAdapter
from .codex import CodexAdapter
from .claude_code import ClaudeCodeAdapter
from .cursor import CursorAdapter
from .copilot import CopilotAdapter
from .windsurf import WindsurfAdapter


# 适配器注册表
_ADAPTER_REGISTRY: Dict[str, Type[BaseAgentAdapter]] = {
    "codex": CodexAdapter,
    "claude_code": ClaudeCodeAdapter,
    "cursor": CursorAdapter,
    "copilot": CopilotAdapter,
    "windsurf": WindsurfAdapter,
}


def get_adapter(key: str) -> Optional[BaseAgentAdapter]:
    """获取指定 agent 的适配器实例."""
    adapter_cls = _ADAPTER_REGISTRY.get(key)
    if adapter_cls:
        return adapter_cls()
    return None


def detect_all_agents() -> List[BaseAgentAdapter]:
    """检测所有 agent 并返回已安装的适配器列表."""
    installed = []
    for key, adapter_cls in _ADAPTER_REGISTRY.items():
        adapter = adapter_cls()
        if adapter.is_installed():
            installed.append(adapter)
    return installed


def list_all_agents() -> List[BaseAgentAdapter]:
    """列出所有支持的 agent（包括未安装的）."""
    return [cls() for cls in _ADAPTER_REGISTRY.values()]
