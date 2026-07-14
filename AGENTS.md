# AGENTS.md — skill-housekeeper 开发规范

## 项目定位

skill-housekeeper：macOS 本地 AI Agent Skill 统一管理器。
- **Python CLI** + **原生 macOS SwiftUI GUI**
- 自动检测本地 AI Agent → 统一管理 Skill → 按需同步

## 技术栈

| 层 | 技术 | 版本要求 |
|----|------|----------|
| 语言 | Python | 3.9+ (macOS 自带) |
| 存储 | SQLite | 内置 sqlite3 |
| CLI 框架 | Click | 最简依赖 |
| GUI | SwiftUI (原生) | macOS 14+ |
| 测试 | pytest | 开发依赖 |
| 包管理 | pipx | 推荐安装方式 |

## 代码结构

```
skill-housekeeper/
├── docs/                 # 所有文档
├── src/
│   ├── __init__.py
│   ├── models/           # 数据模型 (SQLAlchemy 风格)
│   ├── cli/              # Click CLI 命令
│   ├── adapters/         # Agent 适配器
│   ├── gui/              # SwiftUI 项目（独立 Xcode 项目）
│   ├── utils/            # 工具函数
│   └── main.py           # CLI 入口
├── tests/                # pytest 测试
├── data/                 # 默认数据
├── scripts/              # 构建/部署脚本
├── pyproject.toml        # 项目配置
└── AGENTS.md             # 本文件
```

## 核心原则

1. **零运行时依赖**：CLI 只依赖 Python 标准库 + Click（可选）
2. **YAGNI**：只写需要的，不写"可能用到"的
3. **TDD**：先写测试再写代码
4. **macOS 优先**：利用 macOS 特性（symlink、FSEvents、Keychain）
5. **中文注释 + 英文代码**：标识符用英文，注释用中文

## 格式约定

- 所有 skill 源格式：`SKILL.md` (YAML frontmatter)
- Skill 名称：kebab-case
- Python 代码：black 格式化，ruff lint
- 提交信息：中文

## 开发阶段

### Phase 1：数据模型 + CLI 核心
- [ ] SQLite 数据库初始化
- [ ] 数据模型 CRUD
- [ ] CLI 命令：list, install, uninstall, search, info

### Phase 2：Agent 检测 + 同步
- [ ] Agent 自动检测
- [ ] 适配器注册表
- [ ] symlink/copy 同步引擎
- [ ] CLI 命令：agent, sync, doctor

### Phase 3：GUI
- [ ] SwiftUI 项目创建
- [ ] Python CLI 桥接
- [ ] 三栏布局
- [ ] 暗色模式

### Phase 4：高级功能
- [ ] 场景管理
- [ ] 标签系统
- [ ] 自动更新
- [ ] 导入/导出

## 禁止事项

- ❌ 不引入 SQLAlchemy/Django ORM（太重）
- ❌ 不引入 Electron（GUI 只用 SwiftUI）
- ❌ 不引入 asyncio（CLI 不需要异步）
- ❌ 不做公共 skill 市场（专注个人使用）
