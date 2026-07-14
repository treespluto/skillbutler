"""数据库初始化测试."""

import tempfile
from pathlib import Path
from src.models.database import Database, DatabaseConfig


def test_database_init():
    """测试数据库初始化."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config = DatabaseConfig(
            db_path=Path(tmpdir) / "test.db",
            data_dir=Path(tmpdir),
        )
        db = Database(config)
        db.init_schema()

        # 验证表存在
        tables = db.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
        table_names = [t[0] for t in tables]
        assert "skills" in table_names
        assert "agents" in table_names
        assert "sync_records" in table_names
        assert "tags" in table_names
        assert "scenarios" in table_names
        assert "skills_fts" in table_names


def test_agent_seed():
    """测试内置 agent 写入."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config = DatabaseConfig(
            db_path=Path(tmpdir) / "test.db",
            data_dir=Path(tmpdir),
        )
        db = Database(config)
        db.init_schema()

        from src.models.agent import AgentManager
        am = AgentManager(db)
        am.seed_builtin_agents()

        agents = am.get_all()
        assert len(agents) > 0
        assert any(a.key == "codex" for a in agents)
