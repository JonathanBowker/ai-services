"""Tests for later pipeline stages that emit final artifacts."""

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

from service.agents import stage_6_naming, stage_7_markdown, stage_8_verify, stage_9_cdn, stage_10_package, stage_11_see  # noqa: E402
from service.state.common import (  # noqa: E402
    build_context,
    configure_logging,
    read_json,
    write_json,
    write_stage_manifest,
    write_text,
    write_validated_json,
)


class LateStageArtifactTests(unittest.TestCase):
    """Check image naming, markdown generation, verification, and packaging."""
    def setUp(self) -> None:
        self.original_disable_stage11 = os.environ.get("PDF_PARSER_DISABLE_OPENAI_STAGE11")
        os.environ["PDF_PARSER_DISABLE_OPENAI_STAGE11"] = "1"
        self.input_pdf = REPO_ROOT / "tests" / "fixtures" / "input" / "minimal.pdf"
        self.job_id = f"late-{uuid.uuid4().hex[:8]}"
        self.ctx = build_context(REPO_ROOT, self.input_pdf, job_id=self.job_id)
        configure_logging(self.ctx)
        self.cdn_config_path = self.ctx.config_root / "cdn.json"
        self.original_cdn_config = self.cdn_config_path.read_text(encoding="utf-8")

    def tearDown(self) -> None:
        if self.original_disable_stage11 is None:
            os.environ.pop("PDF_PARSER_DISABLE_OPENAI_STAGE11", None)
        else:
            os.environ["PDF_PARSER_DISABLE_OPENAI_STAGE11"] = self.original_disable_stage11
        self.cdn_config_path.write_text(self.original_cdn_config, encoding="utf-8")
        shutil.rmtree(self.ctx.job_dir, ignore_errors=True)
        shutil.rmtree(self.ctx.output_dir, ignore_errors=True)
        shutil.rmtree(self.ctx.log_dir, ignore_errors=True)

    def _seed_image_artifacts(self) -> None:
        image_bytes = b"\xff\xd8\xff\xe0fake-jpeg-data"
        image_path = self.ctx.workspace_path("extracted", "images", "image_001.jpg")
        image_path.parent.mkdir(parents=True, exist_ok=True)
        image_path.write_bytes(image_bytes)

        image_index = {
            "document_id": self.ctx.document_id,
            "image_count": 1,
            "images": [
                {
                    "image_id": "image_001",
                    "filename": "image_001.jpg",
                    "path": str(image_path),
                    "extension": "jpg",
                    "page_number": 1,
                    "width": 100,
                    "height": 50,
                    "type_hint": "image",
                    "extraction_method": "direct-pdf-stream",
                    "source_object": 7,
                }
            ],
        }
        metadata = {
            "image_id": "image_001",
            "document_id": self.ctx.document_id,
            "title": "Hello PDF Workflow image image_001",
            "description": "Extracted image from Hello PDF Workflow.",
            "keywords": ["report", "image", "hello-pdf-workflow"],
            "image_type": "image",
            "page_number": 1,
            "section_slug": "hello-pdf-workflow",
            "descriptor_slug": "hello-pdf-workflow-image-image-001",
            "source_filename": "image_001.jpg",
            "structured_data": None,
        }

        write_validated_json(
            self.ctx.workspace_path("extracted", "image_index.json"),
            image_index,
            self.ctx.schema_root,
            "image_index.schema.json",
        )
        write_validated_json(
            self.ctx.workspace_path("image_metadata", "image_001.json"),
            metadata,
            self.ctx.schema_root,
            "image_metadata.schema.json",
        )

    def _seed_text_and_category(self) -> None:
        text_pages = {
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
        categorisation = {
            "document_id": self.ctx.document_id,
            "primary_type": "report",
            "sub_categories": ["analysis"],
            "document_title": "Hello PDF Workflow",
            "issuing_body": "Hello PDF Workflow",
            "detected_sections": [
                {
                    "section_slug": "hello-pdf-workflow",
                    "title": "Hello PDF Workflow",
                    "page_range": [1, 1],
                }
            ],
            "confidence": 0.8,
        }
        write_validated_json(
            self.ctx.workspace_path("extracted", "text_pages.json"),
            text_pages,
            self.ctx.schema_root,
            "text_pages.schema.json",
        )
        write_validated_json(
            self.ctx.workspace_path("categorisation.json"),
            categorisation,
            self.ctx.schema_root,
            "categorisation.schema.json",
        )

    def test_stage_6_naming_writes_registry_and_named_image(self) -> None:
        self._seed_image_artifacts()

        stage_6_naming.run(self.ctx)

        registry = read_json(self.ctx.workspace_path("image_registry.json"))
        named_image = self.ctx.workspace_path("named_images", registry["images"][0]["filename"])
        manifest = read_json(self.ctx.manifest_path(6))

        self.assertEqual(registry["image_count"], 1)
        self.assertTrue(named_image.exists())
        self.assertIn(f"{self.ctx.document_id}__page_01__image__", registry["images"][0]["filename"])
        self.assertEqual(manifest["status"], "success")

    def test_stage_7_markdown_writes_image_and_text_to_output(self) -> None:
        self._seed_text_and_category()
        self._seed_image_artifacts()
        write_json(
            self.ctx.workspace_path("extracted", "llm_pages", "page_01.json"),
            {
                "page_number": 1,
                "text": "Hello PDF Workflow\n\nThis is a sample report.",
                "extraction_confidence": "high",
                "blocks": [
                    {"kind": "heading", "markdown": "### Hello PDF Workflow"},
                    {"kind": "paragraph", "markdown": "This is a sample report."},
                    {
                        "kind": "bullet_list",
                        "markdown": "- Bullet one\n- Bullet two",
                    },
                    {
                        "kind": "table",
                        "markdown": "| Col A | Col B |\n| --- | --- |\n| 1 | 2 |",
                    },
                ],
                "visual_elements": [],
            },
        )
        stage_6_naming.run(self.ctx)

        stage_7_markdown.run(self.ctx)

        output_md = self.ctx.workspace_path("output.md").read_text(encoding="utf-8")
        manifest = read_json(self.ctx.manifest_path(7))
        self.assertTrue(output_md.startswith("---\n"))
        self.assertIn('artifact: "output"', output_md)
        self.assertIn("# Hello PDF Workflow", output_md)
        self.assertIn("This is a sample report.", output_md)
        self.assertNotIn("### Hello PDF Workflow", output_md)
        self.assertIn("- Bullet one", output_md)
        self.assertIn("| Col A | Col B |", output_md)
        self.assertIn("![hello-pdf-workflow-image-image-001](", output_md)
        self.assertEqual(manifest["status"], "success")

    def test_stage_8_verify_flags_missing_image_reference(self) -> None:
        self._seed_text_and_category()
        registry = {
            "document_id": self.ctx.document_id,
            "image_count": 1,
            "images": [
                {
                    "image_id": "image_001",
                    "filename": "named.jpg",
                    "local_path": "named_images/named.jpg",
                    "page_number": 1,
                    "image_type": "image",
                    "section_slug": "hello-pdf-workflow",
                    "descriptor_slug": "named-image",
                    "source_filename": "image_001.jpg",
                }
            ],
        }
        write_validated_json(
            self.ctx.workspace_path("image_registry.json"),
            registry,
            self.ctx.schema_root,
            "image_registry.schema.json",
        )
        write_json(
            self.ctx.workspace_path("extracted", "llm_pages", "page_01.response.json"),
            {
                "usage": {
                    "input_tokens": 1000,
                    "input_tokens_details": {"cached_tokens": 100},
                    "output_tokens": 500,
                    "output_tokens_details": {"reasoning_tokens": 300},
                    "total_tokens": 1500,
                }
            },
        )
        write_text(self.ctx.workspace_path("output.md"), "# Hello PDF Workflow\n\nThis is a sample report.\n")

        stage_8_verify.run(self.ctx)

        report = read_json(self.ctx.workspace_path("accuracy_report.json"))
        report_md = self.ctx.workspace_path("accuracy_report.md").read_text(encoding="utf-8")
        self.assertTrue(report_md.startswith("---\n"))
        self.assertIn('artifact: "accuracy-report"', report_md)
        self.assertIn("Not all extracted images were referenced in the markdown output.", report["issues"])
        self.assertIn("## Issues", report_md)
        self.assertEqual(report["token_usage"]["input_tokens"], 1000)
        self.assertEqual(report["token_usage"]["cached_input_tokens"], 100)
        self.assertEqual(report["token_usage"]["output_tokens"], 500)
        self.assertEqual(report["token_usage"]["reasoning_tokens"], 300)
        self.assertEqual(report["token_usage"]["total_tokens"], 1500)
        self.assertEqual(report["token_usage_by_stage"]["stage_3_extraction"]["total_tokens"], 1500)
        self.assertEqual(report["token_usage_by_stage"]["stage_4_categorisation"]["total_tokens"], 0)
        self.assertEqual(report["token_usage_by_stage"]["stage_11_entity_extraction"]["total_tokens"], 0)
        self.assertEqual(report["estimated_openai_cost_usd"], 0.009775)
        self.assertIn("Estimated OpenAI cost (USD): `0.009775`", report_md)
        self.assertIn("## Token Usage by Stage", report_md)
        self.assertNotIn("## Graph Validation", report_md)
        self.assertEqual(read_json(self.ctx.manifest_path(8))["status"], "success")

    def test_stage_8_verify_includes_graph_validation_when_brand_graph_exists(self) -> None:
        self._seed_text_and_category()
        registry = {
            "document_id": self.ctx.document_id,
            "image_count": 0,
            "images": [],
        }
        write_validated_json(
            self.ctx.workspace_path("image_registry.json"),
            registry,
            self.ctx.schema_root,
            "image_registry.schema.json",
        )
        write_text(self.ctx.workspace_path("output.md"), "# Hello PDF Workflow\n\nThis is a sample report.\n")
        write_json(
            self.ctx.workspace_path("brand_graph.jsonld"),
            {
                "@context": {
                    "brando": "https://brandoschema.com/",
                    "schema": "https://schema.org/",
                },
                "@graph": [
                    {
                        "@id": "https://brandoschema.com/instance/test/brand",
                        "@type": "brando:Brand",
                        "schema:name": "Test Brand",
                        "brando:hasPolicy": [
                            {"@id": "https://brandoschema.com/instance/test/brand/policy/policy-a"},
                            {"@id": "https://brandoschema.com/instance/test/brand/policy/policy-a"},
                        ],
                    },
                    {
                        "@id": "https://brandoschema.com/instance/test/brand/policy/policy-a",
                        "@type": "brando:Policy",
                        "schema:name": "Policy A",
                        "schema:description": "x" * 1300,
                        "schema:identifier": "policy-a",
                    },
                ],
            },
        )

        stage_8_verify.run(self.ctx)

        report = read_json(self.ctx.workspace_path("accuracy_report.json"))
        report_md = self.ctx.workspace_path("accuracy_report.md").read_text(encoding="utf-8")
        self.assertIn("graph_validation", report)
        self.assertLess(report["graph_validation"]["score"], 1.0)
        self.assertIn("Brand graph contains duplicate brand-to-policy references.", report["issues"])
        self.assertIn("Brand graph contains overlong summary fields that likely flatten too much source detail.", report["issues"])
        self.assertIn("## Graph Validation", report_md)

    def test_stage_9_cdn_rewrites_local_image_paths_when_enabled(self) -> None:
        registry = {
            "document_id": self.ctx.document_id,
            "image_count": 1,
            "images": [
                {
                    "image_id": "image_001",
                    "filename": "asset.jpg",
                    "local_path": "named_images/asset.jpg",
                    "page_number": 1,
                    "image_type": "image",
                    "section_slug": "hello-pdf-workflow",
                    "descriptor_slug": "asset",
                    "source_filename": "image_001.jpg",
                }
            ],
        }
        write_validated_json(
            self.ctx.workspace_path("image_registry.json"),
            registry,
            self.ctx.schema_root,
            "image_registry.schema.json",
        )
        write_text(self.ctx.workspace_path("output.md"), "![asset](named_images/asset.jpg)\n")
        self.cdn_config_path.write_text(
            '{\n  "enabled": true,\n  "base_url": "https://cdn.test.local/assets"\n}\n',
            encoding="utf-8",
        )

        stage_9_cdn.run(self.ctx)

        output_cdn = self.ctx.workspace_path("output_cdn.md").read_text(encoding="utf-8")
        manifest = read_json(self.ctx.manifest_path(9))
        self.assertIn("https://cdn.test.local/assets/asset.jpg", output_cdn)
        self.assertEqual(manifest["data"]["substitution_count"], 1)

    def test_stage_10_package_copies_expected_artifacts(self) -> None:
        self._seed_text_and_category()
        self._seed_image_artifacts()
        stage_6_naming.run(self.ctx)
        stage_7_markdown.run(self.ctx)
        stage_8_verify.run(self.ctx)
        write_text(self.ctx.workspace_path("output_cdn.md"), self.ctx.workspace_path("output.md").read_text(encoding="utf-8"))

        for stage_number in range(1, 10):
            if not self.ctx.manifest_path(stage_number).exists():
                write_stage_manifest(
                    ctx=self.ctx,
                    stage_number=stage_number,
                    stage_name=f"stage_{stage_number}",
                    status="success",
                    data={"seeded": True},
                )

        stage_10_package.run(self.ctx)

        package_dir = self.ctx.output_path("package")
        pipeline_log = read_json(package_dir / "pipeline_log.json")
        manifest = read_json(self.ctx.manifest_path(10))
        self.assertTrue((package_dir / "output.md").exists())
        self.assertTrue((package_dir / "output_cdn.md").exists())
        self.assertTrue((package_dir / "image_registry.json").exists())
        self.assertTrue((self.ctx.output_path(f"{self.job_id}.zip")).exists())
        self.assertEqual(pipeline_log["job_id"], self.job_id)
        self.assertEqual(len(pipeline_log["stages"]), 9)
        self.assertEqual(manifest["status"], "success")

    def test_stage_11_see_writes_entities_artifact(self) -> None:
        self._seed_text_and_category()
        payload = read_json(self.ctx.workspace_path("extracted", "text_pages.json"))
        payload["pages"][0]["text"] = (
            "Brand Guidelines\n\n"
            "Typography rules define the primary typeface.\n\n"
            "Logo usage and colour guidance are described here.\n\n"
            "Do not stretch the logo.\n"
            "Always keep the required clearspace."
        )
        write_validated_json(
            self.ctx.workspace_path("extracted", "text_pages.json"),
            payload,
            self.ctx.schema_root,
            "text_pages.schema.json",
        )
        categorisation = read_json(self.ctx.workspace_path("categorisation.json"))
        categorisation["primary_type"] = "brand-book"
        write_validated_json(
            self.ctx.workspace_path("categorisation.json"),
            categorisation,
            self.ctx.schema_root,
            "categorisation.schema.json",
        )

        stage_11_see.run(self.ctx)

        entities = read_json(self.ctx.workspace_path("entities.json"))
        brand_graph = read_json(self.ctx.workspace_path("brand_graph.jsonld"))
        manifest = read_json(self.ctx.manifest_path(11))
        self.assertEqual(entities["domain"], "brand-book")
        self.assertEqual(entities["linked_ontology"], "BrandoSchema")
        self.assertGreaterEqual(entities["entity_count"], 3)
        self.assertTrue(any(entity["linked_property"] == "brando:typography" for entity in entities["entities"]))
        self.assertTrue(any(entity["entity_type"] == "must-not-do" for entity in entities["entities"]))
        self.assertTrue(any(entity["entity_type"] == "must-do" for entity in entities["entities"]))
        self.assertEqual(brand_graph["@context"]["brando"], "https://brandoschema.com/")
        self.assertEqual(brand_graph["@graph"][0]["@type"], "brando:Brand")
        self.assertEqual(brand_graph["@graph"][0]["brando:usesVisual"]["@id"].split("/")[-2:], ["visual", "default"])
        self.assertTrue(any(node["@type"] == "brando:Policy" for node in brand_graph["@graph"][1:]))
        self.assertEqual(manifest["status"], "success")
        self.assertTrue(manifest["data"]["brand_graph_written"])

    def test_stage_11_see_uses_openai_entities_when_available(self) -> None:
        self._seed_text_and_category()
        categorisation = read_json(self.ctx.workspace_path("categorisation.json"))
        categorisation["primary_type"] = "brand-book"
        categorisation["document_title"] = "Currie & Brown"
        write_validated_json(
            self.ctx.workspace_path("categorisation.json"),
            categorisation,
            self.ctx.schema_root,
            "categorisation.schema.json",
        )

        fake_result = mock.Mock()
        fake_result.parsed = {
            "domain": "brand-book",
            "reasoning": "The document explicitly defines visual identity components and tone of voice.",
            "entities": [
                {
                    "entity_type": "logo",
                    "entity_name": "Primary Logo",
                    "page_number": 1,
                    "section_slug": "brand-guidelines",
                    "evidence_text": "Primary logo usage",
                    "attributes": {"role": "primary"},
                    "confidence": 0.91,
                },
                {
                    "entity_type": "typography",
                    "entity_name": "Primary Typeface",
                    "page_number": 1,
                    "section_slug": "brand-guidelines",
                    "evidence_text": "Primary typeface guidance",
                    "attributes": {"category": "headline"},
                    "confidence": 0.89,
                },
                {
                    "entity_type": "must-not-do",
                    "entity_name": "Do not stretch the logo",
                    "page_number": 1,
                    "section_slug": "logo",
                    "evidence_text": "Do not stretch the logo.",
                    "attributes": {"applies_to": "logo"},
                    "confidence": 0.93,
                },
                {
                    "entity_type": "icons",
                    "entity_name": "Destination icons",
                    "page_number": 1,
                    "section_slug": "brand-guidelines",
                    "evidence_text": "Icons support destination navigation.",
                    "attributes": {"category": "wayfinding"},
                    "confidence": 0.86,
                },
            ],
        }
        fake_result.raw_response = {"id": "resp_stage11_test"}
        fake_extractor = mock.Mock()
        fake_extractor.extract_entities.return_value = fake_result

        with mock.patch.object(stage_11_see, "get_openai_entity_extractor", return_value=fake_extractor):
            stage_11_see.run(self.ctx)

        entities = read_json(self.ctx.workspace_path("entities.json"))
        brand_graph = read_json(self.ctx.workspace_path("brand_graph.jsonld"))
        manifest = read_json(self.ctx.manifest_path(11))
        raw_response = read_json(self.ctx.workspace_path("entity_extraction", "openai_entities_001.response.json"))

        self.assertEqual(entities["entity_count"], 4)
        self.assertEqual(entities["entities"][0]["extractor"], "see-openai-v1")
        self.assertEqual(entities["entities"][0]["linked_property"], "brando:logo")
        self.assertEqual(entities["entities"][0]["confidence_band"], "high")
        self.assertTrue(any(entity["entity_type"] == "must-not-do" and entity["linked_property"] == "brando:hasPolicy" for entity in entities["entities"]))
        self.assertTrue(any(entity["entity_type"] == "iconography" and entity["linked_property"] == "brando:iconography" for entity in entities["entities"]))
        self.assertEqual(manifest["data"]["extraction_method"], "openai")
        self.assertTrue(manifest["data"]["brand_graph_written"])
        self.assertTrue(any(node["@type"] == "brando:Policy" and "Do not stretch the logo" in node["schema:name"] for node in brand_graph["@graph"]))
        self.assertEqual(raw_response["id"], "resp_stage11_test")

    def test_stage_11_see_uses_full_entity_slug_for_policy_ids(self) -> None:
        self._seed_text_and_category()
        categorisation = read_json(self.ctx.workspace_path("categorisation.json"))
        categorisation["primary_type"] = "brand-book"
        categorisation["document_title"] = "Disney MAGIKIT"
        write_validated_json(
            self.ctx.workspace_path("categorisation.json"),
            categorisation,
            self.ctx.schema_root,
            "categorisation.schema.json",
        )

        fake_result = mock.Mock()
        fake_result.parsed = {
            "domain": "brand-book",
            "reasoning": "Multiple policy entities on the same page.",
            "entities": [
                {
                    "entity_type": "must-do",
                    "entity_name": "Use approved assets",
                    "page_number": 4,
                    "section_slug": "approval",
                    "evidence_text": "Use approved assets.",
                    "attributes": {"applies_to": "logo"},
                    "confidence": 0.91,
                },
                {
                    "entity_type": "must-do",
                    "entity_name": "Get approval before publishing",
                    "page_number": 4,
                    "section_slug": "approval",
                    "evidence_text": "Get approval before publishing.",
                    "attributes": {"applies_to": "logo"},
                    "confidence": 0.9,
                },
            ],
        }
        fake_result.raw_response = {"id": "resp_policy_ids"}
        fake_extractor = mock.Mock()
        fake_extractor.extract_entities.return_value = fake_result

        with mock.patch.object(stage_11_see, "get_openai_entity_extractor", return_value=fake_extractor):
            stage_11_see.run(self.ctx)

        brand_graph = read_json(self.ctx.workspace_path("brand_graph.jsonld"))
        policy_ids = [ref["@id"] for ref in brand_graph["@graph"][0]["brando:hasPolicy"]]
        self.assertEqual(len(policy_ids), 2)
        self.assertEqual(len(set(policy_ids)), 2)
        self.assertTrue(any(policy_id.endswith("/policy/must-do-use-approved-assets-4") for policy_id in policy_ids))
        self.assertTrue(any(policy_id.endswith("/policy/must-do-get-approval-before-publishing-4") for policy_id in policy_ids))

    def test_stage_11_see_splits_verbal_identity_into_statement_nodes(self) -> None:
        self._seed_text_and_category()
        categorisation = read_json(self.ctx.workspace_path("categorisation.json"))
        categorisation["primary_type"] = "brand-book"
        categorisation["document_title"] = "Disney MAGIKIT"
        write_validated_json(
            self.ctx.workspace_path("categorisation.json"),
            categorisation,
            self.ctx.schema_root,
            "categorisation.schema.json",
        )

        fake_result = mock.Mock()
        fake_result.parsed = {
            "domain": "brand-book",
            "reasoning": "Verbal identity guidance.",
            "entities": [
                {
                    "entity_type": "tone-of-voice",
                    "entity_name": "Beloved not favourite",
                    "page_number": 11,
                    "section_slug": "general",
                    "evidence_text": "Do not refer to Disney Characters or attractions as 'favourite'; use 'beloved' or 'much loved'.",
                    "attributes": {"category": "language"},
                    "confidence": 0.93,
                },
                {
                    "entity_type": "verbal-guideline",
                    "entity_name": "Preferred partner only",
                    "page_number": 27,
                    "section_slug": "partner-representation",
                    "evidence_text": "Do not use the term 'official partner' — only 'preferred partner' is acceptable.",
                    "attributes": {"category": "partner-language"},
                    "confidence": 0.92,
                },
                {
                    "entity_type": "must-do",
                    "entity_name": "Use approved assets",
                    "page_number": 4,
                    "section_slug": "approval",
                    "evidence_text": "Use approved assets.",
                    "attributes": {"applies_to": "logo"},
                    "confidence": 0.9,
                },
            ],
        }
        fake_result.raw_response = {"id": "resp_verbal_nodes"}
        fake_extractor = mock.Mock()
        fake_extractor.extract_entities.return_value = fake_result

        with mock.patch.object(stage_11_see, "get_openai_entity_extractor", return_value=fake_extractor):
            stage_11_see.run(self.ctx)

        brand_graph = read_json(self.ctx.workspace_path("brand_graph.jsonld"))
        verbal_node = next(node for node in brand_graph["@graph"] if node.get("@type") == "Brando:VerbalIdentity")
        statement_ids = [item["@id"] for item in verbal_node["schema:hasPart"]]
        statement_nodes = [node for node in brand_graph["@graph"] if node.get("@id") in set(statement_ids)]
        self.assertEqual(len(statement_ids), 2)
        self.assertTrue(all(statement_id.startswith("https://brandoschema.com/instance/") for statement_id in statement_ids))
        self.assertIn("brando:toneOfVoice", verbal_node)
        self.assertLess(len(verbal_node["brando:toneOfVoice"]), 1200)
        self.assertTrue(all(node["@type"] == "schema:CreativeWork" for node in statement_nodes))

    def test_stage_11_see_splits_large_brand_book_by_contents_sections(self) -> None:
        self._seed_text_and_category()
        pages = []
        for page_number in range(1, 15):
            pages.append(
                {
                    "page_number": page_number,
                    "text": f"Page {page_number} content.",
                    "char_count": 16,
                    "extraction_confidence": "high",
                }
            )
        pages[3]["text"] = "LOGOS\n\nDo not stretch the logo."
        pages[7]["text"] = "DESIGN ELEMENTS\n\nAlways keep typography consistent."
        write_validated_json(
            self.ctx.workspace_path("extracted", "text_pages.json"),
            {
                "document_id": self.ctx.document_id,
                "page_count": len(pages),
                "pages": pages,
            },
            self.ctx.schema_root,
            "text_pages.schema.json",
        )
        categorisation = read_json(self.ctx.workspace_path("categorisation.json"))
        categorisation["primary_type"] = "brand-book"
        categorisation["document_title"] = "Disney MAGIKIT"
        write_validated_json(
            self.ctx.workspace_path("categorisation.json"),
            categorisation,
            self.ctx.schema_root,
            "categorisation.schema.json",
        )
        write_json(
            self.ctx.workspace_path("extracted", "llm_pages", "page_03.json"),
            {
                "page_number": 3,
                "text": "CONTENTS",
                "extraction_confidence": "high",
                "blocks": [
                    {"kind": "heading", "markdown": "CONTENTS"},
                    {"kind": "bullet_list", "markdown": "- Logos 4\n- Design elements 8"},
                ],
                "visual_elements": [],
            },
        )

        fake_result_one = mock.Mock()
        fake_result_one.parsed = {
            "domain": "brand-book",
            "reasoning": "Logos section.",
            "entities": [
                {
                    "entity_type": "logo",
                    "entity_name": "Disney logo",
                    "page_number": 4,
                    "section_slug": "logos",
                    "evidence_text": "Logo guidance",
                    "attributes": {"role": "primary"},
                    "confidence": 0.9,
                }
            ],
        }
        fake_result_one.raw_response = {"id": "resp_1"}
        fake_result_two = mock.Mock()
        fake_result_two.parsed = {
            "domain": "brand-book",
            "reasoning": "Design elements section.",
            "entities": [
                {
                    "entity_type": "typography",
                    "entity_name": "Disney type",
                    "page_number": 8,
                    "section_slug": "design-elements",
                    "evidence_text": "Typography guidance",
                    "attributes": {"category": "primary"},
                    "confidence": 0.88,
                }
            ],
        }
        fake_result_two.raw_response = {"id": "resp_2"}
        fake_result_three = mock.Mock()
        fake_result_three.parsed = {
            "domain": "brand-book",
            "reasoning": "Design elements overflow window.",
            "entities": [
                {
                    "entity_type": "must-do",
                    "entity_name": "Always keep typography consistent",
                    "page_number": 13,
                    "section_slug": "design-elements",
                    "evidence_text": "Always keep typography consistent.",
                    "attributes": {"applies_to": "typography"},
                    "confidence": 0.85,
                }
            ],
        }
        fake_result_three.raw_response = {"id": "resp_3"}
        fake_extractor = mock.Mock()
        fake_extractor.extract_entities.side_effect = [fake_result_one, fake_result_two, fake_result_three]

        with mock.patch.object(stage_11_see, "get_openai_entity_extractor", return_value=fake_extractor):
            stage_11_see.run(self.ctx)

        manifest = read_json(self.ctx.manifest_path(11))
        entities = read_json(self.ctx.workspace_path("entities.json"))
        self.assertEqual(fake_extractor.extract_entities.call_count, 3)
        self.assertEqual(manifest["data"]["extraction_method"], "openai-section-window")
        self.assertEqual(entities["entity_count"], 3)
        self.assertTrue(self.ctx.workspace_path("entity_extraction", "openai_entities_001.response.json").exists())
        self.assertTrue(self.ctx.workspace_path("entity_extraction", "openai_entities_002.response.json").exists())
        self.assertTrue(self.ctx.workspace_path("entity_extraction", "openai_entities_003.response.json").exists())

    def test_stage_11_see_subdivides_oversized_section_into_page_windows(self) -> None:
        self._seed_text_and_category()
        pages = []
        for page_number in range(1, 17):
            pages.append(
                {
                    "page_number": page_number,
                    "text": f"Page {page_number} content.",
                    "char_count": 16,
                    "extraction_confidence": "high",
                }
            )
        pages[7]["text"] = "DESIGN ELEMENTS\n\nTypography guidance.\nDo not stretch the logo."
        pages[13]["text"] = "DESIGN ELEMENTS\n\nAlways keep typography consistent."
        write_validated_json(
            self.ctx.workspace_path("extracted", "text_pages.json"),
            {
                "document_id": self.ctx.document_id,
                "page_count": len(pages),
                "pages": pages,
            },
            self.ctx.schema_root,
            "text_pages.schema.json",
        )
        categorisation = read_json(self.ctx.workspace_path("categorisation.json"))
        categorisation["primary_type"] = "brand-book"
        categorisation["document_title"] = "Disney MAGIKIT"
        write_validated_json(
            self.ctx.workspace_path("categorisation.json"),
            categorisation,
            self.ctx.schema_root,
            "categorisation.schema.json",
        )
        write_json(
            self.ctx.workspace_path("extracted", "llm_pages", "page_03.json"),
            {
                "page_number": 3,
                "text": "CONTENTS",
                "extraction_confidence": "high",
                "blocks": [
                    {"kind": "heading", "markdown": "CONTENTS"},
                    {"kind": "bullet_list", "markdown": "- Logos 4\n- Design elements 12"},
                ],
                "visual_elements": [],
            },
        )

        fake_results = []
        for index in range(3):
            result = mock.Mock()
            result.parsed = {
                "domain": "brand-book",
                "reasoning": f"Window {index + 1}.",
                "entities": [
                    {
                        "entity_type": "logo",
                        "entity_name": f"Disney logo window {index + 1}",
                        "page_number": 4 + (index * 3),
                        "section_slug": "logos",
                        "evidence_text": "Logo guidance",
                        "attributes": {"role": "primary"},
                        "confidence": 0.9,
                    }
                ],
            }
            result.raw_response = {"id": f"resp_window_{index + 1}"}
            fake_results.append(result)

        fake_extractor = mock.Mock()
        fake_extractor.extract_entities.side_effect = fake_results

        with mock.patch.object(stage_11_see, "get_openai_entity_extractor", return_value=fake_extractor):
            stage_11_see.run(self.ctx)

        manifest = read_json(self.ctx.manifest_path(11))
        entities = read_json(self.ctx.workspace_path("entities.json"))
        self.assertEqual(fake_extractor.extract_entities.call_count, 3)
        self.assertEqual(manifest["data"]["extraction_method"], "openai-section-window")
        self.assertEqual(entities["entity_count"], 3)
        self.assertTrue(self.ctx.workspace_path("entity_extraction", "openai_entities_003.response.json").exists())

    def test_stage_11_see_preserves_successful_openai_chunks_when_later_chunk_fails(self) -> None:
        self._seed_text_and_category()
        pages = []
        for page_number in range(1, 15):
            pages.append(
                {
                    "page_number": page_number,
                    "text": f"Page {page_number} content.",
                    "char_count": 16,
                    "extraction_confidence": "high",
                }
            )
        pages[3]["text"] = "LOGOS\n\nDo not stretch the logo."
        pages[7]["text"] = "DESIGN ELEMENTS\n\nAlways keep typography consistent."
        write_validated_json(
            self.ctx.workspace_path("extracted", "text_pages.json"),
            {
                "document_id": self.ctx.document_id,
                "page_count": len(pages),
                "pages": pages,
            },
            self.ctx.schema_root,
            "text_pages.schema.json",
        )
        categorisation = read_json(self.ctx.workspace_path("categorisation.json"))
        categorisation["primary_type"] = "brand-book"
        categorisation["document_title"] = "Disney MAGIKIT"
        write_validated_json(
            self.ctx.workspace_path("categorisation.json"),
            categorisation,
            self.ctx.schema_root,
            "categorisation.schema.json",
        )
        write_json(
            self.ctx.workspace_path("extracted", "llm_pages", "page_03.json"),
            {
                "page_number": 3,
                "text": "CONTENTS",
                "extraction_confidence": "high",
                "blocks": [
                    {"kind": "heading", "markdown": "CONTENTS"},
                    {"kind": "bullet_list", "markdown": "- Logos 4\n- Design elements 8"},
                ],
                "visual_elements": [],
            },
        )

        fake_result = mock.Mock()
        fake_result.parsed = {
            "domain": "brand-book",
            "reasoning": "Logos section.",
            "entities": [
                {
                    "entity_type": "logo",
                    "entity_name": "Disney logo",
                    "page_number": 4,
                    "section_slug": "logos",
                    "evidence_text": "Logo guidance",
                    "attributes": {"role": "primary"},
                    "confidence": 0.9,
                }
            ],
        }
        fake_result.raw_response = {"id": "resp_keep"}
        fake_extractor = mock.Mock()
        fake_extractor.extract_entities.side_effect = [fake_result, RuntimeError("boom"), RuntimeError("boom")]

        with mock.patch.object(stage_11_see, "get_openai_entity_extractor", return_value=fake_extractor):
            stage_11_see.run(self.ctx)

        manifest = read_json(self.ctx.manifest_path(11))
        entities = read_json(self.ctx.workspace_path("entities.json"))
        self.assertEqual(manifest["data"]["extraction_method"], "hybrid-section-window")
        self.assertEqual(manifest["data"]["openai_chunk_count"], 1)
        self.assertEqual(manifest["data"]["heuristic_chunk_count"], 2)
        self.assertEqual(manifest["data"]["extractor"], "see-hybrid-v1")
        self.assertTrue(any(entity["extractor"] == "see-openai-v1" for entity in entities["entities"]))
        self.assertTrue(any(entity["extractor"] == "see-heuristic-v1" for entity in entities["entities"]))
        self.assertTrue(any(entity["confidence_band"] == "high" for entity in entities["entities"]))
        self.assertTrue(any(entity["confidence_band"] == "medium" for entity in entities["entities"]))

    def test_stage_11_see_backfills_confidence_band_before_writing_entities(self) -> None:
        self._seed_text_and_category()
        categorisation = read_json(self.ctx.workspace_path("categorisation.json"))
        categorisation["primary_type"] = "brand-book"
        categorisation["document_title"] = "Currie & Brown"
        write_validated_json(
            self.ctx.workspace_path("categorisation.json"),
            categorisation,
            self.ctx.schema_root,
            "categorisation.schema.json",
        )

        fake_result = mock.Mock()
        fake_result.parsed = {
            "domain": "brand-book",
            "reasoning": "Visual identity guidance.",
            "entities": [
                {
                    "entity_id": "logo-primary",
                    "entity_type": "logo",
                    "entity_name": "Primary Logo",
                    "page_number": 1,
                    "section_slug": "brand-guidelines",
                    "evidence_text": "Primary logo usage",
                    "attributes": {"role": "primary"},
                    "confidence": 0.91,
                    "confidence_band": "high",
                    "extractor": "see-openai-v1",
                }
            ],
        }
        fake_result.raw_response = {"id": "resp_stage11_stable"}
        fake_extractor = mock.Mock()
        fake_extractor.extract_entities.return_value = fake_result

        original_normalise = stage_11_see._normalise_llm_entities

        def strip_band(*args: object, **kwargs: object) -> list[dict[str, object]]:
            normalized = original_normalise(*args, **kwargs)
            normalized[0].pop("confidence_band", None)
            return normalized

        with mock.patch.object(stage_11_see, "get_openai_entity_extractor", return_value=fake_extractor):
            with mock.patch.object(stage_11_see, "_normalise_llm_entities", side_effect=strip_band):
                stage_11_see.run(self.ctx)

        entities = read_json(self.ctx.workspace_path("entities.json"))
        self.assertEqual(entities["entities"][0]["confidence_band"], "high")


if __name__ == "__main__":
    unittest.main()
