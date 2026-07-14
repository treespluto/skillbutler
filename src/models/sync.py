"""Skill-Agent 同步记录模型与同步操作."""

import uuid
import time
import shutil
from pathlib import Path
from typing import Optional, List
from dataclasses import dataclass

from .database import Database


@dataclass
class SyncRecord:
    """同步记录."""

    id: str
    skill_id: str
    agent_key: str
    target_path: str
    source_hash: Optional[str] = None
    synced_at: Optional[int] = None
    status: str = "pending"
    error_message: Optional[str] = None

    @staticmethod
    def from_row(row: dict) -> "SyncRecord":
        return SyncRecord(
            id=row["id"],
            skill_id=row["skill_id"],
            agent_key=row["agent_key"],
            target_path=row["target_path"],
            source_hash=row.get("source_hash"),
            synced_at=row.get("synced_at"),
            status=row["status"],
            error_message=row.get("error_message"),
        )


class SyncManager:
    """同步管理."""

    def __init__(self, db: Optional[Database] = None):
        self.db = db or Database.get_instance()

    def get_records_for_skill(self, skill_id: str) -> List[SyncRecord]:
        """获取某 skill 的所有同步记录."""
        rows = self.db.conn.execute(
            "SELECT * FROM sync_records WHERE skill_id = ?", (skill_id,)
        ).fetchall()
        return [SyncRecord.from_row(dict(r)) for r in rows]

    def sync_skill_to_agent(
        self, skill_id: str, agent_key: str, mode: str = "symlink"
    ) -> SyncRecord:
        """将 skill 同步到指定 agent."""
        from .skill import SkillManager
        from .agent import AgentManager

        skill = SkillManager(self.db).get_by_id(skill_id)
        if not skill:
            raise ValueError(f"Skill 不存在: {skill_id}")

        agent = AgentManager(self.db).get_by_key(agent_key)
        if not agent:
            raise ValueError(f"Agent 不存在: {agent_key}")

        if not agent.enabled:
            raise ValueError(f"Agent 已禁用: {agent_key}")

        source_dir = Path(skill.central_path)
        target_dir = agent.global_path() / skill.name

        # 检查是否已有记录
        existing = self.db.conn.execute(
            "SELECT * FROM sync_records WHERE skill_id = ? AND agent_key = ?",
            (skill_id, agent_key),
        ).fetchone()

        record_id = existing["id"] if existing else str(uuid.uuid4())
        now = int(time.time())

        try:
            if mode == "symlink":
                self._sync_symlink(source_dir, target_dir)
            else:
                self._sync_copy(source_dir, target_dir)

            # Upsert
            self.db.conn.execute(
                """
                INSERT INTO sync_records (id, skill_id, agent_key, target_path,
                    source_hash, synced_at, status, error_message)
                VALUES (?, ?, ?, ?, ?, ?, 'synced', NULL)
                ON CONFLICT(skill_id, agent_key) DO UPDATE SET
                    target_path = excluded.target_path,
                    source_hash = excluded.source_hash,
                    synced_at = excluded.synced_at,
                    status = 'synced',
                    error_message = NULL
                """,
                (record_id, skill_id, agent_key, str(target_dir), skill.content_hash, now),
            )
        except Exception as e:
            self.db.conn.execute(
                """
                INSERT INTO sync_records (id, skill_id, agent_key, target_path,
                    source_hash, synced_at, status, error_message)
                VALUES (?, ?, ?, ?, ?, ?, 'error', ?)
                ON CONFLICT(skill_id, agent_key) DO UPDATE SET
                    status = 'error',
                    error_message = excluded.error_message,
                    synced_at = excluded.synced_at
                """,
                (record_id, skill_id, agent_key, str(target_dir), None, now, str(e)),
            )
            raise

        self.db.conn.commit()

        return SyncRecord(
            id=record_id,
            skill_id=skill_id,
            agent_key=agent_key,
            target_path=str(target_dir),
            source_hash=skill.content_hash,
            synced_at=now,
            status="synced",
        )

    def unsync_skill_from_agent(self, skill_id: str, agent_key: str) -> bool:
        """取消同步."""
        from .skill import SkillManager

        skill = SkillManager(self.db).get_by_id(skill_id)
        if not skill:
            return False

        record = self.db.conn.execute(
            "SELECT * FROM sync_records WHERE skill_id = ? AND agent_key = ?",
            (skill_id, agent_key),
        ).fetchone()

        if record:
            target = Path(record["target_path"])
            if target.exists():
                if target.is_symlink():
                    target.unlink()
                else:
                    shutil.rmtree(target)

            self.db.conn.execute(
                "DELETE FROM sync_records WHERE skill_id = ? AND agent_key = ?",
                (skill_id, agent_key),
            )
            self.db.conn.commit()

        return True

    def sync_all_for_skill(self, skill_id: str) -> List[SyncRecord]:
        """将 skill 同步到所有已启用且已检测的 agent."""
        from .agent import AgentManager
        agents = AgentManager(self.db).get_detected()
        results = []
        for agent in agents:
            record = self.sync_skill_to_agent(skill_id, agent.key, agent.sync_mode)
            results.append(record)
        return results

    @staticmethod
    def _sync_symlink(source: Path, target: Path) -> None:
        """通过 symlink 同步."""
        if target.exists() or target.is_symlink():
            if target.is_symlink():
                target.unlink()
            else:
                shutil.rmtree(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.symlink_to(source.resolve(), target_is_directory=True)

    @staticmethod
    def _sync_copy(source: Path, target: Path) -> None:
        """通过复制同步."""
        if target.exists():
            if target.is_symlink():
                target.unlink()
            else:
                shutil.rmtree(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(source, target)
