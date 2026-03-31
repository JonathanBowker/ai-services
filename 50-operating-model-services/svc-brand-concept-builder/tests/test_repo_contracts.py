"""Repo-governance contract tests for svc-brand-concept-builder.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Verify that the brand concept service scaffold matches the workspace
    governance baseline for a specification-first service repo.

Inputs:
    None. The tests inspect the repo layout and compliance artifacts on disk.

Outputs:
    Standard unittest results.

Side effects:
    None.

Runtime assumptions:
    Run from anywhere with Python 3. The test resolves paths relative to this
    file.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


class RepoContractTests(unittest.TestCase):
    """Validate the governed scaffold and compliance record."""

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
            REPO_ROOT / ".agents" / "skills",
            REPO_ROOT / "examples" / "briefs" / "sample_brand_brief.json",
            REPO_ROOT / "examples" / "briefs" / "mdh_brand_brief.yaml",
            REPO_ROOT / "config",
            REPO_ROOT / "config" / "defaults.json",
            REPO_ROOT / "schemas" / "brief.schema.json",
            REPO_ROOT / "scripts",
            REPO_ROOT / "scripts" / "run_brand_concept_builder.py",
            REPO_ROOT / "service" / "models" / "brief.py",
            REPO_ROOT / "service" / "core" / "strategist.py",
            REPO_ROOT / "service" / "core" / "creative.py",
            REPO_ROOT / "service" / "core" / "documenter.py",
            REPO_ROOT / "service" / "workflows" / "orchestrator.py",
            REPO_ROOT / "service" / "prompts" / "orchestrator.md",
            REPO_ROOT / "service" / "prompts" / "strategist.md",
            REPO_ROOT / "service" / "prompts" / "creative_director.md",
            REPO_ROOT / "service" / "prompts" / "documenter.md",
            REPO_ROOT / "runs" / "checkpoints",
            REPO_ROOT / "runs" / "logs",
            REPO_ROOT / "runs" / "manifests",
            REPO_ROOT / "runs" / "outputs",
            REPO_ROOT / "tests",
        ]
        missing = [str(path.relative_to(REPO_ROOT)) for path in expected_paths if not path.exists()]
        self.assertEqual(missing, [], f"Missing governed paths: {missing}")

    def test_compliance_mirror_matches_canonical_latest(self) -> None:
        root_mirror = json.loads((REPO_ROOT / "compliance.latest.json").read_text())
        canonical_latest = json.loads(
            (REPO_ROOT / "runs" / "manifests" / "compliance.latest.json").read_text()
        )
        self.assertEqual(root_mirror, canonical_latest)
        self.assertEqual(root_mirror["repo_name"], "svc-brand-concept-builder")
        self.assertIn("overall_status", root_mirror)
        self.assertIn(root_mirror["overall_status"], {"compliant", "non_compliant"})
        self.assertIn("checks_performed", root_mirror)


if __name__ == "__main__":
    unittest.main()
