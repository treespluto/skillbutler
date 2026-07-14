# skill-housekeeper 架构设计

## 定位

轻量级 macOS 本地 Skill 管理器：
- Python 原生 CLI（零额外运行时依赖，macOS 自带 Python 3）
- 原生 macOS GUI（SwiftUI / PyWebView）
- 自动检测本地已安装的 AI Agent 工具
- 统一管理 Skill，按需同步到各 Agent 目录
- 格式兼容引擎（SKILL.md / AGENTS.md / .mdc 等）

## 技术选型

| 层 | 技术 | 理由 |
|----|------|------|
| **CLI** | Python 3.9+ | macOS 自带，零安装 |
| **GUI** | SwiftUI (Tauri/Electron 太重，拒绝) | macOS 原生体验，动画流畅，占用低 |
| **数据存储** | SQLite (通过 Python sqlite3) | 轻量零配置，支持全文搜索 |
| **包管理** | pipx 安装 | 隔离环境 |
| **测试** | pytest | Python 生态标配 |

## 数据模型

```
skills/
├── central/            # 中央仓库：所有 skill 的源文件
│   ├── tdd/
│   │   └── SKILL.md
│   ├── diagnosing-bugs/
│   │   └── SKILL.md
│   └── ...
│
├── agents/             # Agent 目录：symlink → central/
│   ├── codex/
│   │   └── skills/
│   │       └── tdd -> ../../../central/tdd
│   └── cursor/
│       └── skills/
│           └── tdd -> ../../../central/tdd
```

### SQLite 表结构

```sql
-- Skill 主表
CREATE TABLE skills (
    id TEXT PRIMARY KEY,         -- UUID
    name TEXT NOT NULL,          -- 唯一名称
    description TEXT,
    source_type TEXT,            -- local / github / url
    source_ref TEXT,             -- GitHub URL / 本地路径
    source_branch TEXT,
    source_subpath TEXT,         -- monorepo 中的子路径
    content_hash TEXT,           -- SHA-256，用于变更检测
    version TEXT,
    enabled INTEGER DEFAULT 1,
    created_at INTEGER,
    updated_at INTEGER
);

-- Agent 注册表
CREATE TABLE agents (
    key TEXT PRIMARY KEY,        -- "codex", "cursor", "claude_code"
    display_name TEXT NOT NULL,  -- "Codex", "Cursor", "Claude Code"
    global_skills_dir TEXT,      -- ~/.codex/skills
    project_skills_dir TEXT,     -- .codex/skills
    detect_dir TEXT,             -- ~/.codex （检测路径）
    is_detected INTEGER,        -- 是否检测到已安装
    enabled INTEGER DEFAULT 1,
    sync_mode TEXT DEFAULT 'symlink'  -- symlink | copy
);

-- Skill-Agent 映射
CREATE TABLE skill_targets (
    id TEXT PRIMARY KEY,
    skill_id TEXT REFERENCES skills(id),
    agent_key TEXT REFERENCES agents(key),
    target_path TEXT,            -- 目标路径
    source_hash TEXT,            -- 同步时的源哈希
    synced_at INTEGER,
    status TEXT,                 -- synced / pending / error
    UNIQUE(skill_id, agent_key)
);

-- 标签
CREATE TABLE tags (
    id TEXT PRIMARY KEY,
    name TEXT UNIQUE
);

CREATE TABLE skill_tags (
    skill_id TEXT,
    tag_id TEXT,
    PRIMARY KEY (skill_id, tag_id)
);

-- 场景组（一键切换 skill 集）
CREATE TABLE scenarios (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    icon TEXT,
    sort_order INTEGER DEFAULT 0
);

CREATE TABLE scenario_skills (
    scenario_id TEXT,
    skill_id TEXT,
    PRIMARY KEY (scenario_id, skill_id)
);
```

## Agent 适配器架构

```
adapters/
├── __init__.py
├── base.py          # BaseAdapter 抽象类
├── codex.py         # Codex
├── claude_code.py   # Claude Code
├── cursor.py        # Cursor (skills + rules)
├── copilot.py       # GitHub Copilot
├── windsurf.py      # Windsurf
├── gemini.py        # Gemini CLI
├── registry.py      # 适配器注册表 + 自动检测
└── custom.py        # 用户自定义 agent
```

### 适配器接口

```python
class BaseAgentAdapter(ABC):
    key: str                    # "codex"
    display_name: str           # "Codex"
    global_skills_dir: Path     # ~/.codex/skills
    project_skills_dir: str     # .codex/skills
    detect_dir: Path            # ~/.codex

    @abstractmethod
    def is_installed(self) -> bool: ...
    
    @abstractmethod
    def validate_skill(self, skill_dir: Path) -> bool: ...
    
    def pre_sync_hook(self, skill, target): ...  # 同步前钩子
    def post_sync_hook(self, skill, target): ... # 同步后钩子
```

## CLI 命令设计

```
skh --help

Commands:
  skh list                  # 列出所有 skill
  skh search <keyword>      # 搜索 skill
  skh info <name>           # 查看 skill 详情
  
  skh install <source>      # 安装 skill（本地路径/GitHub URL）
  skh install --from-github <user/repo>
  skh uninstall <name>      # 卸载 skill
  skh update <name>         # 更新 skill
  skh update --all          # 更新全部
  
  skh sync [--agent <key>]  # 同步 skill 到 agent
  skh unsync <name>         # 从 agent 取消同步
  
  skh agent list            # 列出已检测的 agent
  skh agent scan            # 重新扫描 agent
  skh agent enable <key>    # 启用 agent
  skh agent disable <key>   # 禁用 agent
  
  skh tag list              # 列出标签
  skh tag add <skill> <tag> # 添加标签
  
  skh scenario list         # 列出场景
  skh scenario create       # 创建场景
  skh scenario apply <name> # 应用场景（一键切换 skill 集）
  
  skh doctor                # 健康检查
  skh config                # 查看/修改配置
  skh init                  # 初始化 skill-housekeeper
```

## GUI 设计方向

- 原生 SwiftUI 窗口应用
- 通过 Python CLI 后端（subprocess 调用或嵌入式 Python）
- 三栏布局：侧边栏（场景/标签导航）+ Skill 列表 + 详情面板
- 拖拽安装 skill
- 实时搜索
- 暗色模式原生支持

## 开发阶段

1. **Phase 1**：数据模型 + SQLite + CLI 核心命令（list, install, uninstall, sync）
2. **Phase 2**：Agent 自动检测 + 格式转换适配
3. **Phase 3**：GUI（SwiftUI 原型）
4. **Phase 4**：高级功能（scenario, tag, doctor, update）
