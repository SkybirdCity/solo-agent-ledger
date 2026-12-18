"""Core file operations for Solo Agent Ledger (zero external dependencies)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from typing import Any

from .templates import render_agents_snippet, render_project_status, render_team_sync

LOCKS_START = "<!-- LOCKS:START -->"
LOCKS_END = "<!-- LOCKS:END -->"
HANDOFFS_START = "<!-- HANDOFFS:START -->"
HANDOFFS_END = "<!-- HANDOFFS:END -->"
STATE_FILENAME = ".solo-ledger.json"


class LockCollisionError(RuntimeError):
    """Raised when attempting to acquire a lock already held by another session."""


@dataclass
class LockEntry:
    scope: str
    owner: str
    acquired_at: str
    note: str = ""


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def _safe_scope(scope: str) -> str:
    cleaned = scope.strip()
    if not cleaned or not re.fullmatch(r"[A-Za-z0-9._:/-]{1,80}", cleaned):
        raise ValueError(f"Invalid lock scope '{scope}'. Use letters, digits, '.', '_', '-', '/', or ':'.")
    return cleaned


def _state_path(root: Path) -> Path:
    return root / STATE_FILENAME


def _load_state(root: Path) -> dict[str, Any]:
    sp = _state_path(root)
    if not sp.exists():
        return {"locks": {}, "handoffs": []}
    return json.loads(sp.read_text(encoding="utf-8"))


def _save_state(root: Path, state: dict[str, Any]) -> None:
    sp = _state_path(root)
    tmp = root / f"{STATE_FILENAME}.tmp"
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(sp)


def _replace_block(text: str, start_marker: str, end_marker: str, body: str) -> str:
    if start_marker not in text or end_marker not in text:
        return text
    pre, rest = text.split(start_marker, 1)
    _, post = rest.split(end_marker, 1)
    return f"{pre}{start_marker}\n{body}\n{end_marker}{post}"


def _sync_markdown_board(root: Path, state: dict[str, Any]) -> None:
    sync_file = root / "TEAM_SYNC.md"
    if not sync_file.exists():
        return
    text = sync_file.read_text(encoding="utf-8")
    is_zh = "多窗口互通板" in text

    locks: dict[str, dict[str, str]] = state.get("locks", {})
    if is_zh:
        lock_lines = ["| 锁范围 (`scope`) | 持有者 (`owner`) | 登记时间 | 说明 |", "| :--- | :--- | :--- | :--- |"]
        if not locks:
            lock_lines.append("| _(当前无活跃锁)_ | - | - | - |")
        else:
            for scope, meta in sorted(locks.items()):
                lock_lines.append(
                    f"| `{scope}` | `{meta['owner']}` | {meta['acquired_at']} | {meta.get('note') or '-'} |"
                )
    else:
        lock_lines = ["| Scope | Owner | Acquired | Note |", "| :--- | :--- | :--- | :--- |"]
        if not locks:
            lock_lines.append("| _(no active locks)_ | - | - | - |")
        else:
            for scope, meta in sorted(locks.items()):
                lock_lines.append(
                    f"| `{scope}` | `{meta['owner']}` | {meta['acquired_at']} | {meta.get('note') or '-'} |"
                )

    text = _replace_block(text, LOCKS_START, LOCKS_END, "\n".join(lock_lines))

    handoffs: list[dict[str, str]] = state.get("handoffs", [])
    if handoffs:
        handoff_lines = [
            f"- `{h['timestamp']}` | `{h['from_session']}` -> `{h['to_session']}` | {h.get('note') or 'Handoff completed'}"
            for h in handoffs[-20:]
        ]
        text = _replace_block(text, HANDOFFS_START, HANDOFFS_END, "\n".join(handoff_lines))

    sync_file.write_text(text, encoding="utf-8")


def init_project(
    root: str | Path,
    project_name: str | None = None,
    owner: str = "phase-1",
    lang: str = "en",
    force: bool = False,
) -> list[Path]:
    """Initialize PROJECT_STATUS.md, TEAM_SYNC.md, and AGENTS.ledger.md in target directory."""
    target = Path(root).resolve()
    target.mkdir(parents=True, exist_ok=True)
    name = project_name or target.name

    created: list[Path] = []
    files = {
        target / "PROJECT_STATUS.md": render_project_status(name, lang=lang),
        target / "TEAM_SYNC.md": render_team_sync(name, owner=owner, lang=lang),
        target / "AGENTS.ledger.md": render_agents_snippet(lang=lang),
    }

    for path, content in files.items():
        if path.exists() and not force:
            continue
        path.write_text(content, encoding="utf-8")
        created.append(path)

    sp = _state_path(target)
    if not sp.exists() or force:
        state = {
            "project_name": name,
            "active_owner": owner,
            "locks": {},
            "handoffs": [
                {
                    "timestamp": _now_iso(),
                    "from_session": "init",
                    "to_session": owner,
                    "note": "Initialized ledger" if lang == "en" else "初始化多窗口互通板",
                }
            ],
        }
        _save_state(target, state)
        created.append(sp)

    return created


def read_locks(root: str | Path) -> list[LockEntry]:
    state = _load_state(Path(root).resolve())
    return [
        LockEntry(
            scope=scope,
            owner=meta["owner"],
            acquired_at=meta["acquired_at"],
            note=meta.get("note", ""),
        )
        for scope, meta in sorted(state.get("locks", {}).items())
    ]


def acquire_lock(
    root: str | Path,
    scope: str,
    owner: str,
    note: str = "",
    force: bool = False,
) -> LockEntry:
    """Acquire an explicit scope lock; fail if held by a different owner unless force=True."""
    target = Path(root).resolve()
    clean_scope = _safe_scope(scope)
    state = _load_state(target)
    locks: dict[str, dict[str, str]] = state.setdefault("locks", {})

    existing = locks.get(clean_scope)
    if existing and existing["owner"] != owner and not force:
        raise LockCollisionError(
            f"Lock '{clean_scope}' is currently held by '{existing['owner']}' "
            f"(since {existing['acquired_at']}). Release it first or pass --force."
        )

    entry = LockEntry(scope=clean_scope, owner=owner.strip(), acquired_at=_now_iso(), note=note.strip())
    locks[clean_scope] = {
        "owner": entry.owner,
        "acquired_at": entry.acquired_at,
        "note": entry.note,
    }
    _save_state(target, state)
    _sync_markdown_board(target, state)
    return entry


def release_lock(root: str | Path, scope: str, owner: str | None = None, force: bool = False) -> bool:
    """Release an active lock. Returns True if removed, False if not present."""
    target = Path(root).resolve()
    clean_scope = _safe_scope(scope)
    state = _load_state(target)
    locks: dict[str, dict[str, str]] = state.setdefault("locks", {})

    existing = locks.get(clean_scope)
    if not existing:
        return False
    if owner and existing["owner"] != owner and not force:
        raise LockCollisionError(
            f"Lock '{clean_scope}' is owned by '{existing['owner']}', not '{owner}'. Pass --force to override."
        )

    del locks[clean_scope]
    _save_state(target, state)
    _sync_markdown_board(target, state)
    return True


def record_handoff(
    root: str | Path,
    from_session: str,
    to_session: str,
    note: str = "",
) -> dict[str, str]:
    """Record a clean session handoff into TEAM_SYNC.md and .solo-ledger.json."""
    target = Path(root).resolve()
    state = _load_state(target)
    record = {
        "timestamp": _now_iso(),
        "from_session": from_session.strip(),
        "to_session": to_session.strip(),
        "note": note.strip() or "Primary duty transferred",
    }
    state.setdefault("handoffs", []).append(record)
    state["active_owner"] = to_session.strip()
    _save_state(target, state)
    _sync_markdown_board(target, state)
    return record


def doctor_check(root: str | Path) -> list[str]:
    """Audit ledger hygiene and return a list of warnings (empty list means healthy)."""
    target = Path(root).resolve()
    issues: list[str] = []
    for filename in ("PROJECT_STATUS.md", "TEAM_SYNC.md"):
        if not (target / filename).exists():
            issues.append(f"Missing required ledger file: {filename}")

    state = _load_state(target)
    for scope, meta in state.get("locks", {}).items():
        issues.append(f"Active lock still held: '{scope}' by '{meta['owner']}' since {meta['acquired_at']}")

    return issues
