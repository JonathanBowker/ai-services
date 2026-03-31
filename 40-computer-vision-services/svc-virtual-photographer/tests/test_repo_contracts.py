"""Repo contract tests for svc-virtual-photographer.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.
"""

from __future__ import annotations

import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


class RepoContractTests(unittest.TestCase):
    """Check the governed scaffold exists."""

    def test_expected_paths_exist(self) -> None:
        expected_paths = [
            REPO_ROOT / "README.md",
            REPO_ROOT / "AGENTS.md",
            REPO_ROOT / "compliance.latest.json",
            REPO_ROOT / ".gitignore",
            REPO_ROOT / ".env.example",
            REPO_ROOT / "requirements.txt",
            REPO_ROOT / "docs" / "README.md",
            REPO_ROOT / "docs" / "implementation-flow.md",
            REPO_ROOT / "examples" / "briefs" / "sample_editorial_shoot.yaml",
            REPO_ROOT / "schemas" / "shoot-brief.schema.json",
            REPO_ROOT / "scripts" / "run_virtual_photographer.py",
            REPO_ROOT / "service" / "workflows" / "orchestrator.py",
            REPO_ROOT / "runs" / "checkpoints",
            REPO_ROOT / "runs" / "logs",
            REPO_ROOT / "runs" / "manifests",
            REPO_ROOT / "runs" / "outputs",
            REPO_ROOT / "tests",
        ]
        missing = [str(path.relative_to(REPO_ROOT)) for path in expected_paths if not path.exists()]
        self.assertEqual([], missing, msg=f"Missing governed paths: {missing}")


if __name__ == "__main__":
    unittest.main()
