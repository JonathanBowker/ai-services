"""Tests for shared workflow helpers and manifest utilities."""

from __future__ import annotations

import shutil
import unittest
import uuid
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]

import sys

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.state.common import (  # noqa: E402
    PipelineError,
    build_context,
    configure_logging,
    read_json,
    slugify,
    validate_simple_schema,
    write_stage_manifest,
)


class CommonWorkflowTests(unittest.TestCase):
    """Exercise the repo's shared helper functions with lightweight fixtures."""
    def setUp(self) -> None:
        self.input_pdf = REPO_ROOT / "tests" / "fixtures" / "input" / "minimal.pdf"
        self.job_id = f"common-{uuid.uuid4().hex[:8]}"
        self.ctx = build_context(REPO_ROOT, self.input_pdf, job_id=self.job_id)

    def tearDown(self) -> None:
        shutil.rmtree(self.ctx.job_dir, ignore_errors=True)
        shutil.rmtree(self.ctx.output_dir, ignore_errors=True)
        shutil.rmtree(self.ctx.log_dir, ignore_errors=True)

    def test_build_context_creates_expected_paths(self) -> None:
        self.assertTrue(self.ctx.job_dir.exists())
        self.assertTrue(self.ctx.output_dir.exists())
        self.assertTrue(self.ctx.log_dir.exists())
        self.assertEqual(self.ctx.document_id, "minimal-24bdd8b090")
        self.assertEqual(self.ctx.log_path, self.ctx.log_dir / "pipeline.log")

    def test_configure_logging_writes_pipeline_log(self) -> None:
        logger = configure_logging(self.ctx)
        logger.info("test log line")
        log_text = self.ctx.log_path.read_text(encoding="utf-8")
        self.assertIn("test log line", log_text)

    def test_validate_simple_schema_rejects_missing_required_field(self) -> None:
        schema = {
            "type": "object",
            "required": ["name"],
            "properties": {"name": {"type": "string"}},
        }
        with self.assertRaises(PipelineError):
            validate_simple_schema({}, schema)

    def test_write_stage_manifest_persists_schema_valid_payload(self) -> None:
        manifest_path = write_stage_manifest(
            ctx=self.ctx,
            stage_number=1,
            stage_name="demo",
            status="success",
            output_files=["runs/checkpoints/demo.txt"],
            metrics={"items": 1},
            data={"note": "ok"},
        )
        manifest = read_json(manifest_path)
        self.assertEqual(manifest["stage_name"], "demo")
        self.assertEqual(manifest["status"], "success")
        self.assertEqual(manifest["output_files"], ["runs/checkpoints/demo.txt"])

    def test_slugify_normalizes_values(self) -> None:
        self.assertEqual(slugify("Hello, PDF Workflow!"), "hello-pdf-workflow")
        self.assertEqual(slugify("___", fallback="document"), "document")


if __name__ == "__main__":
    unittest.main()
