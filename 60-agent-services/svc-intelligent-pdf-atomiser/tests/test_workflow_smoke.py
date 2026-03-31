"""End-to-end smoke tests for the workflow runner and orchestrator guards."""

from __future__ import annotations

import os
import shutil
import unittest
import uuid
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]

import sys

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.state.common import PipelineError, build_context, configure_logging, read_json, relative_to  # noqa: E402
from service.workflows.orchestrator import run_pipeline  # noqa: E402


class WorkflowSmokeTests(unittest.TestCase):
    """Run lightweight integration checks across the full pipeline."""
    def setUp(self) -> None:
        self.original_disable = os.environ.get("PDF_PARSER_DISABLE_OPENAI_STAGE3")
        self.original_disable_stage4 = os.environ.get("PDF_PARSER_DISABLE_OPENAI_STAGE4")
        self.original_disable_stage11 = os.environ.get("PDF_PARSER_DISABLE_OPENAI_STAGE11")
        os.environ["PDF_PARSER_DISABLE_OPENAI_STAGE3"] = "1"
        os.environ["PDF_PARSER_DISABLE_OPENAI_STAGE4"] = "1"
        os.environ["PDF_PARSER_DISABLE_OPENAI_STAGE11"] = "1"
        self.job_id = f"test-{uuid.uuid4().hex[:8]}"
        self.fixture_root = REPO_ROOT / "tests" / "fixtures"
        self.expected_root = self.fixture_root / "expected" / "minimal"
        self.input_pdf = self.fixture_root / "input" / "minimal.pdf"
        self.ctx = build_context(REPO_ROOT, self.input_pdf, job_id=self.job_id)
        configure_logging(self.ctx)

    def tearDown(self) -> None:
        if self.original_disable is None:
            os.environ.pop("PDF_PARSER_DISABLE_OPENAI_STAGE3", None)
        else:
            os.environ["PDF_PARSER_DISABLE_OPENAI_STAGE3"] = self.original_disable
        if self.original_disable_stage4 is None:
            os.environ.pop("PDF_PARSER_DISABLE_OPENAI_STAGE4", None)
        else:
            os.environ["PDF_PARSER_DISABLE_OPENAI_STAGE4"] = self.original_disable_stage4
        if self.original_disable_stage11 is None:
            os.environ.pop("PDF_PARSER_DISABLE_OPENAI_STAGE11", None)
        else:
            os.environ["PDF_PARSER_DISABLE_OPENAI_STAGE11"] = self.original_disable_stage11
        shutil.rmtree(self.ctx.job_dir, ignore_errors=True)
        shutil.rmtree(self.ctx.output_dir, ignore_errors=True)
        shutil.rmtree(self.ctx.log_dir, ignore_errors=True)

    def test_run_pipeline_creates_expected_outputs(self) -> None:
        run_pipeline(self.ctx)

        stage_0_manifest = read_json(self.ctx.manifest_path(0))
        manifest = read_json(self.ctx.manifest_path(10))
        self.assertEqual(stage_0_manifest["status"], "success")
        self.assertEqual(manifest["status"], "success")

        output_md = self.ctx.workspace_path("output.md").read_text(encoding="utf-8")
        expected_output = (self.expected_root / "output.md").read_text(encoding="utf-8")
        expected_output = expected_output.replace(
            'path: "tests/fixtures/expected/minimal/output.md"',
            f'path: "{relative_to(self.ctx.repo_root, self.ctx.workspace_path("output.md"))}"',
        )
        self.assertEqual(output_md, expected_output)

        categorisation = read_json(self.ctx.workspace_path("categorisation.json"))
        expected_categorisation = read_json(self.expected_root / "categorisation.json")
        self.assertEqual(categorisation, expected_categorisation)

        pipeline_log = self.ctx.log_path.read_text(encoding="utf-8")
        self.assertIn("Starting pipeline", pipeline_log)
        self.assertIn("Completed stage 10", pipeline_log)
        self.assertTrue(self.ctx.output_path(f"{self.job_id}.zip").exists())

    def test_invalid_stage_range_raises_pipeline_error(self) -> None:
        with self.assertRaises(PipelineError):
            run_pipeline(self.ctx, start_stage=5, end_stage=3)

    def test_resume_skips_completed_stages(self) -> None:
        run_pipeline(self.ctx, end_stage=3)
        stage_3_before = read_json(self.ctx.manifest_path(3))

        run_pipeline(self.ctx, resume=True)

        stage_3_after = read_json(self.ctx.manifest_path(3))
        stage_10_after = read_json(self.ctx.manifest_path(10))
        self.assertEqual(stage_3_before["finished_at"], stage_3_after["finished_at"])
        self.assertEqual(stage_10_after["status"], "success")

    def test_cannot_start_from_stage_two_without_stage_one(self) -> None:
        with self.assertRaises(PipelineError):
            run_pipeline(self.ctx, start_stage=2, end_stage=2)

    def test_cannot_start_from_stage_one_without_stage_zero(self) -> None:
        with self.assertRaises(PipelineError):
            run_pipeline(self.ctx, start_stage=1, end_stage=1)


if __name__ == "__main__":
    unittest.main()
