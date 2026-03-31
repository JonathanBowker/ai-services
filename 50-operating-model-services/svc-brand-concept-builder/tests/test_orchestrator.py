"""Workflow tests for the first working brand concept implementation.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Verify that the deterministic orchestrator can run the sample brief end to end.

Inputs:
    The sample brief bundled in `examples/briefs/`.

Outputs:
    Standard unittest results.

Side effects:
    Writes temporary runtime artifacts beneath a temporary directory.

Runtime assumptions:
    Python 3 standard library only.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.workflows.orchestrator import BrandConceptOrchestrator


class OrchestratorTests(unittest.TestCase):
    """Validate the runnable concept workflow."""

    def _run_brief(self, relative_brief_path: str, expected_project_name: str) -> None:
        brief_path = REPO_ROOT / relative_brief_path

        with tempfile.TemporaryDirectory() as tmp_dir:
            artifact_root = Path(tmp_dir)
            orchestrator = BrandConceptOrchestrator(
                repo_root=REPO_ROOT,
                artifact_root=artifact_root,
            )
            result = orchestrator.run(brief_path=brief_path, run_id="test-run")

            manifest = json.loads(Path(result["manifest_path"]).read_text(encoding="utf-8"))
            package = json.loads(Path(result["package_json"]).read_text(encoding="utf-8"))
            markdown = Path(result["package_markdown"]).read_text(encoding="utf-8")

        self.assertEqual(manifest["run_id"], "test-run")
        self.assertEqual(package["project_name"], expected_project_name)
        self.assertIn("selected_route", package)
        self.assertIn(f"{expected_project_name} Brand Concept Package", markdown)
        self.assertIn("pipeline.log", manifest["artifacts"]["log_path"])

    def test_sample_json_brief_runs_end_to_end(self) -> None:
        self._run_brief(
            "examples/briefs/sample_brand_brief.json",
            "Northstar Coffee Subscription",
        )

    def test_sample_yaml_brief_runs_end_to_end(self) -> None:
        self._run_brief(
            "examples/briefs/mdh_brand_brief.yaml",
            "MDH Brand Concept Refresh",
        )


if __name__ == "__main__":
    unittest.main()
