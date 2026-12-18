---
name: solo-agent-ledger
description: >-
  Lightweight two-file Markdown ledger and lock protocol (PROJECT_STATUS.md +
  TEAM_SYNC.md) that keeps multi-window AI coding agents synchronized across
  long projects without vector DBs, heavy frameworks, or context loss.
---

# Solo Agent Ledger Skill

Follow this protocol whenever working on a multi-phase or multi-window repository alongside other AI coding sessions (Antigravity, Claude Code, Codex, Cursor).

## 1. Read Before Acting
At the start of any session (or right after context compaction):
- Read `PROJECT_STATUS.md` to sync production baselines, locked decisions, and next priorities.
- Read `TEAM_SYNC.md` (or run `solo-ledger status`) to check which session is primary and whether any task locks are active.

## 2. Lock Before Broad Edits or Deploys
Before running batch edits, schema migrations, or production deploys:
```bash
solo-ledger lock deploy --owner phase-2 --note "Deploy v1.2"
```
Release immediately once finished:
```bash
solo-ledger unlock deploy --owner phase-2
```
Never bypass a lock held by another active session without explicit user approval.

## 3. Incremental Updates Only
After completing a milestone, update `PROJECT_STATUS.md` with targeted incremental edits. Never rewrite the entire file from memory and erase another session's records.

## 4. Clean Session Handoff
When a conversation gets heavy or slow, do not fight stale context. Open a fresh window and record the transfer:
```bash
solo-ledger handoff --from phase-2 --to phase-3 --note "All tests passing; ready for feature B"
```
