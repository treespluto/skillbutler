"""CLI 命令测试."""

import json
import tempfile
from pathlib import Path

import pytest
from click.testing import CliRunner

from src.cli.commands import cli
from src.models.database import Database, DatabaseConfig


def _make_test_skill(base_dir: Path, name: str = "test-skill") -> Path:
    """创建测试用 skill 目录."""
    skill_dir = base_dir / name
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: 测试用 skill\n---\n\n# Test\n"
    )
    return skill_dir


def _make_db() -> Database:
    """创建独立临时数据库并重置单例."""
    tmpdir = tempfile.mkdtemp(prefix="skh-test-")
    tmp = Path(tmpdir)
    config = DatabaseConfig(db_path=tmp / "test.db", data_dir=tmp / "data")
    Database._instance = Database(config)
    db = Database._instance
    db._conn = None
    db.init_schema()
    return db


def _cleanup_db():
    """清理数据库单例."""
    if Database._instance:
        try:
            Database._instance.close()
        except Exception:
            pass
    Database._instance = None


@pytest.fixture
def runner():
    """每次测试前重置数据库单例."""
    _cleanup_db()
    _make_db()
    yield CliRunner()
    _cleanup_db()


class TestListCommand:
    def test_list_empty(self, runner):
        result = runner.invoke(cli, ["list"])
        assert result.exit_code == 0
        assert "还没有安装任何 skill" in result.output

    def test_list_with_skill(self, runner):
        source = _make_test_skill(Path(tempfile.mkdtemp(prefix="skh-src-")), "demo-skill")
        result = runner.invoke(cli, ["install", str(source), "--no-sync"])
        assert result.exit_code == 0, result.output

        result = runner.invoke(cli, ["list"])
        assert result.exit_code == 0
        assert "demo-skill" in result.output

    def test_list_json(self, runner):
        source = _make_test_skill(Path(tempfile.mkdtemp(prefix="skh-src-")), "demo-skill")
        runner.invoke(cli, ["install", str(source), "--no-sync"])

        result = runner.invoke(cli, ["list", "--json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]["name"] == "demo-skill"


class TestSearchCommand:
    def test_search_found(self, runner):
        source = _make_test_skill(Path(tempfile.mkdtemp(prefix="skh-src-")), "debug-tool")
        runner.invoke(cli, ["install", str(source), "--no-sync"])

        result = runner.invoke(cli, ["search", "debug"])
        assert result.exit_code == 0
        assert "debug-tool" in result.output

    def test_search_not_found(self, runner):
        result = runner.invoke(cli, ["search", "nonexistent"])
        assert result.exit_code == 0
        assert "没有找到" in result.output

    def test_search_json(self, runner):
        source = _make_test_skill(Path(tempfile.mkdtemp(prefix="skh-src-")), "debug-tool")
        runner.invoke(cli, ["install", str(source), "--no-sync"])

        result = runner.invoke(cli, ["search", "debug", "--json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert len(data) == 1
        assert data[0]["name"] == "debug-tool"


class TestInfoCommand:
    def test_info_found(self, runner):
        source = _make_test_skill(Path(tempfile.mkdtemp(prefix="skh-src-")), "info-skill")
        runner.invoke(cli, ["install", str(source), "--no-sync"])

        result = runner.invoke(cli, ["info", "info-skill"])
        assert result.exit_code == 0
        assert "info-skill" in result.output
        assert "测试用 skill" in result.output

    def test_info_not_found(self, runner):
        result = runner.invoke(cli, ["info", "nonexistent"])
        assert result.exit_code == 1
        assert "不存在" in result.output

    def test_info_json(self, runner):
        source = _make_test_skill(Path(tempfile.mkdtemp(prefix="skh-src-")), "info-skill")
        runner.invoke(cli, ["install", str(source), "--no-sync"])

        result = runner.invoke(cli, ["info", "info-skill", "--json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data["name"] == "info-skill"
        assert "sync_status" in data


class TestInstallUninstall:
    def test_install_local(self, runner):
        source = _make_test_skill(Path(tempfile.mkdtemp(prefix="skh-src-")), "new-skill")
        result = runner.invoke(cli, ["install", str(source), "--no-sync"])
        assert result.exit_code == 0, result.output
        assert "已安装" in result.output
        assert "new-skill" in result.output

    def test_install_duplicate(self, runner):
        source = _make_test_skill(Path(tempfile.mkdtemp(prefix="skh-src-")), "dup-skill")
        runner.invoke(cli, ["install", str(source), "--no-sync"])
        result = runner.invoke(cli, ["install", str(source), "--no-sync"])
        assert result.exit_code == 1
        assert "已存在" in result.output

    def test_install_as_name(self, runner):
        source = _make_test_skill(Path(tempfile.mkdtemp(prefix="skh-src-")), "orig-name")
        result = runner.invoke(
            cli, ["install", str(source), "--as", "custom-name", "--no-sync"]
        )
        assert result.exit_code == 0, result.output
        assert "custom-name" in result.output

    def test_install_json(self, runner):
        source = _make_test_skill(Path(tempfile.mkdtemp(prefix="skh-src-")), "json-skill")
        result = runner.invoke(
            cli, ["install", str(source), "--no-sync", "--json"]
        )
        assert result.exit_code == 0, result.output
        data = json.loads(result.output)
        assert data["name"] == "json-skill"

    def test_uninstall(self, runner):
        source = _make_test_skill(Path(tempfile.mkdtemp(prefix="skh-src-")), "gone-skill")
        runner.invoke(cli, ["install", str(source), "--no-sync"])

        result = runner.invoke(cli, ["uninstall", "gone-skill", "--force"])
        assert result.exit_code == 0
        assert "已卸载" in result.output

        result = runner.invoke(cli, ["info", "gone-skill"])
        assert result.exit_code == 1

    def test_uninstall_not_found(self, runner):
        result = runner.invoke(cli, ["uninstall", "nonexistent", "--force"])
        assert result.exit_code == 1
        assert "不存在" in result.output


class TestAgentCommands:
    def test_agent_list(self, runner):
        result = runner.invoke(cli, ["agent", "list"])
        assert result.exit_code == 0

    def test_agent_scan(self, runner):
        result = runner.invoke(cli, ["agent", "scan"])
        assert result.exit_code == 0

    def test_agent_enable_disable(self, runner):
        result = runner.invoke(cli, ["agent", "enable", "codex"])
        assert result.exit_code == 0
        assert "已启用" in result.output

        result = runner.invoke(cli, ["agent", "disable", "codex"])
        assert result.exit_code == 0
        assert "已禁用" in result.output

    def test_agent_nonexistent(self, runner):
        result = runner.invoke(cli, ["agent", "enable", "no-such-agent"])
        assert result.exit_code == 1

    def test_agent_list_json(self, runner):
        result = runner.invoke(cli, ["agent", "list", "--json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert isinstance(data, list)
        assert len(data) > 0
        assert "key" in data[0]
        assert "display_name" in data[0]


class TestDoctorCommand:
    def test_doctor(self, runner):
        result = runner.invoke(cli, ["doctor"])
        assert result.exit_code == 0
        assert "健康检查" in result.output

    def test_doctor_json(self, runner):
        result = runner.invoke(cli, ["doctor", "--json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "checks" in data
        assert "summary" in data


class TestSyncCommands:
    def test_sync_missing_skill(self, runner):
        result = runner.invoke(cli, ["sync", "--skill", "nonexistent"])
        assert result.exit_code == 1

    def test_sync_needs_skill_or_all(self, runner):
        result = runner.invoke(cli, ["sync"])
        assert result.exit_code == 1

    def test_unsync_missing_skill(self, runner):
        result = runner.invoke(cli, ["unsync", "nonexistent"])
        assert result.exit_code == 1


class TestVersion:
    def test_version(self, runner):
        result = runner.invoke(cli, ["--version"])
        assert result.exit_code == 0
        assert "0.1.0" in result.output


class TestGitHubParseUtil:
    """GitHub 引用解析."""

    def test_user_repo(self):
        from src.utils.github import parse_github_ref
        r = parse_github_ref("user/repo")
        assert r["owner"] == "user"
        assert r["repo"] == "repo"
        assert r["branch"] == "main"

    def test_user_repo_branch(self):
        from src.utils.github import parse_github_ref
        r = parse_github_ref("user/repo@dev")
        assert r["owner"] == "user"
        assert r["repo"] == "repo"
        assert r["branch"] == "dev"

    def test_full_url(self):
        from src.utils.github import parse_github_ref
        r = parse_github_ref("https://github.com/a/b")
        assert r["owner"] == "a"
        assert r["repo"] == "b"

    def test_with_git_suffix(self):
        from src.utils.github import parse_github_ref
        r = parse_github_ref("a/b.git")
        assert r["repo"] == "b"
