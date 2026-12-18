"""Clean EN and ZH Markdown templates for PROJECT_STATUS.md, TEAM_SYNC.md, and AGENTS.md rules."""

from __future__ import annotations

from datetime import datetime, timezone


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def render_project_status(project_name: str, lang: str = "en") -> str:
    ts = _now_iso()
    if lang == "zh":
        return f"""# {project_name} · 项目总账本 (`PROJECT_STATUS.md`)

> **最后更新**：{ts}（初始化项目总账本）
> **规则**：任何新窗口开工前先读本文件；每完成一个关键里程碑，使用**增量编辑**补充状态，严禁整文件覆盖。

---

## 一、当前线上 / 生产基线

- **核心状态**：🟡 初始化中
- **部署与验收口令**：`（填写构建、测试与发版命令）`
- **已锁定资产与红线**：`（填写不可随意修改的域名、接口、品牌口径或目录）`

---

## 二、近期已完成里程碑

- `{ts}`：完成项目双账本初始化（`PROJECT_STATUS.md` + `TEAM_SYNC.md`）。

---

## 三、下一步待办（按优先级）

1. 补充当前线上基线与核心验证命令；
2. 明确本阶段首要交付目标。
"""
    return f"""# {project_name} — Project Ledger (`PROJECT_STATUS.md`)

> **Last updated**: {ts} (initialized)
> **Rule**: Every new agent session reads this file before making changes. Append milestones incrementally — never overwrite history.

---

## 1. Current Production Baseline

- **Status**: Initializing
- **Build / Verify / Deploy**: `(add exact commands here)`
- **Locked Decisions & Invariants**: `(add domains, contracts, or non-negotiable rules)`

---

## 2. Recent Milestones

- `{ts}`: Initialized `PROJECT_STATUS.md` and `TEAM_SYNC.md`.

---

## 3. Next Up (Prioritized)

1. Fill in current production baseline and verification commands.
2. Define the primary deliverable for the current phase.
"""


def render_team_sync(project_name: str, owner: str = "phase-1", lang: str = "en") -> str:
    ts = _now_iso()
    if lang == "zh":
        return f"""# {project_name} · 多窗口互通板 (`TEAM_SYNC.md`)

> **用途**：记录当前主力执勤窗口、任务锁与跨窗口交接清单，防止并行 AI 窗口互相覆盖代码或并发部署撞车。

---

## 一、当前窗口与执勤状态

| 窗口名称 | 状态 | 更新时间 | 备注 |
| :--- | :--- | :--- | :--- |
| `{owner}` | ACTIVE | {ts} | 当前主力执勤窗口 |

---

## 二、任务锁登记（防撞车 · 请通过 `solo-ledger lock/unlock` 维护）

<!-- LOCKS:START -->
| 锁范围 (`scope`) | 持有者 (`owner`) | 登记时间 | 说明 |
| :--- | :--- | :--- | :--- |
| _(当前无活跃锁)_ | - | - | - |
<!-- LOCKS:END -->

---

## 三、阶段交接记录

<!-- HANDOFFS:START -->
- `{ts}` | `init` -> `{owner}` | 初始化多窗口互通板
<!-- HANDOFFS:END -->
"""
    return f"""# {project_name} — Multi-Window Sync Board (`TEAM_SYNC.md`)

> **Purpose**: Track active agent sessions, explicit task locks, and phase handoffs so parallel windows never overwrite each other's work.

---

## 1. Active Sessions

| Session | State | Updated | Notes |
| :--- | :--- | :--- | :--- |
| `{owner}` | ACTIVE | {ts} | Primary active session |

---

## 2. Task Locks (Managed via `solo-ledger lock/unlock`)

<!-- LOCKS:START -->
| Scope | Owner | Acquired | Note |
| :--- | :--- | :--- | :--- |
| _(no active locks)_ | - | - | - |
<!-- LOCKS:END -->

---

## 3. Handoff Log

<!-- HANDOFFS:START -->
- `{ts}` | `init` -> `{owner}` | Initialized multi-window sync board
<!-- HANDOFFS:END -->
"""


def render_agents_snippet(lang: str = "en") -> str:
    if lang == "zh":
        return """## 多窗口零割裂协同规则（Solo Agent Ledger）

1. **进项目先看账本**：每次开启新会话或上下文压缩后，第一时间读取根目录的 `PROJECT_STATUS.md` 与 `TEAM_SYNC.md`。
2. **高风险写操作先拿锁**：执行批量修改、数据库迁移或公网部署前，先运行 `solo-ledger lock <scope> --owner <window>` 登记锁，完成后立刻 `unlock`。
3. **干完大事自动增量落盘**：完成关键交付或状态变更后，立刻增量更新 `PROJECT_STATUS.md`（严禁整文件覆盖）。
4. **上下文变重果断换窗接班**：不要在卡顿的超长会话里死扛；开启新窗口后运行 `solo-ledger handoff --from <old> --to <new> --note "..."` 完成无缝交接。
"""
    return """## Multi-Window Agent Protocol (Solo Agent Ledger)

1. **Read Ledgers First**: At the start of every session or after context compaction, read `PROJECT_STATUS.md` and `TEAM_SYNC.md` before editing files.
2. **Lock Before Broad Writes or Deploys**: Acquire a lock with `solo-ledger lock <scope> --owner <session>` before refactors, batch edits, or production deploys; release it immediately afterward.
3. **Update Incrementally**: After every milestone, append concise updates to `PROJECT_STATUS.md` using targeted edits — never overwrite other sessions' entries.
4. **Handoff Early**: When a conversation grows heavy or slow, open a fresh window and record `solo-ledger handoff --from <old> --to <new> --note "..."` instead of fighting stale context.
"""
