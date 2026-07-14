"""Skill 安装/卸载测试."""

import tempfile
from pathlib import Path
from src.models.database import Database, DatabaseConfig
from src.models.skill import SkillManager


def _make_test_skill(base_dir: Path, name: str = "test-skill") -> Path:
    """创建测试用 skill 目录."""
    skill_dir = base_dir / name
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(
        "---\nname: test-skill\ndescription: A test skill\n---\n\n# Test\n"
    )
    return skill_dir


def test_install_and_uninstall():
    """测试安装与卸载 skill."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        config = DatabaseConfig(db_path=tmp / "test.db", data_dir=tmp / "data")
        db = Database(config)
        db.init_schema()

        manager = SkillManager(db)

        # 创建测试 skill
        source = _make_test_skill(tmp / "source", "my-skill")

        # 安装
        skill = manager.install_from_local(source)
        assert skill.name == "my-skill"
        assert skill.source_type == "local"
        assert skill.content_hash is not None

        # 中央仓库存在
        central = Path(skill.central_path)
        assert central.exists()
        assert (central / "SKILL.md").exists()

        # 卸载
        assert manager.uninstall(skill.id)
        assert not central.exists()
        assert manager.get_by_id(skill.id) is None


def test_search():
    """测试全文搜索."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        config = DatabaseConfig(db_path=tmp / "test.db", data_dir=tmp / "data")
        db = Database(config)
        db.init_schema()

        manager = SkillManager(db)

        source = _make_test_skill(tmp / "source", "debug-skill")
        manager.install_from_local(source)

        results = manager.search("debug")
        assert len(results) == 1
        assert results[0].name == "debug-skill"
