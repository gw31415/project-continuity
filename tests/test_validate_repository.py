from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "validate_repository.py"
SPEC = importlib.util.spec_from_file_location("validate_repository", SCRIPT)
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


class ValidateRepositoryTests(unittest.TestCase):
    def test_repository_is_valid(self) -> None:
        self.assertEqual([], validator.validate_plugin(ROOT))

    def test_minimal_generated_project_is_valid(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "AGENTS.md").write_text(
                "# AGENTS.md\n\n## Scope\n\nAll files.\n\n## Commands\n\nTest.\n\n## Completion gates\n\nPass.\n",
                encoding="utf-8",
            )
            (root / "DESIGN.md").write_text(
                "# Design\n\n## Purpose\n\nValue.\n\n## Goals\n\nGoal.\n\n## Non-goals\n\nNone.\n\n## System overview\n\nOne component.\n",
                encoding="utf-8",
            )
            (root / "PLANS.md").write_text(
                "# Work\n\n## Purpose / Big Picture\n\nValue.\n\n## Current State\n\nBaseline.\n\n## Progress\n\n- [ ] Work.\n\n## Remaining Milestones\n\nOne.\n\n## Validation and Acceptance\n\nObserve.\n\n## Idempotence and Recovery\n\nRetry.\n",
                encoding="utf-8",
            )
            self.assertEqual([], validator.validate_project(root))

    def test_unresolved_marker_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for source in ("AGENTS.md", "DESIGN.md", "PLANS.md"):
                (root / source).write_text(
                    (ROOT / "assets" / "templates" / source).read_text(encoding="utf-8"),
                    encoding="utf-8",
                )
            errors = validator.validate_project(root)
            self.assertTrue(any("unresolved template marker" in error for error in errors))

    def test_missing_plan_section_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "AGENTS.md").write_text(
                "# AGENTS.md\n## Scope\nAll.\n## Commands\nTest.\n## Completion\nPass.\n",
                encoding="utf-8",
            )
            (root / "DESIGN.md").write_text(
                "## Purpose\nValue.\n## Goals\nGoal.\n## Non-goals\nNone.\n## System overview\nSystem.\n",
                encoding="utf-8",
            )
            (root / "PLANS.md").write_text("# Work\n", encoding="utf-8")
            errors = validator.validate_project(root)
            self.assertTrue(any("Validation and Acceptance" in error for error in errors))

    def test_completed_only_active_plan_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "AGENTS.md").write_text(
                "# AGENTS.md\n## Scope\nAll.\n## Commands\nTest.\n## Completion\nPass.\n",
                encoding="utf-8",
            )
            (root / "DESIGN.md").write_text(
                "## Purpose\nValue.\n## Goals\nGoal.\n## Non-goals\nNone.\n## System overview\nSystem.\n",
                encoding="utf-8",
            )
            (root / "PLANS.md").write_text(
                "# Work\n"
                "## Purpose / Big Picture\nValue.\n"
                "## Current State\nDone.\n"
                "## Progress\n- [x] Completed.\n"
                "## Remaining Milestones\nNone.\n"
                "## Validation and Acceptance\nPassed.\n"
                "## Idempotence and Recovery\nNothing to resume.\n",
                encoding="utf-8",
            )
            errors = validator.validate_project(root)
            self.assertTrue(any("at least one unchecked progress item" in error for error in errors))
            self.assertTrue(any("completed progress belongs" in error for error in errors))

    def test_archived_project_without_active_plan_is_valid(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "AGENTS.md").write_text(
                "# AGENTS.md\n## Scope\nAll.\n## Commands\nTest.\n## Completion\nPass.\n",
                encoding="utf-8",
            )
            (root / "DESIGN.md").write_text(
                "## Purpose\nValue.\n## Goals\nGoal.\n## Non-goals\nNone.\n## System overview\nSystem.\n",
                encoding="utf-8",
            )
            self.assertEqual([], validator.validate_project(root))

    def test_progress_checkboxes_are_scoped_and_allow_bullets(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "AGENTS.md").write_text(
                "# AGENTS.md\n## Scope\nAll.\n## Commands\nTest.\n## Completion\nPass.\n",
                encoding="utf-8",
            )
            (root / "DESIGN.md").write_text(
                "## Purpose\nValue.\n## Goals\nGoal.\n## Non-goals\nNone.\n## System overview\nSystem.\n",
                encoding="utf-8",
            )
            (root / "PLANS.md").write_text(
                "# Work\n"
                "## Purpose / Big Picture\nValue.\n"
                "## Current State\n- [x] This is a historical fact, not progress.\n"
                "## Progress\n  * [ ] Remaining.\n"
                "## Remaining Milestones\nOne.\n"
                "## Validation and Acceptance\nObserve.\n"
                "## Idempotence and Recovery\nRetry.\n",
                encoding="utf-8",
            )
            self.assertEqual([], validator.validate_project(root))


if __name__ == "__main__":
    unittest.main()
