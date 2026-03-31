"""Tests for direct stage contracts and categorisation behavior."""

from __future__ import annotations

import os
import shutil
import unittest
import uuid
from pathlib import Path
from unittest import mock


REPO_ROOT = Path(__file__).resolve().parents[1]

import sys

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.agents import stage_0_normalise, stage_1_ingest, stage_4_categorise  # noqa: E402
from service.state.common import build_context, configure_logging, read_json, write_validated_json  # noqa: E402


class StageContractTests(unittest.TestCase):
    """Verify stage-level outputs without running the full pipeline."""
    def setUp(self) -> None:
        self.original_disable_stage4 = os.environ.get("PDF_PARSER_DISABLE_OPENAI_STAGE4")
        os.environ["PDF_PARSER_DISABLE_OPENAI_STAGE4"] = "1"
        self.input_pdf = REPO_ROOT / "tests" / "fixtures" / "input" / "minimal.pdf"
        self.job_id = f"stage-{uuid.uuid4().hex[:8]}"
        self.ctx = build_context(REPO_ROOT, self.input_pdf, job_id=self.job_id)
        configure_logging(self.ctx)

    def tearDown(self) -> None:
        if self.original_disable_stage4 is None:
            os.environ.pop("PDF_PARSER_DISABLE_OPENAI_STAGE4", None)
        else:
            os.environ["PDF_PARSER_DISABLE_OPENAI_STAGE4"] = self.original_disable_stage4
        shutil.rmtree(self.ctx.job_dir, ignore_errors=True)
        shutil.rmtree(self.ctx.output_dir, ignore_errors=True)
        shutil.rmtree(self.ctx.log_dir, ignore_errors=True)

    def test_stage_0_normalise_writes_canonical_pdf_and_manifest(self) -> None:
        stage_0_normalise.run(self.ctx)

        profile = read_json(self.ctx.workspace_path("normalisation.json"))
        manifest = read_json(self.ctx.manifest_path(0))
        self.assertEqual(profile["source_filename"], "minimal.pdf")
        self.assertEqual(profile["normalised_format"], "pdf")
        self.assertFalse(profile["conversion_performed"])
        self.assertTrue(self.ctx.normalised_input_pdf.exists())
        self.assertEqual(manifest["status"], "success")
        self.assertEqual(manifest["data"]["normalisation_method"], "pdf-passthrough-copy")

    def test_stage_1_ingest_writes_expected_profile_and_manifest(self) -> None:
        stage_1_ingest.run(self.ctx)

        profile = read_json(self.ctx.workspace_path("document_profile.json"))
        manifest = read_json(self.ctx.manifest_path(1))
        self.assertEqual(profile["document_id"], "minimal-24bdd8b090")
        self.assertEqual(profile["pdf_version"], "1.4")
        self.assertEqual(profile["page_count"], 1)
        self.assertEqual(profile["active_input_filename"], "minimal.pdf")
        self.assertFalse(profile["is_scanned"])
        self.assertEqual(profile["document_profile"], "text-native")
        self.assertEqual(manifest["status"], "success")
        self.assertEqual(manifest["metrics"]["text_fragment_count"], 2)

    def test_stage_4_categorise_writes_expected_categorisation(self) -> None:
        payload = {
            "document_id": self.ctx.document_id,
            "page_count": 1,
            "pages": [
                {
                    "page_number": 1,
                    "text": "Hello PDF Workflow\n\nThis is a sample report.",
                    "char_count": 43,
                    "extraction_confidence": "medium",
                }
            ],
        }
        write_validated_json(
            self.ctx.workspace_path("extracted", "text_pages.json"),
            payload,
            self.ctx.schema_root,
            "text_pages.schema.json",
        )

        stage_4_categorise.run(self.ctx)

        categorisation = read_json(self.ctx.workspace_path("categorisation.json"))
        manifest = read_json(self.ctx.manifest_path(4))
        self.assertEqual(categorisation["primary_type"], "report")
        self.assertEqual(categorisation["document_title"], "Hello PDF Workflow")
        self.assertEqual(categorisation["sub_categories"], ["analysis"])
        self.assertEqual(categorisation["detected_sections"][0]["page_range"], [1, 1])
        self.assertEqual(manifest["status"], "success")
        self.assertEqual(manifest["metrics"]["confidence"], 0.8)

    def test_stage_4_categorise_prefers_questionnaire_over_statement_signals(self) -> None:
        payload = {
            "document_id": self.ctx.document_id,
            "page_count": 1,
            "pages": [
                {
                    "page_number": 1,
                    "text": (
                        "Business Integrity Questionnaire\n\n"
                        "This questionnaire is designed for direct investments.\n\n"
                        "Financial statement references may appear in the form."
                    ),
                    "char_count": 128,
                    "extraction_confidence": "high",
                }
            ],
        }
        write_validated_json(
            self.ctx.workspace_path("extracted", "text_pages.json"),
            payload,
            self.ctx.schema_root,
            "text_pages.schema.json",
        )

        stage_4_categorise.run(self.ctx)

        categorisation = read_json(self.ctx.workspace_path("categorisation.json"))
        self.assertEqual(categorisation["primary_type"], "questionnaire")
        self.assertEqual(categorisation["sub_categories"], ["questionnaire", "compliance"])
        self.assertEqual(categorisation["document_title"], "Business Integrity Questionnaire")

    def test_stage_4_categorise_detects_clearance_in_principle_category(self) -> None:
        payload = {
            "document_id": self.ctx.document_id,
            "page_count": 1,
            "pages": [
                {
                    "page_number": 1,
                    "text": (
                        "Clearance in Principle\n\n"
                        "This CIP letter confirms preliminary approval subject to conditions."
                    ),
                    "char_count": 92,
                    "extraction_confidence": "high",
                }
            ],
        }
        write_validated_json(
            self.ctx.workspace_path("extracted", "text_pages.json"),
            payload,
            self.ctx.schema_root,
            "text_pages.schema.json",
        )

        stage_4_categorise.run(self.ctx)

        categorisation = read_json(self.ctx.workspace_path("categorisation.json"))
        self.assertEqual(categorisation["primary_type"], "clearance-in-principle")
        self.assertEqual(categorisation["sub_categories"], ["cip", "approval"])
        self.assertEqual(categorisation["document_title"], "Clearance in Principle")

    def test_stage_4_categorise_detects_brand_book_category(self) -> None:
        payload = {
            "document_id": self.ctx.document_id,
            "page_count": 1,
            "pages": [
                {
                    "page_number": 1,
                    "text": (
                        "Disney MAGIKIT\n\n"
                        "BRAND BOOK\n\n"
                        "These brand guidelines are produced to give you a greater understanding "
                        "of our creative requirements and protect the visual identity."
                    ),
                    "char_count": 162,
                    "extraction_confidence": "high",
                }
            ],
        }
        write_validated_json(
            self.ctx.workspace_path("extracted", "text_pages.json"),
            payload,
            self.ctx.schema_root,
            "text_pages.schema.json",
        )

        stage_4_categorise.run(self.ctx)

        categorisation = read_json(self.ctx.workspace_path("categorisation.json"))
        self.assertEqual(categorisation["primary_type"], "brand-book")
        self.assertEqual(categorisation["sub_categories"], ["brand", "guidelines"])
        self.assertEqual(categorisation["document_title"], "Disney MAGIKIT")

    def test_stage_4_categorise_uses_llm_refinement_for_broad_report_category(self) -> None:
        payload = {
            "document_id": self.ctx.document_id,
            "page_count": 1,
            "pages": [
                {
                    "page_number": 1,
                    "text": (
                        "Grain Analysis Report\n\n"
                        "Element Result Critical Value Interpretation.\n"
                        "Benchmarking against other concurrent crops provides the most reliable interpretation."
                    ),
                    "char_count": 150,
                    "extraction_confidence": "high",
                }
            ],
        }
        write_validated_json(
            self.ctx.workspace_path("extracted", "text_pages.json"),
            payload,
            self.ctx.schema_root,
            "text_pages.schema.json",
        )

        fake_result = mock.Mock()
        fake_result.parsed = {
            "primary_type": "grain-analysis-report",
            "sub_categories": ["agronomy", "lab-results"],
            "confidence": 0.92,
            "reasoning": "The document is a grain analysis benchmark report with lab-style results.",
            "document_title": "Grain Check Report",
        }
        fake_result.raw_response = {"id": "resp_test"}
        fake_categorizer = mock.Mock()
        fake_categorizer.classify_document.return_value = fake_result

        with mock.patch.object(stage_4_categorise, "get_openai_document_categorizer", return_value=fake_categorizer):
            stage_4_categorise.run(self.ctx)

        categorisation = read_json(self.ctx.workspace_path("categorisation.json"))
        manifest = read_json(self.ctx.manifest_path(4))
        llm_response = read_json(self.ctx.workspace_path("classification", "openai_categorisation.response.json"))

        self.assertEqual(categorisation["primary_type"], "grain-analysis-report")
        self.assertEqual(categorisation["sub_categories"], ["agronomy", "lab-results"])
        self.assertEqual(categorisation["document_title"], "Grain Check Report")
        self.assertEqual(manifest["metrics"]["classification_method"], "openai-refinement")
        self.assertEqual(manifest["data"]["classification_method"], "openai-refinement")
        self.assertEqual(llm_response["id"], "resp_test")


if __name__ == "__main__":
    unittest.main()
