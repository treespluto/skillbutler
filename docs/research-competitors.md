# 竞品调研报告

> 调研日期：2026-07-14

## 概述

市面上已有大量 AI Agent Skill 管理工具，竞争激烈。以下为主要竞品分析。

## 前三名竞品

### 1. xingkongliang/skills-manager ⭐2978
- **技术栈**：Rust (Tauri) + React + TypeScript
- **形态**：macOS/Windows/Linux 桌面应用
- **核心架构**：
  - `ToolAdapter`：静态注册模式，每个 agent 定义 key → skills_dir → detect_dir 映射
  - SQLite 存储（含 AES-256-GCM 敏感字段加密）
  - 内容哈希（SHA-256）用于增量同步判断
  - symlink + copy 双模式同步
  - Linux 专有 copylink（硬链接回退到 copy）
  - 三向合并引擎（merge/）
- **Agent 接入数量**：20+（Cursor, Claude Code, Codex, Copilot, Windsurf, Gemini CLI, Cline, Roo Code, etc.）
- **亮点**：
  - 完整的桌面 GUI
  - scenario（使用场景）和 project 分组管理
  - Git 备份 + GitHub API 集成
  - 自动更新检查
  - 安装进度显示 + 取消
- **弱项**：
  - 依赖 Rust 工具链，构建重
  - 前端复杂度高

### 2. MoizIbnYousaf/Ai-Agent-Skills ⭐1093
- **技术栈**：Node.js CLI
- **形态**：CLI（Ink TUI + 纯文本）
- **核心架构**：
  - `AGENT_PATHS` 静态映射表
  - `skills.json` 作为 skill 索引（版本化）
  - 集合（collections）和工作区（workAreas）概念
  - library context：bundled（内嵌） / workspace（本地）模式
- **亮点**：
  - `npx ai-agent-skills` 一行安装
  - 内嵌 108 个 curated skills
  - 依赖图构建 + 安装顺序解析
  - 上游/本地（house/upstream）分层
  - Catalog 参与模型（curated/adapted/authored）
- **弱项**：
  - 无 GUI
  - 同步逻辑相对简单（只做 copy）
  - Node.js 依赖

### 3. luongnv89/asm (agent-skill-manager) ⭐723
- **技术栈**：Node.js + TypeScript + Ink (React TUI)
- **形态**：交互式 TUI
- **核心架构**：
  - `ProviderConfig`：完全配置化的 agent 定义，支持 global/project 双路径
  - 企业库（library）+ 锁定文件（skill-lock.json）
  - 索引（Minisearch）用于快速搜索
- **亮点**：
  - 安全审计（security-auditor）
  - Skill 健康检查（doctor）
  - 冲突检测 + 统一 diff
  - 导入/导出（manifest 格式）
  - 包管理器（publisher + bundler）
  - 丰富的测试覆盖
- **弱项**：
  - 无 GUI
  - 配置偏复杂
  - 对终端环境要求高

## 其他竞品

| 项目 | Stars | 特点 |
|------|-------|------|
| enulus/OpenPackage | ⭐589 | skills + agents + rules + commands 统一管理 |
| RealZST/HarnessKit | ⭐353 | 超集：skills + MCP + plugins + hooks + config |
| knoxgraeme/skillfish | ⭐293 | 安装/更新/同步 skills 跨 agent |
| cchao123/skills-manager | ⭐139 | 跨 agent 共享 + 部署 |
| zunalabs/skills-manager | ⭐64 | 桌面 GUI |
| mensfeld/craftdesk | ⭐63 | Claude Code 专用包管理器 |
| beautyfree/skiller | ⭐45 | 桌面 app |
| itaywol/adeptability | ⭐7 | CLI，支持 45+ agent |

## 结论

核心功能（多 agent 同步、安装管理、GUI）已被前几名覆盖。我们的差异化：
1. Python 原生（你本地生态）
2. 专注 macOS + 中文场景 + 个人使用
3. 不追求公共市场，追求极致的使用体验
4. UI 优先（你特别强调的）
5. 格式转换引擎（自动兼容多种 skill 格式）
