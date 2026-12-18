"""CLI entrypoint for Solo Agent Ledger."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from .core import (
    LockCollisionError,
    acquire_lock,
    doctor_check,
    init_project,
    read_locks,
    record_handoff,
    release_lock,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="solo-ledger",
        description="Zero-dependency Markdown ledger & lock protocol for multi-window AI coding agents.",
    )
    parser.add_argument("--root", default=".", help="Project root directory (default: current directory).")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize PROJECT_STATUS.md, TEAM_SYNC.md, and AGENTS.ledger.md.")
    p_init.add_argument("--name", help="Project display name (defaults to folder name).")
    p_init.add_argument("--owner", default="phase-1", help="Initial active session name (default: phase-1).")
    p_init.add_argument("--lang", choices=["en", "zh"], default="en", help="Template language (default: en).")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing ledger files.")

    sub.add_parser("status", help="Show active locks and ledger presence.")

    p_lock = sub.add_parser("lock", help="Acquire a task lock before broad edits or deploys.")
    p_lock.add_argument("scope", help="Lock scope identifier (e.g. deploy, frontend, db-migration).")
    p_lock.add_argument("--owner", required=True, help="Session / window name acquiring the lock.")
    p_lock.add_argument("--note", default="", help="Optional description of the work.")
    p_lock.add_argument("--force", action="store_true", help="Take over an existing lock from another owner.")

    p_unlock = sub.add_parser("unlock", help="Release an active task lock.")
    p_unlock.add_argument("scope", help="Lock scope identifier to release.")
    p_unlock.add_argument("--owner", help="Optional owner check before releasing.")
    p_unlock.add_argument("--force", action="store_true", help="Force release even if owned by another session.")

    p_handoff = sub.add_parser("handoff", help="Record a clean session handoff.")
    p_handoff.add_argument("--from", dest="from_session", required=True, help="Outgoing session name.")
    p_handoff.add_argument("--to", dest="to_session", required=True, help="Incoming session name.")
    p_handoff.add_argument("--note", default="", help="Summary of handoff state.")

    sub.add_parser("doctor", help="Check ledger files and flag lingering locks.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()

    try:
        if args.command == "init":
            created = init_project(root, project_name=args.name, owner=args.owner, lang=args.lang, force=args.force)
            if created:
                print(f"Initialized Solo Agent Ledger in {root}:")
                for p in created:
                    print(f"  + {p.name}")
            else:
                print(f"Ledger files already exist in {root} (pass --force to overwrite).")
            return 0

        if args.command == "status":
            locks = read_locks(root)
            print(f"Ledger root : {root}")
            print(f"PROJECT_STATUS.md : {'OK' if (root / 'PROJECT_STATUS.md').exists() else 'MISSING'}")
            print(f"TEAM_SYNC.md      : {'OK' if (root / 'TEAM_SYNC.md').exists() else 'MISSING'}")
            if not locks:
                print("Active locks: none")
            else:
                print("Active locks:")
                for lk in locks:
                    print(f"  - [{lk.scope}] owner={lk.owner} since={lk.acquired_at} ({lk.note or '-'})")
            return 0

        if args.command == "lock":
            entry = acquire_lock(root, scope=args.scope, owner=args.owner, note=args.note, force=args.force)
            print(f"LOCKED [{entry.scope}] by {entry.owner} at {entry.acquired_at}")
            return 0

        if args.command == "unlock":
            removed = release_lock(root, scope=args.scope, owner=args.owner, force=args.force)
            if removed:
                print(f"UNLOCKED [{args.scope}]")
            else:
                print(f"No active lock named '{args.scope}'.")
            return 0

        if args.command == "handoff":
            rec = record_handoff(root, from_session=args.from_session, to_session=args.to_session, note=args.note)
            print(f"HANDOFF recorded: {rec['from_session']} -> {rec['to_session']} ({rec['note']})")
            return 0

        if args.command == "doctor":
            issues = doctor_check(root)
            if not issues:
                print("HEALTHY: ledger files present and zero lingering locks.")
                return 0
            print("WARNINGS:")
            for item in issues:
                print(f"  ! {item}")
            return 1

    except (LockCollisionError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
