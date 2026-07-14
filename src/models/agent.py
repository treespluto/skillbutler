"""Agent 数据模型与自动检测."""

from pathlib import Path
from typing import Optional, List
from dataclasses import dataclass

from .database import Database


# ── 内置 Agent 适配器定义 ──
# 结构与 skills-manager 的 ToolAdapter 一致

BUILTIN_AGENTS = [
    {
        "key": "codex",
        "display_name": "Codex",
        "global_skills_dir": ".codex/skills",
        "project_skills_dir": ".codex/skills",
        "detect_dir": ".codex",
    },
    {
        "key": "claude_code",
        "display_name": "Claude Code",
        "global_skills_dir": ".claude/skills",
        "project_skills_dir": ".claude/skills",
        "detect_dir": ".claude",
    },
    {
        "key": "cursor",
        "display_name": "Cursor",
        "global_skills_dir": ".cursor/skills",
        "project_skills_dir": ".cursor/skills",
        "detect_dir": ".cursor",
    },
    {
        "key": "copilot",
        "display_name": "GitHub Copilot",
        "global_skills_dir": ".copilot/skills",
        "project_skills_dir": ".github/copilot-instructions.md",
        "detect_dir": ".copilot",
    },
    {
        "key": "windsurf",
        "display_name": "Windsurf",
        "global_skills_dir": ".codeium/windsurf/skills",
        "project_skills_dir": ".windsurf/rules",
        "detect_dir": ".codeium/windsurf",
    },
    {
        "key": "gemini_cli",
        "display_name": "Gemini CLI",
        "global_skills_dir": ".gemini/skills",
        "project_skills_dir": ".gemini/skills",
        "detect_dir": ".gemini",
    },
    {
        "key": "codebuddy",
        "display_name": "CodeBuddy",
        "global_skills_dir": ".codebuddy/skills",
        "project_skills_dir": ".codebuddy/skills",
        "detect_dir": ".codebuddy",
    },
    {
        "key": "opencode",
        "display_name": "OpenCode",
        "global_skills_dir": ".config/opencode/skills",
        "project_skills_dir": ".opencode/skills",
        "detect_dir": ".config/opencode",
    },
    {
        "key": "roo_code",
        "display_name": "Roo Code",
        "global_skills_dir": ".roo/skills",
        "project_skills_dir": ".roo/skills",
        "detect_dir": ".roo",
    },
    {
        "key": "cline",
        "display_name": "Cline",
        "global_skills_dir": ".agents/skills",
        "project_skills_dir": ".agents/skills",
        "detect_dir": ".cline",
    },
]


@dataclass
class Agent:
    """Agent 数据对象."""

    key: str
    display_name: str
    global_skills_dir: str
    project_skills_dir: str
    detect_dir: str
    is_detected: bool = False
    enabled: bool = True
    sync_mode: str = "symlink"

    @staticmethod
    def from_row(row: dict) -> "Agent":
        return Agent(
            key=row["key"],
            display_name=row["display_name"],
            global_skills_dir=row["global_skills_dir"],
            project_skills_dir=row["project_skills_dir"],
            detect_dir=row["detect_dir"],
            is_detected=bool(row["is_detected"]),
            enabled=bool(row["enabled"]),
            sync_mode=row.get("sync_mode", "symlink"),
        )

    def global_path(self) -> Path:
        """全局 skills 目录的绝对路径."""
        return Path.home() / self.global_skills_dir

    def detect_path(self) -> Path:
        """检测目录的绝对路径."""
        return Path.home() / self.detect_dir


class AgentManager:
    """Agent 管理与自动检测."""

    def __init__(self, db: Optional[Database] = None):
        self.db = db or Database.get_instance()

    def seed_builtin_agents(self) -> None:
        """首次运行时，将内置 agent 写入数据库."""
        existing = {r["key"] for r in self.db.conn.execute("SELECT key FROM agents").fetchall()}
        for agent_def in BUILTIN_AGENTS:
            if agent_def["key"] not in existing:
                self.db.conn.execute(
                    """
                    INSERT INTO agents (key, display_name, global_skills_dir,
                        project_skills_dir, detect_dir)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        agent_def["key"],
                        agent_def["display_name"],
                        agent_def["global_skills_dir"],
                        agent_def["project_skills_dir"],
                        agent_def["detect_dir"],
                    ),
                )
        self.db.conn.commit()

    def scan_all(self) -> List[Agent]:
        """扫描所有内置 agent 是否已安装，更新 is_detected 状态."""
        self.seed_builtin_agents()
        agents = self.get_all()
        for agent in agents:
            is_installed = agent.detect_path().exists()
            self.db.conn.execute(
                "UPDATE agents SET is_detected = ? WHERE key = ?",
                (1 if is_installed else 0, agent.key),
            )
        self.db.conn.commit()
        return self.get_all()

    def get_all(self) -> List[Agent]:
        """获取所有 agent."""
        rows = self.db.conn.execute("SELECT * FROM agents ORDER BY display_name").fetchall()
        return [Agent.from_row(dict(r)) for r in rows]

    def get_detected(self) -> List[Agent]:
        """获取已检测到的 agent."""
        rows = self.db.conn.execute(
            "SELECT * FROM agents WHERE is_detected = 1 AND enabled = 1 ORDER BY display_name"
        ).fetchall()
        return [Agent.from_row(dict(r)) for r in rows]

    def get_by_key(self, key: str) -> Optional[Agent]:
        """按 key 查找，若不存在则尝试 seed 内置 agent 后重试."""
        row = self.db.conn.execute(
            "SELECT * FROM agents WHERE key = ?", (key,)
        ).fetchone()
        if not row:
            self.seed_builtin_agents()
            row = self.db.conn.execute(
                "SELECT * FROM agents WHERE key = ?", (key,)
            ).fetchone()
        return Agent.from_row(dict(row)) if row else None

    def enable(self, key: str) -> None:
        """启用 agent."""
        self.db.conn.execute("UPDATE agents SET enabled = 1 WHERE key = ?", (key,))
        self.db.conn.commit()

    def disable(self, key: str) -> None:
        """禁用 agent."""
        self.db.conn.execute("UPDATE agents SET enabled = 0 WHERE key = ?", (key,))
        self.db.conn.commit()

    def set_sync_mode(self, key: str, mode: str) -> None:
        """设置同步模式."""
        if mode not in ("symlink", "copy"):
            raise ValueError(f"无效的同步模式: {mode}")
        self.db.conn.execute(
            "UPDATE agents SET sync_mode = ? WHERE key = ?", (mode, key)
        )
        self.db.conn.commit()
