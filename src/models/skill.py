"""Skill 数据模型与操作."""

import uuid
import hashlib
import shutil
import time
from pathlib import Path
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field

from .database import Database


@dataclass
class Skill:
    """Skill 数据对象."""

    id: str
    name: str
    description: Optional[str] = None
    source_type: str = "local"
    source_ref: Optional[str] = None
    source_branch: str = "main"
    source_subpath: Optional[str] = None
    content_hash: Optional[str] = None
    version: Optional[str] = None
    central_path: Optional[str] = None
    enabled: bool = True
    created_at: Optional[int] = None
    updated_at: Optional[int] = None

    @staticmethod
    def from_row(row: Dict[str, Any]) -> "Skill":
        """从数据库行创建 Skill 对象."""
        return Skill(
            id=row["id"],
            name=row["name"],
            description=row.get("description"),
            source_type=row["source_type"],
            source_ref=row.get("source_ref"),
            source_branch=row.get("source_branch", "main"),
            source_subpath=row.get("source_subpath"),
            content_hash=row.get("content_hash"),
            version=row.get("version"),
            central_path=row.get("central_path"),
            enabled=bool(row["enabled"]),
            created_at=row.get("created_at"),
            updated_at=row.get("updated_at"),
        )

    def to_dict(self) -> Dict[str, Any]:
        """转为字典."""
        return {k: v for k, v in self.__dict__.items()}


class SkillManager:
    """Skill CRUD 操作."""

    def __init__(self, db: Optional[Database] = None):
        self.db = db or Database.get_instance()

    def get_all(self) -> List[Skill]:
        """获取所有 skill."""
        rows = self.db.conn.execute(
            "SELECT * FROM skills ORDER BY name"
        ).fetchall()
        return [Skill.from_row(dict(r)) for r in rows]

    def get_by_name(self, name: str) -> Optional[Skill]:
        """按名称查找."""
        row = self.db.conn.execute(
            "SELECT * FROM skills WHERE name = ?", (name,)
        ).fetchone()
        return Skill.from_row(dict(row)) if row else None

    def get_by_id(self, skill_id: str) -> Optional[Skill]:
        """按 ID 查找."""
        row = self.db.conn.execute(
            "SELECT * FROM skills WHERE id = ?", (skill_id,)
        ).fetchone()
        return Skill.from_row(dict(row)) if row else None

    def search(self, query: str) -> List[Skill]:
        """全文搜索."""
        rows = self.db.conn.execute(
            """
            SELECT s.* FROM skills s
            INNER JOIN skills_fts fts ON s.rowid = fts.rowid
            WHERE skills_fts MATCH ?
            ORDER BY rank
            """,
            (query,),
        ).fetchall()
        return [Skill.from_row(dict(r)) for r in rows]

    def install_from_local(self, source_path: Path, name: Optional[str] = None) -> Skill:
        """从本地目录安装 skill.

        Args:
            source_path: skill 源目录路径（包含 SKILL.md）
            name: 可选的自定义名称，默认使用目录名
        """
        source_path = source_path.resolve()
        if not source_path.is_dir():
            raise ValueError(f"路径不存在或不是目录: {source_path}")

        # 检查 SKILL.md
        skill_md = source_path / "SKILL.md"
        if not skill_md.exists():
            raise ValueError(f"目录缺少 SKILL.md: {source_path}")

        # 解析名称
        skill_name = name or source_path.name
        if not skill_name:
            raise ValueError("无法确定 skill 名称")

        # 检查是否已存在
        existing = self.get_by_name(skill_name)
        if existing:
            raise ValueError(f"Skill 已存在: {skill_name}")

        # 计算内容哈希
        content_hash = self._hash_directory(source_path)

        # 复制到中央仓库
        now = int(time.time())
        skill_id = str(uuid.uuid4())
        central_dir = self.db.config.data_dir / "central" / skill_name
        central_dir.parent.mkdir(parents=True, exist_ok=True)

        # 先删除旧目录
        if central_dir.exists():
            shutil.rmtree(central_dir)

        shutil.copytree(source_path, central_dir)

        # 写入数据库
        self.db.conn.execute(
            """
            INSERT INTO skills (id, name, description, source_type, source_ref,
                central_path, content_hash, created_at, updated_at)
            VALUES (?, ?, ?, 'local', ?, ?, ?, ?, ?)
            """,
            (
                skill_id,
                skill_name,
                self._read_description(central_dir),
                str(source_path),
                str(central_dir),
                content_hash,
                now,
                now,
            ),
        )
        self.db.conn.commit()

        return Skill(
            id=skill_id,
            name=skill_name,
            source_type="local",
            source_ref=str(source_path),
            central_path=str(central_dir),
            content_hash=content_hash,
            created_at=now,
            updated_at=now,
        )

    def uninstall(self, skill_id: str) -> bool:
        """卸载 skill."""
        skill = self.get_by_id(skill_id)
        if not skill:
            return False

        # 清理同步记录（外键级联）
        # 删除中央仓库文件
        if skill.central_path:
            central_dir = Path(skill.central_path)
            if central_dir.exists():
                shutil.rmtree(central_dir)

        # 从数据库删除
        self.db.conn.execute("DELETE FROM skills WHERE id = ?", (skill_id,))
        self.db.conn.commit()
        return True


    def install_from_github(self, source: str, name: Optional[str] = None) -> Skill:
        """从 GitHub 安装 skill.

        Args:
            source: GitHub 引用 (user/repo 或 user/repo@branch 或 URL)
            name: 可选的自定义名称
        """
        from ..utils.github import GitHubClient, parse_github_ref

        ref = parse_github_ref(source)
        skill_name = name or ref["repo"]

        # 检查是否已存在
        existing = self.get_by_name(skill_name)
        if existing:
            raise ValueError(f"Skill 已存在: {skill_name}")

        # 下载
        tmp_dir = None
        try:
            import tempfile
            tmp_dir = Path(tempfile.mkdtemp(prefix="skh-gh-"))
            repo_dir = GitHubClient.clone(
                owner=ref["owner"],
                repo=ref["repo"],
                branch=ref["branch"],
                subpath=ref.get("subpath"),
                dest=tmp_dir,
            )

            # 复用本地安装逻辑
            return self.install_from_local(repo_dir, name=skill_name)

        finally:
            # 清理临时目录
            if tmp_dir and tmp_dir.exists():
                import shutil
                shutil.rmtree(tmp_dir, ignore_errors=True)

    def _hash_directory(self, path: Path) -> str:
        """计算目录的内容哈希（遍历所有文件）."""
        hasher = hashlib.sha256()
        for f in sorted(path.rglob("*")):
            if f.is_file() and ".git" not in f.parts:
                hasher.update(str(f.relative_to(path)).encode())
                hasher.update(f.read_bytes())
        return hasher.hexdigest()

    @staticmethod
    def _read_description(skill_dir: Path) -> Optional[str]:
        """尝试从 SKILL.md frontmatter 读取 description."""
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            return None
        content = skill_md.read_text(encoding="utf-8")
        # 简单解析 YAML frontmatter
        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                for line in parts[1].strip().split("\n"):
                    if line.startswith("description:"):
                        return line.split(":", 1)[1].strip().strip('"').strip("'")
        return None
