# Agent Skill 格式调研

## 主流 Agent 及其 Skill 存放路径

### Codex
- **全局路径**：`~/.codex/skills/<skill-name>/`
- **项目路径**：`<project>/.codex/skills/<skill-name>/`
- **发现路径**：`~/.codex/` 目录存在即认为已安装
- **格式**：`SKILL.md` (YAML frontmatter + Markdown body)
- **元数据**：`agents/openai.yaml`（UI 展示用）

```
skill-name/
├── SKILL.md              # 必需：YAML frontmatter (name, description) + Markdown
├── agents/
│   └── openai.yaml       # 可选：UI 元数据 (display_name, short_description)
├── scripts/              # 可选：可执行脚本
├── references/           # 可选：参考文档
└── assets/               # 可选：模板/图标等
```

### Claude Code
- **全局路径**：`~/.claude/skills/<skill-name>/`
- **项目路径**：`<project>/.claude/skills/<skill-name>/`
- **发现路径**：`~/.claude/` 目录存在即认为已安装
- **格式**：`SKILL.md` (同 Codex 格式)
- **额外**：项目级 `CLAUDE.md` 作为指令文件

### Cursor
- **全局路径**：`~/.cursor/skills/<skill-name>/`
- **项目路径**：`<project>/.cursor/skills/<skill-name>/`
- **发现路径**：`~/.cursor/` 目录存在
- **Skill 格式**：`SKILL.md` (YAML frontmatter + Markdown body)
- **Rule 格式**：`.cursor/rules/*.mdc` (YAML frontmatter + Markdown)

### GitHub Copilot
- **全局路径**：`~/.copilot/skills/`
- **项目路径**：`<project>/.github/copilot-instructions.md`
- **发现路径**：`~/.copilot/` 或 VSCode Copilot 扩展
- **格式**：`SKILL.md` (兼容)

### Windsurf
- **全局路径**：`~/.codeium/windsurf/skills/`
- **项目路径**：`<project>/.windsurf/rules/`
- **发现路径**：`~/.codeium/windsurf/` 目录存在

### 其他 Agent
| Agent | 路径 |
|-------|------|
| Gemini CLI | `~/.gemini/skills/` |
| OpenCode | `~/.config/opencode/skills/` |
| Cline | `~/.agents/skills/` |
| Roo Code | `~/.roo/skills/` |
| Goose | `~/.config/goose/skills/` |
| CodeBuddy | `~/.codebuddy/skills/` |

## 统一格式：SKILL.md

几乎所有主流 agent 都采用相同格式：

```markdown
---
name: skill-name
description: 描述（触发条件写在这里）
---

# 正文

Markdown 格式的指令内容。
```

### 格式差异点

1. **YAML frontmatter**：所有 agent 都支持 `name` + `description`
2. **额外字段**：部分 agent 需要额外字段（如 Cursor 的 `environments`）
3. **文件命名**：主流是 `SKILL.md`，部分兼容 `skill.md`
4. **Rule vs Skill**：Cursor/Windsurf 同时有 rules 概念（`.mdc` 文件），语义不同

## 我们的格式转换策略

- **源格式**：统一以 `SKILL.md` 为源（最广泛兼容）
- **转换目标**：检测到 agent → 自动适配其目录结构
- **非侵入**：只同步不改动内容，通过路径映射实现兼容
