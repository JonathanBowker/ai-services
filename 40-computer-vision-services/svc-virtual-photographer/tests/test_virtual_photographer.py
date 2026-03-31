"""Tests for the virtual photographer workflow.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.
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

from service.workflows.orchestrator import VirtualPhotographerOrchestrator


class VirtualPhotographerTests(unittest.TestCase):
    """Validate the deterministic dry-run path."""

    def test_sample_brief_runs_end_to_end(self) -> None:
        brief_path = REPO_ROOT / "examples" / "briefs" / "sample_editorial_shoot.yaml"
        with tempfile.TemporaryDirectory() as temp_dir:
            artifact_root = Path(temp_dir)
            orchestrator = VirtualPhotographerOrchestrator(repo_root=REPO_ROOT, artifact_root=artifact_root)
            result = orchestrator.run(brief_path=brief_path, run_id="test-run", generate_images_enabled=False)

            batch_export = json.loads(Path(result["batch_export_path"]).read_text(encoding="utf-8"))
            manifest = json.loads(Path(result["manifest_path"]).read_text(encoding="utf-8"))
            markdown = Path(result["shoot_package_path"]).read_text(encoding="utf-8")

        self.assertEqual(8, len(batch_export))
        self.assertEqual("planned", batch_export[0]["generation_status"])
        self.assertEqual("gpt-image-1.5", batch_export[0]["gpt_model"])
        self.assertEqual("test-run", manifest["run_id"])
        self.assertIn("Editorial Candle Ritual Shoot", markdown)
        self.assertEqual("Portrait", batch_export[0]["orientation"])
        self.assertEqual("Landscape", batch_export[4]["orientation"])
        self.assertEqual(1024, batch_export[0]["width"])
        self.assertEqual(1536, batch_export[4]["width"])

    def test_alignment_to_pixlex_like_record_shape(self) -> None:
        brief_path = REPO_ROOT / "examples" / "briefs" / "sample_editorial_shoot.yaml"
        with tempfile.TemporaryDirectory() as temp_dir:
            artifact_root = Path(temp_dir)
            orchestrator = VirtualPhotographerOrchestrator(repo_root=REPO_ROOT, artifact_root=artifact_root)
            result = orchestrator.run(brief_path=brief_path, run_id="shape-run", generate_images_enabled=False)
            batch_export = json.loads(Path(result["batch_export_path"]).read_text(encoding="utf-8"))

        record = batch_export[0]
        required_keys = {
            "image_id",
            "title_final",
            "image_description_final",
            "keywords_final",
            "gpt_model",
            "gpt_prompt_version",
            "gpt_lighting",
            "gpt_camera_distance",
            "gpt_lens_look",
            "gpt_composition",
            "gpt_primary_subject",
            "width",
            "height",
            "orientation",
        }
        self.assertTrue(required_keys.issubset(record.keys()))

    def test_harvester_brief_supports_twelve_shots(self) -> None:
        brief_path = REPO_ROOT / "examples" / "briefs" / "john_deere_harvester_shoot.yaml"
        with tempfile.TemporaryDirectory() as temp_dir:
            artifact_root = Path(temp_dir)
            orchestrator = VirtualPhotographerOrchestrator(repo_root=REPO_ROOT, artifact_root=artifact_root)
            result = orchestrator.run(brief_path=brief_path, run_id="harvester-run", generate_images_enabled=False)
            batch_export = json.loads(Path(result["batch_export_path"]).read_text(encoding="utf-8"))

        self.assertEqual(12, len(batch_export))
        self.assertEqual("Landscape", batch_export[0]["orientation"])
        self.assertEqual("Landscape", batch_export[5]["orientation"])
        self.assertEqual("Portrait", batch_export[1]["orientation"])


if __name__ == "__main__":
    unittest.main()
