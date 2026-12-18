"""Automated tests for Solo Agent Ledger."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from solo_ledger.cli import main as cli_main
from solo_ledger.core import (
    LockCollisionError,
    acquire_lock,
    doctor_check,
    init_project,
    read_locks,
    record_handoff,
    release_lock,
)


class TestSoloAgentLedger(unittest.TestCase):
    def test_init_en_and_zh(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            en_dir = Path(tmp) / "en-proj"
            created_en = init_project(en_dir, project_name="DemoApp", owner="session-a", lang="en")
            self.assertEqual(len(created_en), 4)
            self.assertTrue((en_dir / "PROJECT_STATUS.md").exists())
            self.assertTrue((en_dir / "TEAM_SYNC.md").exists())
            self.assertTrue((en_dir / "AGENTS.ledger.md").exists())

            zh_dir = Path(tmp) / "zh-proj"
            created_zh = init_project(zh_dir, project_name="演示项目", owner="阶段1", lang="zh")
            self.assertEqual(len(created_zh), 4)
            self.assertIn("项目总账本", (zh_dir / "PROJECT_STATUS.md").read_text(encoding="utf-8"))

    def test_lock_collision_and_release_and_handoff(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            init_project(root, project_name="ShopSite", owner="phase-1", lang="en")

            acquire_lock(root, scope="deploy", owner="phase-1", note="Production release")
            locks = read_locks(root)
            self.assertEqual(len(locks), 1)
            self.assertEqual(locks[0].owner, "phase-1")
            self.assertIn("`deploy`", (root / "TEAM_SYNC.md").read_text(encoding="utf-8"))

            # Different owner must fail without --force
            with self.assertRaises(LockCollisionError):
                acquire_lock(root, scope="deploy", owner="phase-2")

            # Doctor flags active lock
            issues = doctor_check(root)
            self.assertEqual(len(issues), 1)

            # Owner check on unlock
            with self.assertRaises(LockCollisionError):
                release_lock(root, scope="deploy", owner="phase-2")

            self.assertTrue(release_lock(root, scope="deploy", owner="phase-1"))
            self.assertEqual(doctor_check(root), [])

            # Handoff updates TEAM_SYNC.md
            record_handoff(root, from_session="phase-1", to_session="phase-2", note="Phase 1 shipped")
            sync_text = (root / "TEAM_SYNC.md").read_text(encoding="utf-8")
            self.assertIn("`phase-1` -> `phase-2`", sync_text)

    def test_cli_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(cli_main(["--root", tmp, "init", "--name", "CLIProj", "--lang", "en"]), 0)
            self.assertEqual(cli_main(["--root", tmp, "lock", "frontend", "--owner", "win-1", "--note", "UI pass"]), 0)
            self.assertEqual(cli_main(["--root", tmp, "lock", "frontend", "--owner", "win-2"]), 2)
            self.assertEqual(cli_main(["--root", tmp, "doctor"]), 1)
            self.assertEqual(cli_main(["--root", tmp, "unlock", "frontend", "--owner", "win-1"]), 0)
            self.assertEqual(cli_main(["--root", tmp, "handoff", "--from", "win-1", "--to", "win-2", "--note", "Clean handoff"]), 0)
            self.assertEqual(cli_main(["--root", tmp, "doctor"]), 0)


if __name__ == "__main__":
    unittest.main()
