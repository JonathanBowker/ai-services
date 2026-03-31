"""Smoke and contract tests for the contextual risk assessor scaffold."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.workflows.bootstrap import bootstrap_assessment
from service.workflows.intake import initialize_assessment_with_intake


class AssessmentScaffoldTests(unittest.TestCase):
    """Verify the current runnable scaffold meets the documented contract."""

    def test_bootstrap_assessment_creates_required_artifacts(self) -> None:
        """Bootstrap should create the governed workspace and manifest files."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            storage_root = Path(tmp_dir) / "runs"
            with patch.dict(os.environ, {"CRA_STORAGE_ROOT": str(storage_root)}, clear=False):
                _, paths, manifest = bootstrap_assessment(
                    REPO_ROOT,
                    "bootstrap-test",
                    company_name="Bootstrap Test",
                )

            self.assertEqual(manifest["assessment_id"], "bootstrap-test")
            self.assertEqual(manifest["status"], "initialized")
            self.assertTrue(paths.intake_dir.is_dir())
            self.assertTrue(paths.normalized_dir.is_dir())
            self.assertTrue(paths.categorized_dir.is_dir())
            self.assertTrue(paths.extracted_dir.is_dir())
            self.assertTrue(paths.osint_dir.is_dir())
            self.assertTrue(paths.calibration_dir.is_dir())
            self.assertTrue(paths.manifest_path.is_file())
            self.assertTrue(paths.status_path.is_file())
            self.assertTrue(paths.assumptions_log_path.is_file())

    def test_initialize_assessment_with_intake_copies_supported_files(self) -> None:
        """Stage 0A intake should copy supported files and reject unsupported ones."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_root = Path(tmp_dir)
            input_dir = temp_root / "input"
            input_dir.mkdir()
            (input_dir / "cip.md").write_text("sample cip", encoding="utf-8")
            (input_dir / "biq.txt").write_text("sample biq", encoding="utf-8")
            (input_dir / "photo.png").write_text("not supported", encoding="utf-8")

            storage_root = temp_root / "runs"
            with patch.dict(os.environ, {"CRA_STORAGE_ROOT": str(storage_root)}, clear=False):
                paths, run_manifest, intake_manifest = initialize_assessment_with_intake(
                    REPO_ROOT,
                    "intake-test",
                    input_dir,
                    company_name="Intake Test",
                )

            self.assertEqual(run_manifest["status"], "intake_completed")
            self.assertEqual(run_manifest["current_stage"], "0A")
            self.assertEqual(intake_manifest["accepted_count"], 2)
            self.assertEqual(intake_manifest["rejected_count"], 1)
            self.assertTrue((paths.intake_dir / "cip.md").is_file())
            self.assertTrue((paths.intake_dir / "biq.txt").is_file())
            self.assertTrue((paths.intake_dir / "manifest.json").is_file())
            self.assertIn("intake_manifest_path", run_manifest)
            self.assertEqual(
                sorted(item["file_name"] for item in intake_manifest["accepted_files"]),
                ["biq.txt", "cip.md"],
            )
            self.assertEqual(intake_manifest["rejected_files"][0]["file_name"], "photo.png")


if __name__ == "__main__":
    unittest.main()
