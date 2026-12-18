# Solo Agent Ledger

**Zero-dependency Markdown ledger & lock protocol to stop multi-window AI coding agents from losing context or stepping on each other.**

English | [简体中文](README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](pyproject.toml)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-2ea44f.svg)](#)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-orange.svg)](SKILL.md)

---

## Why This Exists

Run AI coding agents (Antigravity, Claude Code, Codex, Cursor) on real projects for two weeks and you always hit the same three walls:

- **Context bloat**: Long chats get slow, forget earlier constraints, or time out.
- **Amnesia on fresh windows**: Opening a new chat forces you to re-explain production rules and current progress by hand.
- **Parallel collisions**: Running two windows in the same repo leads to overwritten files or concurrent deploys.

You don't need a vector database, a daemon, or a complex orchestration framework to fix this. Managing AI agents works just like managing a real team: **put two plain Markdown ledgers in your repo root and enforce explicit locks.**

```text
your-project/
├── PROJECT_STATUS.md    # Source of truth: live baseline, invariants, milestones, next steps
├── TEAM_SYNC.md         # Active session table, task locks, and phase handoff history
├── AGENTS.ledger.md     # Drop-in rule block for AGENTS.md / CLAUDE.md / .cursorrules
└── .solo-ledger.json    # Atomic local state backing CLI lock collision checks
```

---

## Quick Start

Zero third-party packages — pure Python 3.9+ standard library.

```bash
git clone https://github.com/SkybirdCity/solo-agent-ledger.git
cd solo-agent-ledger
pip install -e .
```

### Initialize Any Project (English or Chinese Templates)

```bash
# English templates
solo-ledger --root /path/to/your-project init --name "MyProject" --owner phase-1 --lang en

# Chinese templates
solo-ledger --root /path/to/your-project init --name "我的项目" --owner 阶段1 --lang zh
```

Then copy the 4-line rule block from `AGENTS.ledger.md` into your `AGENTS.md` or `CLAUDE.md`.

### Prevent Collisions & Record Handoffs

```bash
# 1. Acquire a lock before refactoring or deploying (blocks other windows!)
solo-ledger lock deploy --owner phase-1 --note "Production release"

# 2. Check status from any other window
solo-ledger status

# 3. Release lock when done
solo-ledger unlock deploy --owner phase-1

# 4. Transfer cleanly to a fresh window when context gets heavy
solo-ledger handoff --from phase-1 --to phase-2 --note "v1.0 live; ready for v1.1"

# 5. Audit ledger health (flags missing files or forgotten locks)
solo-ledger doctor
```

Every `lock`, `unlock`, and `handoff` atomically updates both `.solo-ledger.json` and the human-readable tables inside `TEAM_SYNC.md`.

---

## Use as an Agent Skill

Drop [SKILL.md](SKILL.md) into your skills folder (Antigravity, Claude Code, Codex) so every new session automatically reads the ledgers first, locks before deploys, and hands off cleanly.

---

## Run Tests

```bash
python3 -m unittest discover -s tests -v
```

---

## License

MIT License © [Skybird City](https://skybirdcity.com)
