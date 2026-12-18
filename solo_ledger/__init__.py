"""Solo Agent Ledger: zero-dependency multi-window AI agent memory and lock protocol."""

from .core import (
    LockCollisionError,
    acquire_lock,
    doctor_check,
    init_project,
    read_locks,
    record_handoff,
    release_lock,
)

__all__ = [
    "LockCollisionError",
    "acquire_lock",
    "doctor_check",
    "init_project",
    "read_locks",
    "record_handoff",
    "release_lock",
]
__version__ = "0.1.0"
