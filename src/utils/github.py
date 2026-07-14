"""GitHub 仓库下载工具 —— 从 GitHub 拉取 skill 源码."""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse


def parse_github_ref(source: str) -> dict:
    """解析 GitHub 引用.

    支持格式：
    - github.com/user/repo
    - https://github.com/user/repo
    - user/repo
    - github.com/user/repo/tree/branch
    - user/repo@branch

    返回 {"owner": ..., "repo": ..., "branch": "main", "subpath": None}
    """
    branch = "main"
    subpath = None

    # 去掉协议前缀
    s = source.strip()
    if s.startswith("http://"):
        s = s[7:]
    elif s.startswith("https://"):
        s = s[8:]

    # 去掉 github.com/
    if s.startswith("github.com/"):
        s = s[11:]

    # 提取 owner/repo
    parts = s.split("/")
    if len(parts) < 2:
        raise ValueError(f"无效的 GitHub 引用: {source}")

    owner = parts[0]
    repo = parts[1].split("@")[0]

    # 分支 @
    if "@" in parts[1]:
        branch = parts[1].split("@", 1)[1]

    # /tree/ 分支或子路径
    remaining = "/".join(parts[2:]) if len(parts) > 2 else ""
    if remaining.startswith("tree/"):
        tree_parts = remaining.split("/", 2)  # tree/<branch>/...
        branch = tree_parts[1]
        if len(tree_parts) > 2:
            subpath = tree_parts[2]

    return {
        "owner": owner,
        "repo": repo.removesuffix(".git"),
        "branch": branch,
        "subpath": subpath,
    }


class GitHubClient:
    """GitHub 仓库下载器 —— 优先用 git clone，兜底用 tarball."""

    PROXY_ENV = {
        "http_proxy": "http://127.0.0.1:7897",
        "https_proxy": "http://127.0.0.1:7897",
    }

    @classmethod
    def clone(
        cls,
        owner: str,
        repo: str,
        branch: str = "main",
        subpath: Optional[str] = None,
        dest: Optional[Path] = None,
    ) -> Path:
        """Clone 仓库到临时目录，返回 skill 目录路径.

        如果指定了 subpath，返回子目录；否则返回仓库根目录。
        """
        dest = dest or Path(tempfile.mkdtemp(prefix="skh-"))
        repo_url = f"https://github.com/{owner}/{repo}.git"

        # 尝试 git clone（不携带完整历史以加速）
        clone_dir = dest / repo
        try:
            cls._run_git_clone(repo_url, branch, clone_dir)
        except Exception:
            # git clone 失败，尝试 tarball
            cls._download_tarball(owner, repo, branch, clone_dir)

        # 确定返回路径
        if subpath:
            target = clone_dir / subpath
            if not target.exists():
                raise ValueError(f"仓库中找不到子路径: {subpath}")
        else:
            target = clone_dir

        # 验证是否有 SKILL.md
        skill_md = target / "SKILL.md"
        if not skill_md.exists():
            raise ValueError(f"仓库/路径中缺少 SKILL.md: {owner}/{repo}")

        return target

    @classmethod
    def _run_git_clone(cls, url: str, branch: str, dest: Path) -> None:
        """执行 git clone."""
        env = os.environ.copy()
        env.update(cls.PROXY_ENV)

        cmd = [
            "git", "clone",
            "--depth", "1",
            "--single-branch",
            "--branch", branch,
            url,
            str(dest),
        ]
        result = subprocess.run(
            cmd,
            env=env,
            capture_output=True,
            text=True,
            timeout=120,
        )
        if result.returncode != 0:
            raise RuntimeError(f"git clone 失败: {result.stderr.strip()}")

    @classmethod
    def _download_tarball(cls, owner: str, repo: str, branch: str, dest: Path) -> None:
        """使用 urllib 下载 tarball 并解压."""
        import urllib.request
        import tarfile
        import io

        url = f"https://github.com/{owner}/{repo}/archive/refs/heads/{branch}.tar.gz"

        proxy_handler = urllib.request.ProxyHandler({
            "http": cls.PROXY_ENV["http_proxy"],
            "https": cls.PROXY_ENV["https_proxy"],
        })
        opener = urllib.request.build_opener(proxy_handler)

        req = urllib.request.Request(url, headers={"User-Agent": "skh/0.1.0"})
        with opener.open(req, timeout=60) as resp:
            data = resp.read()

        dest.mkdir(parents=True, exist_ok=True)

        # GitHub tarball 解压到 repo-branch/ 目录，需要提一层
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            # 获取顶层目录名
            members = tar.getmembers()
            if not members:
                raise RuntimeError("tarball 为空")

            prefix = members[0].name.split("/")[0] + "/"
            for member in members:
                # 去掉前缀
                rel = member.name[len(prefix):]
                if not rel:
                    continue
                member.name = rel
                tar.extract(member, dest)
