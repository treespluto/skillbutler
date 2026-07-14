# 🧹 SkillButler

> Your personal skill butler for macOS AI agents — install once, sync everywhere.

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![macOS](https://img.shields.io/badge/macOS-14+-brightgreen.svg)](https://www.apple.com/macos/)
[![Swift](https://img.shields.io/badge/Swift-6.0-FA7343.svg)](https://swift.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

SkillButler manages AI agent skills across your macOS system — a single source of truth for all your Codex, Cursor, Claude Code, and other AI agent skills.

## ✨ Features

- 🏠 **Central Repository** — all skills live in `~/.skillbutler/central/`
- 🔗 **Smart Sync** — symlink (default) or copy to any agent
- 🤖 **Auto Detection** — finds Codex, Cursor, Claude Code, Copilot, Windsurf, and more
- 🖥 **Native GUI** — beautiful macOS SwiftUI app with three-column layout
- 🔍 **Full-Text Search** — FTS5-powered instant search
- 📦 **GitHub Install** — `skh install user/repo` to install skills from GitHub
- 🩺 **Health Check** — `skh doctor` to verify everything is set up right

## 📸 GUI

![GUI](docs/screenshot.png)

*Three-column layout: sidebar navigation, skill list, detail panel. Drag-and-drop to install.*

## 🚀 Quick Start

```bash
# Install
pip install -e .

# Initialize (auto-runs on first command)
skh doctor

# Install a skill from local disk
skh install ~/.codex/skills/tdd

# Or from GitHub
skh install user/repo

# List installed skills
skh list

# See what agents are available
skh agent list
```

## 🖥 GUI

```bash
cd src/gui/SkillButler
swift build
open .build/debug/SkillButler
```

## 📋 Commands

| Command | Description |
|---------|-------------|
| `skh list` | List all installed skills |
| `skh search <kw>` | Full-text search |
| `skh info <name>` | View skill details + sync status |
| `skh install <path\|user/repo>` | Install from local path or GitHub |
| `skh uninstall <name>` | Uninstall a skill |
| `skh sync --skill <name>` | Sync a skill to detected agents |
| `skh unsync <name>` | Remove sync links |
| `skh agent list` | List detected AI agents |
| `skh doctor` | Health check |

All commands support `--json` for scripting and GUI integration.

## 🏗 Architecture

```
~/.skillbutler/
├── central/           # Source of truth — all skills stored here
│   ├── tdd/
│   └── diagnosing-bugs/
├── skillbutler.db     # SQLite database
└── ...

Agent directories use symlinks back to central:
  ~/.codex/skills/tdd → ~/.skillbutler/central/tdd
```

See [docs/architecture.md](docs/architecture.md) for full details.

## 🤝 Supported Agents

| Agent | Key | Detection |
|-------|-----|-----------|
| Codex | `codex` | `~/.codex` |
| Claude Code | `claude_code` | `~/.claude` |
| Cursor | `cursor` | `~/.cursor` |
| GitHub Copilot | `copilot` | `~/.copilot` |
| Windsurf | `windsurf` | `~/.codeium/windsurf` |
| Gemini CLI | `gemini_cli` | `~/.gemini` |
| CodeBuddy | `codebuddy` | `~/.codebuddy` |
| OpenCode | `opencode` | `~/.config/opencode` |
| Roo Code | `roo_code` | `~/.roo` |
| Cline | `cline` | `~/.cline` |

## 🧪 Development

```bash
# Run tests
pytest

# With coverage
pytest --cov=src

# Format
black src tests
ruff check src tests
```

## 📄 License

MIT — see [LICENSE](LICENSE) for details.
