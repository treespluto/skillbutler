"""CLI 命令实现 —— Click 命令行界面.

命令设计参考 npm/pip 风格：
  skh list / search / info / install / uninstall / sync / agent / doctor
"""

import json
import sys
import time
from pathlib import Path
from typing import Optional

import click

from ..models.database import Database
from ..models.skill import SkillManager, Skill
from ..models.agent import AgentManager, Agent
from ..models.sync import SyncManager, SyncRecord


def _print_json(data):
    """输出 JSON 到 stdout."""
    print(json.dumps(data, ensure_ascii=False, indent=2))


def _skill_to_dict(skill: Skill, sync_records: Optional[list] = None) -> dict:
    """Skill 转可序列化字典."""
    d = skill.to_dict()
    if sync_records is not None:
        d["sync_status"] = [
            {"agent_key": r.agent_key, "status": r.status, "synced_at": r.synced_at}
            for r in sync_records
        ]
    return d


def _agent_to_dict(agent: Agent) -> dict:
    """Agent 转可序列化字典."""
    return {
        "key": agent.key,
        "display_name": agent.display_name,
        "global_skills_dir": agent.global_skills_dir,
        "project_skills_dir": agent.project_skills_dir,
        "detect_dir": agent.detect_dir,
        "is_detected": agent.is_detected,
        "enabled": agent.enabled,
        "sync_mode": agent.sync_mode,
        "global_path": str(agent.global_path()),
    }


# ── 通用装饰器 ──────────────────────────────────────────────


def json_option(f):
    """为命令添加 --json 选项."""
    return click.option(
        "--json", "json_mode", is_flag=True, default=False, help="JSON 格式输出"
    )(f)


# ── Click 主入口 ──────────────────────────────────────────────


@click.group()
@click.version_option(version="0.1.0", prog_name="skh")
def cli():
    """🏠 skill-housekeeper —— macOS 本地 AI Agent Skill 统一管理器."""


# ── list / search / info ──────────────────────────────────────


@cli.command("list")
@json_option
@click.option("--tag", "-t", help="按标签过滤")
@click.option("--agent", "-a", help="按 agent 过滤")
def list_skills(json_mode: bool, tag: Optional[str], agent: Optional[str]):
    """列出所有已安装的 skill."""
    db = Database.get_instance()
    db.init_schema()

    mgr = SkillManager(db)
    sync_mgr = SyncManager(db)
    skills = mgr.get_all()

    result = []
    for skill in skills:
        records = sync_mgr.get_records_for_skill(skill.id)

        if tag:
            skill_tags = _get_skill_tags(db, skill.id)
            if tag not in skill_tags:
                continue

        if agent:
            agent_keys = {r.agent_key for r in records}
            if agent not in agent_keys:
                continue

        result.append(_skill_to_dict(skill, records))

    if json_mode:
        _print_json(result)
    else:
        if not result:
            click.echo("📦 还没有安装任何 skill")
            click.echo("   使用 skh install <path> 安装你的第一个 skill")
            return

        click.echo(f"\n📦 已安装 {len(result)} 个 skill:\n")
        for idx, item in enumerate(result, 1):
            enabled_mark = "✅" if item.get("enabled", True) else "⏸️"
            click.echo(f"  {idx}. {enabled_mark} {item['name']}")
            if item.get("description"):
                click.echo(f"     {item['description'][:80]}")
            agents_synced = [
                s["agent_key"]
                for s in item.get("sync_status", [])
                if s["status"] == "synced"
            ]
            if agents_synced:
                click.echo(f"     已同步: {', '.join(agents_synced)}")
            click.echo()


@cli.command("search")
@json_option
@click.argument("keyword")
def search_skills(json_mode: bool, keyword: str):
    """全文搜索 skill."""
    db = Database.get_instance()
    db.init_schema()

    mgr = SkillManager(db)
    sync_mgr = SyncManager(db)
    results = mgr.search(keyword)

    result = []
    for skill in results:
        records = sync_mgr.get_records_for_skill(skill.id)
        result.append(_skill_to_dict(skill, records))

    if json_mode:
        _print_json(result)
    else:
        if not result:
            click.echo(f"🔍 没有找到与 '{keyword}' 相关的 skill")
            return

        click.echo(f'\n🔍 找到 {len(result)} 个结果（"{keyword}"）:\n')
        for idx, item in enumerate(result, 1):
            click.echo(f"  {idx}. {item['name']}")
            if item.get("description"):
                click.echo(f"     {item['description'][:80]}")
            click.echo()


@cli.command("info")
@json_option
@click.argument("name")
def info_skill(json_mode: bool, name: str):
    """查看 skill 详细信息."""
    db = Database.get_instance()
    db.init_schema()

    mgr = SkillManager(db)
    sync_mgr = SyncManager(db)
    skill = mgr.get_by_name(name)

    if not skill:
        if json_mode:
            _print_json({"error": f"Skill 不存在: {name}"})
        else:
            click.echo(f"❌ Skill 不存在: {name}")
        raise SystemExit(1)

    records = sync_mgr.get_records_for_skill(skill.id)
    result = _skill_to_dict(skill, records)

    if json_mode:
        _print_json(result)
    else:
        click.echo(f"\n⚡ {skill.name}")
        click.echo("─" * 50)
        if skill.description:
            click.echo(f"  📝 描述: {skill.description}")
        click.echo(f"  📂 来源: {skill.source_type}")
        if skill.source_ref:
            click.echo(f"  🔗 源路径: {skill.source_ref}")
        if skill.version:
            click.echo(f"  🏷️  版本: {skill.version}")
        if skill.content_hash:
            click.echo(f"  🔐 哈希: {skill.content_hash[:12]}...")
        if skill.created_at:
            created = time.strftime("%Y-%m-%d %H:%M", time.localtime(skill.created_at))
            click.echo(f"  📅 安装: {created}")
        click.echo()

        if records:
            click.echo("  📡 同步状态:")
            for r in records:
                icon = (
                    "✅"
                    if r.status == "synced"
                    else ("⚠️" if r.status == "error" else "⬜")
                )
                when = ""
                if r.synced_at:
                    when = time.strftime(
                        " · %m-%d %H:%M", time.localtime(r.synced_at)
                    )
                click.echo(f"    {icon} {r.agent_key}{when}")
        else:
            click.echo("  📡 同步状态: 未同步")
        click.echo()


# ── install / uninstall ────────────────────────────────────────


@cli.command("install")
@json_option
@click.argument("source")
@click.option("--as", "-n", "as_name", help="自定义安装名称")
@click.option("--no-sync", is_flag=True, help="安装后不自动同步")
def install_skill(json_mode: bool, source: str, as_name: Optional[str], no_sync: bool):
    """安装 skill —— 本地路径 或 GitHub URL (user/repo)."""
    db = Database.get_instance()
    db.init_schema()

    mgr = SkillManager(db)
    sync_mgr = SyncManager(db)

    try:
        # 判断来源类型
        if "github.com" in source or (source.count("/") == 1 and not source.startswith("/")):
            skill = mgr.install_from_github(source, name=as_name)
        else:
            source_path = Path(source).expanduser().resolve()
            skill = mgr.install_from_local(source_path, name=as_name)

        # 自动同步
        sync_status = []
        if not no_sync:
            am = AgentManager(db)
            am.scan_all()
            for agent in am.get_detected():
                try:
                    sync_mgr.sync_skill_to_agent(skill.id, agent.key, agent.sync_mode)
                    sync_status.append({"agent": agent.key, "status": "synced"})
                except Exception as e:
                    sync_status.append({"agent": agent.key, "status": f"error: {e}"})

        result = _skill_to_dict(skill)
        result["sync_result"] = sync_status

        if json_mode:
            _print_json(result)
        else:
            click.echo(f"\n✅ 已安装: {skill.name}")
            if sync_status:
                synced = [s["agent"] for s in sync_status if s["status"] == "synced"]
                if synced:
                    click.echo(f"   📡 已同步到: {', '.join(synced)}")
                failed = [
                    s["agent"] for s in sync_status if s["status"] != "synced"
                ]
                if failed:
                    click.echo(f"   ⚠️ 同步失败: {', '.join(failed)}")

    except ValueError as e:
        if json_mode:
            _print_json({"error": str(e)})
        else:
            click.echo(f"❌ {e}")
        raise SystemExit(1)


@cli.command("uninstall")
@json_option
@click.argument("name")
@click.option("--force", "-f", is_flag=True, help="强制卸载，跳过确认")
def uninstall_skill(json_mode: bool, name: str, force: bool):
    """卸载 skill."""
    db = Database.get_instance()
    db.init_schema()

    mgr = SkillManager(db)
    skill = mgr.get_by_name(name)

    if not skill:
        if json_mode:
            _print_json({"error": f"Skill 不存在: {name}"})
        else:
            click.echo(f"❌ Skill 不存在: {name}")
        raise SystemExit(1)

    if not force and not json_mode:
        if not click.confirm(f"确认卸载 {name}？"):
            click.echo("已取消")
            return

    mgr.uninstall(skill.id)

    if json_mode:
        _print_json({"status": "uninstalled", "name": name})
    else:
        click.echo(f"🗑️  已卸载: {name}")


# ── sync / unsync ──────────────────────────────────────────────


@cli.command("sync")
@json_option
@click.option("--skill", "-s", "skill_name", help="指定 skill 名称")
@click.option("--agent", "-a", help="指定 agent key")
@click.option("--all", "sync_all", is_flag=True, help="同步全部 skill 到全部 agent")
def sync_skills(
    json_mode: bool, skill_name: Optional[str], agent: Optional[str], sync_all: bool
):
    """同步 skill 到 agent."""
    db = Database.get_instance()
    db.init_schema()

    mgr = SkillManager(db)
    am = AgentManager(db)
    sync_mgr = SyncManager(db)

    am.scan_all()

    if sync_all:
        skills = mgr.get_all()
        if not skills:
            click.echo("📦 还没有安装任何 skill")
            return

        for skill in skills:
            records = sync_mgr.sync_all_for_skill(skill.id)
            if json_mode:
                _print_json(_skill_to_dict(skill, records))
            else:
                click.echo(f"✅ {skill.name} → 已同步到 {len(records)} 个 agent")
        return

    if not skill_name:
        click.echo("❌ 需要指定 --skill 或 --all")
        raise SystemExit(1)

    skill = mgr.get_by_name(skill_name)
    if not skill:
        click.echo(f"❌ Skill 不存在: {skill_name}")
        raise SystemExit(1)

    if agent:
        target = am.get_by_key(agent)
        if not target:
            click.echo(f"❌ Agent 不存在: {agent}")
            raise SystemExit(1)
        record = sync_mgr.sync_skill_to_agent(skill.id, agent, target.sync_mode)
        if json_mode:
            _print_json({
                "skill": skill.name,
                "agent": agent,
                "status": record.status,
                "target_path": record.target_path,
            })
        else:
            click.echo(f"✅ {skill.name} → {agent} 同步完成")
    else:
        records = sync_mgr.sync_all_for_skill(skill.id)
        if json_mode:
            _print_json(_skill_to_dict(skill, records))
        else:
            click.echo(f"✅ {skill.name} → 已同步到 {len(records)} 个 agent")


@cli.command("unsync")
@json_option
@click.argument("name")
@click.option("--agent", "-a", help="指定 agent（不指定则全部取消）")
def unsync_skill(json_mode: bool, name: str, agent: Optional[str]):
    """取消 skill 与 agent 的同步."""
    db = Database.get_instance()
    db.init_schema()

    mgr = SkillManager(db)
    sync_mgr = SyncManager(db)

    skill = mgr.get_by_name(name)
    if not skill:
        click.echo(f"❌ Skill 不存在: {name}")
        raise SystemExit(1)

    if agent:
        sync_mgr.unsync_skill_from_agent(skill.id, agent)
    else:
        records = sync_mgr.get_records_for_skill(skill.id)
        for r in records:
            sync_mgr.unsync_skill_from_agent(skill.id, r.agent_key)

    if json_mode:
        _print_json({"status": "unsynced", "skill": name, "agent": agent or "all"})
    else:
        click.echo(f"🔗 已取消同步: {name}")


# ── agent ──────────────────────────────────────────────────────


@cli.group()
def agent():
    """Agent 管理."""


@agent.command("list")
@json_option
@click.option("--detected", "-d", is_flag=True, help="只显示已检测到的")
def agent_list(json_mode: bool, detected: bool):
    """列出所有 agent."""
    db = Database.get_instance()
    db.init_schema()

    am = AgentManager(db)
    am.scan_all()

    agents = am.get_detected() if detected else am.get_all()
    result = [_agent_to_dict(a) for a in agents]

    if json_mode:
        _print_json(result)
    else:
        if not result:
            click.echo("🤖 没有检测到任何 agent")
            return

        click.echo(f"\n🤖 {len(result)} 个 agent:\n")
        for a in agents:
            icon = "✅" if a.is_detected else "⬜"
            status = "已检测" if a.is_detected else "未安装"
            mode = "🔗" if a.sync_mode == "symlink" else "📋"
            click.echo(f"  {icon} {a.display_name} ({a.key}) — {status} {mode}")
        click.echo()


@agent.command("scan")
@json_option
def agent_scan(json_mode: bool):
    """重新扫描已安装的 agent."""
    db = Database.get_instance()
    db.init_schema()

    am = AgentManager(db)
    agents = am.scan_all()

    result = [_agent_to_dict(a) for a in agents]
    if json_mode:
        _print_json(result)
    else:
        detected = [a for a in agents if a.is_detected]
        click.echo(f"\n🔍 扫描完成，检测到 {len(detected)} 个 agent:")
        for a in detected:
            click.echo(f"  ✅ {a.display_name} ({a.key})")
        click.echo()


@agent.command("enable")
@click.argument("key")
def agent_enable(key: str):
    """启用 agent."""
    db = Database.get_instance()
    db.init_schema()

    am = AgentManager(db)
    agent_obj = am.get_by_key(key)
    if not agent_obj:
        click.echo(f"❌ Agent 不存在: {key}")
        raise SystemExit(1)

    am.enable(key)
    click.echo(f"✅ 已启用: {agent_obj.display_name} ({key})")


@agent.command("disable")
@click.argument("key")
def agent_disable(key: str):
    """禁用 agent."""
    db = Database.get_instance()
    db.init_schema()

    am = AgentManager(db)
    agent_obj = am.get_by_key(key)
    if not agent_obj:
        click.echo(f"❌ Agent 不存在: {key}")
        raise SystemExit(1)

    am.disable(key)
    click.echo(f"⏸️  已禁用: {agent_obj.display_name} ({key})")


# ── doctor ──────────────────────────────────────────────────────


@cli.command("doctor")
@json_option
def doctor(json_mode: bool):
    """健康检查 —— 数据库、agent、同步状态."""
    db = Database.get_instance()

    checks = []

    def ok(name):
        checks.append({"name": name, "status": "ok"})

    def warn(name, msg):
        checks.append({"name": name, "status": "warn", "message": msg})

    def fail(name, msg):
        checks.append({"name": name, "status": "fail", "message": msg})

    # 1. 数据库
    try:
        db.init_schema()
        db.conn.execute("SELECT 1 FROM skills LIMIT 0")
        db.conn.execute("SELECT 1 FROM agents LIMIT 0")
        ok("数据库连接")
    except Exception as e:
        fail("数据库连接", str(e))

    # 2. 中央仓库目录
    central_dir = db.config.data_dir / "central"
    if central_dir.exists():
        ok(f"中央仓库 ({central_dir})")
    else:
        warn(f"中央仓库 ({central_dir})", "目录尚不存在，安装第一个 skill 后自动创建")

    # 3. Agent 检测
    try:
        am = AgentManager(db)
        agents = am.scan_all()
        detected = [a for a in agents if a.is_detected]
        ok(f"Agent 检测 ({len(detected)} 个已检测, {len(agents)} 个注册)")
    except Exception as e:
        fail("Agent 检测", str(e))

    # 4. Skill 统计
    try:
        mgr = SkillManager(db)
        skills = mgr.get_all()
        ok(f"已安装 Skill ({len(skills)} 个)")
    except Exception as e:
        fail("Skill 统计", str(e))

    # 5. 同步状态
    try:
        sync_mgr = SyncManager(db)
        sync_count = 0
        error_count = 0
        for skill in skills:
            for r in sync_mgr.get_records_for_skill(skill.id):
                if r.status == "synced":
                    sync_count += 1
                elif r.status == "error":
                    error_count += 1
        ok(f"同步状态 ({sync_count} 已同步, {error_count} 异常)")
    except Exception as e:
        fail("同步状态", str(e))

    if json_mode:
        _print_json({
            "checks": checks,
            "summary": f"{sum(1 for c in checks if c['status'] == 'ok')}/{len(checks)} 项正常",
        })
    else:
        click.echo("\n🩺 skill-housekeeper 健康检查\n")
        for c in checks:
            icon = "✅" if c["status"] == "ok" else ("⚠️" if c["status"] == "warn" else "❌")
            msg = f"  {icon} {c['name']}"
            if c.get("message"):
                msg += f"  — {c['message']}"
            click.echo(msg)

        ok_count = sum(1 for c in checks if c["status"] == "ok")
        click.echo(f"\n  {ok_count}/{len(checks)} 项正常")

        if len(skills) == 0:
            click.echo("\n  💡 试试: skh install <path-to-skill>")
        click.echo()


# ── 辅助函数 ────────────────────────────────────────────────────


def _get_skill_tags(db: Database, skill_id: str) -> list:
    """获取 skill 的标签列表."""
    rows = db.conn.execute(
        """
        SELECT t.name FROM tags t
        INNER JOIN skill_tags st ON t.id = st.tag_id
        WHERE st.skill_id = ?
        """,
        (skill_id,),
    ).fetchall()
    return [r[0] for r in rows]
