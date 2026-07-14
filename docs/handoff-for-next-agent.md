# 交接文档 —— 给下一个 AI Agent

> 时间：2026-07-14 | 状态：Phase 1 骨架完成，等待 CLI + GUI 开发

## 当前状态

### ✅ 已完成
- 竞品调研报告（`docs/research-competitors.md`）
- Agent 格式调研（`docs/agent-formats-research.md`）
- 完整架构设计（`docs/architecture.md`）
- GUI 设计文档（`docs/gui-design.md`）
- SQLite 数据模型 + Schema（`src/models/database.py`）
- Skill CRUD 操作（`src/models/skill.py`）
- Agent 管理 + 自动检测（`src/models/agent.py`）
- Sync 同步引擎（`src/models/sync.py`）
- Agent 适配器基类 + 5 个实现（`src/adapters/`）
- 4 个测试全部通过

### 🔲 待开发 (Phase 1)
1. **Click CLI 命令** — `src/cli/` 实现 list/install/uninstall/search/info/sync/agent 等命令
2. **main.py CLI 入口** — 接入 Click
3. **GitHub/URL 安装** — `install_github(url)` 方法
4. **`skh doctor` 健康检查**

### 🔲 待开发 (Phase 2)
5. **CLI `--json` 输出模式** — 供 SwiftUI 调用
6. **SwiftUI 项目** — `src/gui/` 下创建 Xcode 项目
7. **GUI 三栏布局**
8. **文件监控** — FSEvents 监听 central 目录变更

### 🔲 待开发 (Phase 3)
9. **场景管理 (Scenario)**
10. **标签系统**
11. **格式转换引擎**（Skill → Cursor .mdc 等）

## 关键决策

| 决策 | 选择 | 理由 |
|------|------|------|
| 语言 | Python 3.9+ | macOS 自带，零依赖 |
| GUI | SwiftUI 原生 | 你强调的美观 + 原生体验 |
| ORM | 无（直接用 sqlite3） | 拒绝重量级依赖 |
| 同步方式 | symlink（默认）+ copy | 参考 skills-manager |
| 存储位置 | `~/.skill-housekeeper/` | 遵循 macOS 惯例 |
| 包管理 | pipx | 隔离环境 |

## 文件结构

```
skill-housekeeper/
├── docs/
│   ├── research-competitors.md    # 竞品调研
│   ├── agent-formats-research.md  # Agent 格式调研
│   ├── architecture.md            # 架构设计
│   ├── gui-design.md              # GUI 设计文档
│   └── handoff-for-next-agent.md  # 本文件
├── src/
│   ├── __init__.py
│   ├── main.py                    # CLI 入口（骨架）
│   ├── models/
│   │   ├── __init__.py
│   │   ├── database.py            # ✅ SQLite + Schema
│   │   ├── skill.py               # ✅ Skill CRUD
│   │   ├── agent.py               # ✅ Agent 管理
│   │   └── sync.py                # ✅ 同步引擎
│   ├── adapters/
│   │   ├── __init__.py
│   │   ├── base.py                # ✅ 适配器基类
│   │   ├── registry.py            # ✅ 注册表
│   │   ├── codex.py               # ✅
│   │   ├── claude_code.py         # ✅
│   │   ├── cursor.py              # ✅
│   │   ├── copilot.py             # ✅
│   │   └── windsurf.py            # ✅
│   ├── cli/
│   │   └── __init__.py            # 🔲 空壳
│   ├── gui/
│   │   └── __init__.py            # 🔲 SwiftUI 文档
│   └── utils/
│       └── __init__.py            # 🔲 空壳
├── tests/
│   ├── test_database.py           # ✅ 2 tests
│   └── test_skill.py              # ✅ 2 tests
├── data/                          # 🔲 默认数据
├── scripts/                       # 🔲 构建脚本
├── pyproject.toml                 # ✅
├── AGENTS.md                      # ✅ 开发规范
├── README.md                      # ✅
└── .gitignore                     # ✅
```

## 开发建议

### 你的第一步

```bash
cd /Users/foeminakay/PycharmProjects/skill-housekeeper
pip install -e ".[dev]"
pytest  # 运行测试——应该全绿
```

### CLI 开发参考

命令设计见 `docs/architecture.md` "CLI 命令设计" 章节。使用 Click 框架，命令风格参考 npm/pip：

```python
# src/cli/commands.py 大概结构
@click.group()
def cli(): ...

@cli.command()
@click.argument("source")
def install(source): ...

@cli.command()
def list(): ...
```

### GUI 开发参考

1. 先在 CLI 实现 `--json` 输出模式（所有命令支持 `--json` flag）
2. 在 Xcode 创建新的 SwiftUI macOS App 项目，放到 `src/gui/SwiftUI/`
3. 通过 `Process()` 调用 `skh --json <command>` 获取数据
4. 三栏布局：`NavigationSplitView` + `List` + `DetailView`
5. 参考 `docs/gui-design.md` 中的布局图

### macOS GUI 关键注意事项

- **你是完美主义者，UI 是最高优先级。**
- 使用 SF Symbols 做图标
- 原生暗色模式（`@Environment(\.colorScheme)`）
- 窗口透明（`hiddenTitleBar`）+ 模糊效果（`NSVisualEffectView`）
- 列表项 hover 效果（`.onHover`）
- 空状态优雅提示

### 如果想更简单起步

如果觉得 SwiftUI 太重，可以考虑先用 Python 的 `tkinter` 或 `PyQt6` 做原型验证，但**最终必须迁移到 SwiftUI**——你是视觉主义者。

## 不要做的事

- ❌ 不要引入 SQLAlchemy、Django ORM
- ❌ 不要引入 asyncio
- ❌ 不要做 Electron
- ❌ 不要做公共 skill 市场
- ❌ 不要改现有的数据模型（除非必要）
