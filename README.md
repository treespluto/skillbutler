# 🏠 skill-housekeeper

> macOS 本地 AI Agent Skill 统一管理器

自动检测你本地的 AI 编程 Agent（Codex、Claude Code、Cursor、Copilot 等），统一管理所有 Skill，一键同步到各处。

## 安装

```bash
pipx install skill-housekeeper
# 或
pip install -e .
```

## 快速开始

```bash
# 扫描本地已安装的 AI Agent
skh agent scan

# 安装一个 skill
skh install ~/my-skills/my-awesome-skill

# 查看所有 skill
skh list

# 同步到所有 agent
skh sync --all

# 搜索
skh search tdd
```

## 支持的 Agent

| Agent | 检测方式 |
|-------|---------|
| Codex | `~/.codex/` 存在 |
| Claude Code | `~/.claude/` 存在 |
| Cursor | `~/.cursor/` 存在 |
| GitHub Copilot | `~/.copilot/` 存在 |
| Windsurf | `~/.codeium/windsurf/` 存在 |
| Gemini CLI | `~/.gemini/` 存在 |

## 开发

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 格式化
black src/ tests/
ruff check src/ tests/
```

## 架构

```
~/.skill-housekeeper/
├── skill-housekeeper.db    # SQLite 数据库
└── central/                # 中央 skill 仓库
    ├── tdd/
    │   └── SKILL.md
    └── ...

~/.codex/skills/tdd → ~/.skill-housekeeper/central/tdd  # symlink
~/.claude/skills/tdd → ~/.skill-housekeeper/central/tdd # symlink
```

## License

MIT
