"""数据库连接管理与 Schema 初始化."""

import sqlite3
import os
from pathlib import Path
from dataclasses import dataclass
from typing import Optional


@dataclass
class DatabaseConfig:
    """数据库配置."""

    db_path: Path
    data_dir: Path


def get_default_config() -> DatabaseConfig:
    """获取默认配置 —— 数据存储在 ~/.skill-housekeeper/."""
    home = Path.home()
    data_dir = home / ".skill-housekeeper"
    data_dir.mkdir(parents=True, exist_ok=True)
    return DatabaseConfig(
        db_path=data_dir / "skill-housekeeper.db",
        data_dir=data_dir,
    )


SCHEMA_SQL = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

-- Skill 主表
CREATE TABLE IF NOT EXISTS skills (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    source_type TEXT NOT NULL DEFAULT 'local',
    source_ref TEXT,
    source_branch TEXT DEFAULT 'main',
    source_subpath TEXT,
    content_hash TEXT,
    version TEXT,
    central_path TEXT NOT NULL,
    enabled INTEGER NOT NULL DEFAULT 1,
    created_at INTEGER NOT NULL,
    updated_at INTEGER NOT NULL
);

-- Agent 注册表
CREATE TABLE IF NOT EXISTS agents (
    key TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    global_skills_dir TEXT,
    project_skills_dir TEXT,
    detect_dir TEXT,
    is_detected INTEGER NOT NULL DEFAULT 0,
    enabled INTEGER NOT NULL DEFAULT 1,
    sync_mode TEXT NOT NULL DEFAULT 'symlink'
);

-- Skill-Agent 同步记录
CREATE TABLE IF NOT EXISTS sync_records (
    id TEXT PRIMARY KEY,
    skill_id TEXT NOT NULL,
    agent_key TEXT NOT NULL,
    target_path TEXT NOT NULL,
    source_hash TEXT,
    synced_at INTEGER,
    status TEXT NOT NULL DEFAULT 'pending',
    error_message TEXT,
    FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE,
    FOREIGN KEY (agent_key) REFERENCES agents(key) ON DELETE CASCADE,
    UNIQUE(skill_id, agent_key)
);

-- 标签
CREATE TABLE IF NOT EXISTS tags (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    color TEXT DEFAULT '#6B7280',
    created_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS skill_tags (
    skill_id TEXT NOT NULL,
    tag_id TEXT NOT NULL,
    PRIMARY KEY (skill_id, tag_id),
    FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
);

-- 场景
CREATE TABLE IF NOT EXISTS scenarios (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    icon TEXT DEFAULT '📦',
    sort_order INTEGER NOT NULL DEFAULT 0,
    created_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS scenario_skills (
    scenario_id TEXT NOT NULL,
    skill_id TEXT NOT NULL,
    PRIMARY KEY (scenario_id, skill_id),
    FOREIGN KEY (scenario_id) REFERENCES scenarios(id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skills(id) ON DELETE CASCADE
);

-- 全文搜索索引
CREATE VIRTUAL TABLE IF NOT EXISTS skills_fts USING fts5(
    name,
    description,
    content='skills',
    content_rowid='rowid'
);

-- FTS 触发器（保持索引同步）
CREATE TRIGGER IF NOT EXISTS skills_ai AFTER INSERT ON skills BEGIN
    INSERT INTO skills_fts(rowid, name, description)
    VALUES (new.rowid, new.name, new.description);
END;

CREATE TRIGGER IF NOT EXISTS skills_ad AFTER DELETE ON skills BEGIN
    INSERT INTO skills_fts(skills_fts, rowid, name, description)
    VALUES ('delete', old.rowid, old.name, old.description);
END;

CREATE TRIGGER IF NOT EXISTS skills_au AFTER UPDATE ON skills BEGIN
    INSERT INTO skills_fts(skills_fts, rowid, name, description)
    VALUES ('delete', old.rowid, old.name, old.description);
    INSERT INTO skills_fts(rowid, name, description)
    VALUES (new.rowid, new.name, new.description);
END;
"""


class Database:
    """数据库连接管理单例."""

    _instance: Optional["Database"] = None

    def __init__(self, config: Optional[DatabaseConfig] = None):
        self.config = config or get_default_config()
        self._conn: Optional[sqlite3.Connection] = None

    @classmethod
    def get_instance(cls, config: Optional[DatabaseConfig] = None) -> "Database":
        """获取单例实例."""
        if cls._instance is None:
            cls._instance = cls(config)
        return cls._instance

    @property
    def conn(self) -> sqlite3.Connection:
        """懒加载数据库连接."""
        if self._conn is None:
            self._conn = sqlite3.connect(str(self.config.db_path))
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA busy_timeout = 5000")
            self._conn.execute("PRAGMA journal_mode = WAL")
            self._conn.execute("PRAGMA foreign_keys = ON")
        return self._conn

    def init_schema(self) -> None:
        """初始化数据库表结构."""
        self.conn.executescript(SCHEMA_SQL)
        self.conn.commit()

    def close(self) -> None:
        """关闭数据库连接."""
        if self._conn:
            self._conn.close()
            self._conn = None

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
