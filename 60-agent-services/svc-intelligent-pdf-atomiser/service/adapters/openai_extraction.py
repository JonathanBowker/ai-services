"""OpenAI-backed extraction and categorisation helpers for the workflow."""

from __future__ import annotations

import base64
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from service.state.common import PipelineContext, PipelineError, get_logger, load_config, validate_simple_schema

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - exercised when SDK is not installed
    OpenAI = None


LLM_PAGE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["page_number", "text", "extraction_confidence", "blocks", "visual_elements"],
    "properties": {
        "page_number": {"type": "integer"},
        "text": {"type": "string"},
        "extraction_confidence": {"type": "string"},
        "blocks": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["kind", "markdown"],
                "properties": {
                    "kind": {"type": "string"},
                    "markdown": {"type": "string"},
                },
            },
        },
        "visual_elements": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["type_hint", "summary", "caption"],
                "properties": {
                    "type_hint": {"type": "string"},
                    "summary": {"type": "string"},
                    "caption": {"type": "string"},
                },
            },
        },
    },
}

LLM_CATEGORISATION_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["primary_type", "sub_categories", "confidence", "reasoning", "document_title"],
    "properties": {
        "primary_type": {"type": "string"},
        "sub_categories": {
            "type": "array",
            "items": {"type": "string"},
        },
        "confidence": {"type": "number"},
        "reasoning": {"type": "string"},
        "document_title": {"type": "string"},
    },
}

LLM_ENTITY_EXTRACTION_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["domain", "reasoning", "entities"],
    "properties": {
        "domain": {"type": "string"},
        "reasoning": {"type": "string"},
        "entities": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["entity_type", "entity_name", "page_number", "section_slug", "evidence_text", "attributes", "confidence"],
                "properties": {
                    "entity_type": {"type": "string"},
                    "entity_name": {"type": "string"},
                    "page_number": {"type": "integer"},
                    "section_slug": {"type": "string"},
                    "evidence_text": {"type": "string"},
                    "attributes": {
                        "type": "object",
                        "additionalProperties": False,
                        "required": ["trigger", "role", "unit", "category", "notes"],
                        "properties": {
                            "trigger": {"type": ["string", "null"]},
                            "role": {"type": ["string", "null"]},
                            "unit": {"type": ["string", "null"]},
                            "category": {"type": ["string", "null"]},
                            "notes": {"type": ["string", "null"]},
                        },
                    },
                    "confidence": {"type": "number"},
                },
            },
        },
    },
}

DOMAIN_ENTITY_GUIDANCE: dict[str, str] = {
    "brand-book": (
        "Focus on brand-system entities such as logo, typography, iconography, color-palette, "
        "tone-of-voice, imagery-style, layout-rule, graphic-language, co-branding, motion, "
        "approval-rule, verbal-guideline, must-do, must-not-do, recommended, or prohibited. "
        "When you see explicit rules like 'Do not stretch the logo' or 'Always keep clearspace', "
        "extract them as must-not-do or must-do entities rather than burying them inside generic notes."
    ),
    "grain-analysis-report": (
        "Focus on agronomy and lab-result entities such as crop, field, sample, protein, yield, "
        "nutrient, nutrient-offtake, benchmark, critical-value, interpretation, or variety."
    ),
    "questionnaire": (
        "Focus on business-integrity entities such as beneficial-owner, jurisdiction, sanctions, "
        "control-area, counterparty, risk-area, approval, or declaration."
    ),
    "clearance-in-principle": (
        "Focus on approval and underwriting entities such as approval, condition, lender, applicant, "
        "product, threshold, or clearance-in-principle."
    ),
    "policy": (
        "Focus on policy and governance entities such as obligation, control-area, responsibility, "
        "exception, approval, policy-scope, or definition."
    ),
    "report": (
        "Focus on stable report entities such as report-subject, metric, chart-topic, table-topic, "
        "finding, benchmark, recommendation, or survey-subject."
    ),
}


@dataclass
class PageExtractionResult:
    """Parsed structured page extraction plus the raw API response."""
    parsed: dict[str, Any]
    raw_response: dict[str, Any]


@dataclass
class DocumentCategorizationResult:
    """Parsed structured categorisation plus the raw API response."""
    parsed: dict[str, Any]
    raw_response: dict[str, Any]


@dataclass
class EntityExtractionResult:
    """Parsed structured entity extraction plus the raw API response."""
    parsed: dict[str, Any]
    raw_response: dict[str, Any]


def _bool_env(name: str) -> bool:
    """Interpret common truthy environment-variable values."""
    value = os.getenv(name, "").strip().lower()
    return value in {"1", "true", "yes", "on"}


def _response_text(response: Any) -> str:
    """Return response text or raise a workflow-friendly error."""
    if getattr(response, "status", None) == "incomplete":
        reason = getattr(getattr(response, "incomplete_details", None), "reason", "unknown")
        raise PipelineError(f"OpenAI response incomplete: {reason}")
    text = getattr(response, "output_text", "") or ""
    if text:
        return text
    raise PipelineError("OpenAI response did not include output_text")


class OpenAIPageExtractor:
    """Wrap OpenAI Responses API calls for page-level screenshot extraction."""
    def __init__(self, ctx: PipelineContext, config: dict[str, Any], api_key: str) -> None:
        if OpenAI is None:
            raise PipelineError("OpenAI SDK is not installed")
        self.ctx = ctx
        self.config = config
        self.client = OpenAI(api_key=api_key, timeout=float(config.get("timeout_seconds", 120)))
        self.logger = get_logger()

    @property
    def model(self) -> str:
        return os.getenv("OPENAI_STAGE3_MODEL", self.config.get("model", "gpt-5"))

    @property
    def max_output_tokens(self) -> int:
        return int(self.config.get("max_output_tokens", 4000))

    @property
    def retry_max_output_tokens(self) -> int:
        return int(self.config.get("retry_max_output_tokens", 16000))

    @property
    def max_support_text_chars(self) -> int:
        return int(self.config.get("max_support_text_chars", 4000))

    def _encode_image(self, image_path: Path) -> str:
        """Base64-encode a screenshot for inline API submission."""
        return base64.b64encode(image_path.read_bytes()).decode("utf-8")

    def _prompt(self, page_number: int, support_text: str) -> str:
        """Build the extraction prompt for a single page screenshot."""
        support_block = support_text.strip() or "No reliable library-extracted text was available for this page."
        if len(support_block) > self.max_support_text_chars:
            support_block = support_block[: self.max_support_text_chars].rstrip() + "\n\n[truncated]"
        return (
            f"You are extracting page {page_number} from a PDF screenshot.\n"
            "Return faithful page text only. Preserve reading order, paragraph boundaries, headings, bullets, numbered lists, tables, and visible labels.\n"
            "Do not hallucinate hidden text. If uncertain, omit rather than invent.\n"
            "Build a blocks array that preserves layout using markdown-ready chunks.\n"
            "Use block kinds such as heading, paragraph, bullet_list, numbered_list, table, quote, code, or other.\n"
            "Each block.markdown must already be valid markdown for that block.\n"
            "Preserve blank lines between paragraphs and between distinct blocks.\n"
            "For bullet and numbered lists, keep the actual list markers in block.markdown.\n"
            "For tables, return a GitHub-flavored markdown table when the structure is readable; otherwise use a fenced code block.\n"
            "The top-level text field should be the readable plain-text reconstruction of the page, with blank lines between paragraphs or blocks.\n"
            "Also list visible non-decorative visual elements in reading order.\n"
            "Use type_hint values such as photo, chart, diagram, table, logo, signature, stamp, screenshot, illustration, or image.\n"
            "Supporting PDF-native text for grounding follows. It may be incomplete or poorly ordered:\n"
            f"{support_block}"
        )

    def _create_response(self, image_url: str, prompt: str, max_output_tokens: int) -> Any:
        """Submit one structured extraction request to the Responses API."""
        return self.client.responses.create(
            model=self.model,
            input=[
                {
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": prompt},
                        {"type": "input_image", "image_url": image_url},
                    ],
                }
            ],
            text={
                "format": {
                    "type": "json_schema",
                    "name": "pdf_page_extraction",
                    "schema": LLM_PAGE_SCHEMA,
                    "strict": True,
                }
            },
            max_output_tokens=max_output_tokens,
        )

    def _repair_json(self, broken_text: str) -> dict[str, Any]:
        """Ask the model to repair malformed extraction JSON once."""
        repair_response = self.client.responses.create(
            model=self.model,
            input=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": (
                                "Repair the following JSON so it matches the requested schema exactly. "
                                "Return only valid JSON.\n"
                                f"{broken_text}"
                            ),
                        }
                    ],
                }
            ],
            text={
                "format": {
                    "type": "json_schema",
                    "name": "pdf_page_extraction_repair",
                    "schema": LLM_PAGE_SCHEMA,
                    "strict": True,
                }
            },
            max_output_tokens=self.max_output_tokens,
        )
        repaired = json.loads(self._response_text(repair_response))
        validate_simple_schema(repaired, LLM_PAGE_SCHEMA)
        return repaired

    def extract_page(self, image_path: Path, page_number: int, support_text: str) -> PageExtractionResult:
        """Extract one screenshot page into structured markdown-aware JSON."""
        image_url = f"data:image/png;base64,{self._encode_image(image_path)}"
        prompt = self._prompt(page_number, support_text)
        max_output_tokens = self.max_output_tokens
        response = None
        self.logger.info("Requesting OpenAI extraction for page %s", page_number)

        while True:
            response = self._create_response(image_url, prompt, max_output_tokens)
            if getattr(response, "status", None) != "incomplete":
                break

            reason = getattr(getattr(response, "incomplete_details", None), "reason", "unknown")
            if reason != "max_output_tokens" or max_output_tokens >= self.retry_max_output_tokens:
                break

            next_budget = min(max_output_tokens * 2, self.retry_max_output_tokens)
            self.logger.warning(
                "OpenAI response for page %s hit max_output_tokens=%s; retrying with %s",
                page_number,
                max_output_tokens,
                next_budget,
            )
            max_output_tokens = next_budget

        raw_text = _response_text(response)
        try:
            parsed = json.loads(raw_text)
        except json.JSONDecodeError:
            self.logger.warning("OpenAI returned malformed JSON for page %s; attempting one repair pass", page_number)
            parsed = self._repair_json(raw_text)

        validate_simple_schema(parsed, LLM_PAGE_SCHEMA)
        self.logger.info("Completed OpenAI extraction for page %s", page_number)
        raw_response = response.model_dump(mode="json") if hasattr(response, "model_dump") else {"output_text": raw_text}
        return PageExtractionResult(parsed=parsed, raw_response=raw_response)


class OpenAIDocumentCategorizer:
    """Wrap OpenAI Responses API calls for document categorisation refinement."""
    def __init__(self, ctx: PipelineContext, config: dict[str, Any], api_key: str) -> None:
        if OpenAI is None:
            raise PipelineError("OpenAI SDK is not installed")
        self.ctx = ctx
        self.config = config
        self.client = OpenAI(api_key=api_key, timeout=float(config.get("timeout_seconds", 120)))
        self.logger = get_logger()

    @property
    def model(self) -> str:
        return os.getenv("OPENAI_STAGE4_MODEL", self.config.get("categorisation_model", self.config.get("model", "gpt-5")))

    @property
    def max_input_chars(self) -> int:
        return int(self.config.get("categorisation_max_input_chars", 12000))

    @property
    def max_output_tokens(self) -> int:
        return int(self.config.get("categorisation_max_output_tokens", 1200))

    def _prompt(self, document_title: str, document_text: str) -> str:
        """Build the categorisation prompt from the current title and text excerpt."""
        excerpt = document_text.strip() or "No extracted text was available for this document."
        if len(excerpt) > self.max_input_chars:
            excerpt = excerpt[: self.max_input_chars].rstrip() + "\n\n[truncated]"
        return (
            "Classify this document by its primary business/document type.\n"
            "Return machine-friendly kebab-case for primary_type and sub_categories.\n"
            "Prefer an established type when the document clearly fits one, but if it does not, invent the most specific stable kebab-case category.\n"
            "Sub-categories should be 1 to 3 concise kebab-case tags.\n"
            "Confidence must be a number between 0 and 1.\n"
            "Reasoning must be one short sentence.\n"
            "Provide a cleaned human-readable document_title from the content, avoiding generic labels like confidential unless that is truly the title.\n"
            f"Current extracted title: {document_title}\n\n"
            "Document excerpt:\n"
            f"{excerpt}"
        )

    def classify_document(self, document_title: str, document_text: str) -> DocumentCategorizationResult:
        """Refine a document category from extracted text using structured output."""
        prompt = self._prompt(document_title, document_text)
        self.logger.info("Requesting OpenAI fallback categorisation")
        response = self.client.responses.create(
            model=self.model,
            input=[
                {
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": prompt},
                    ],
                }
            ],
            text={
                "format": {
                    "type": "json_schema",
                    "name": "document_categorisation",
                    "schema": LLM_CATEGORISATION_SCHEMA,
                    "strict": True,
                }
            },
            max_output_tokens=self.max_output_tokens,
        )

        raw_text = _response_text(response)
        parsed = json.loads(raw_text)
        validate_simple_schema(parsed, LLM_CATEGORISATION_SCHEMA)

        parsed["primary_type"] = parsed["primary_type"].strip()
        parsed["sub_categories"] = [tag.strip() for tag in parsed["sub_categories"] if tag.strip()]
        parsed["document_title"] = parsed["document_title"].strip() or document_title
        parsed["confidence"] = max(0.0, min(float(parsed["confidence"]), 1.0))

        if not parsed["sub_categories"]:
            parsed["sub_categories"] = ["uncategorised"]

        self.logger.info("Completed OpenAI fallback categorisation")
        raw_response = response.model_dump(mode="json") if hasattr(response, "model_dump") else {"output_text": raw_text}
        return DocumentCategorizationResult(parsed=parsed, raw_response=raw_response)


class OpenAIEntityExtractor:
    """Wrap OpenAI Responses API calls for stage-11 entity extraction."""
    def __init__(self, ctx: PipelineContext, config: dict[str, Any], api_key: str) -> None:
        if OpenAI is None:
            raise PipelineError("OpenAI SDK is not installed")
        self.ctx = ctx
        self.config = config
        self.client = OpenAI(api_key=api_key, timeout=float(config.get("timeout_seconds", 120)))
        self.logger = get_logger()

    @property
    def model(self) -> str:
        return os.getenv("OPENAI_STAGE11_MODEL", self.config.get("entity_extraction_model", self.config.get("categorisation_model", "gpt-5-mini")))

    @property
    def max_input_chars(self) -> int:
        return int(self.config.get("entity_extraction_max_input_chars", 16000))

    @property
    def max_output_tokens(self) -> int:
        return int(self.config.get("entity_extraction_max_output_tokens", 2200))

    @property
    def retry_max_output_tokens(self) -> int:
        return int(self.config.get("entity_extraction_retry_max_output_tokens", 6000))

    def _domain_guidance(self, domain: str) -> str:
        """Return domain-specific extraction guidance for the prompt."""
        return DOMAIN_ENTITY_GUIDANCE.get(
            domain,
            "Extract stable, reusable domain entities that would help downstream search, linking, or knowledge graph mapping.",
        )

    def _pages_excerpt(self, pages: list[dict[str, object]]) -> str:
        """Build a page-labelled document excerpt within the configured token budget."""
        chunks: list[str] = []
        for page in pages:
            page_number = int(page["page_number"])
            text = str(page.get("text", "")).strip()
            if not text:
                continue
            chunks.append(f"[Page {page_number}]\n{text}")
        excerpt = "\n\n".join(chunks).strip() or "No extracted text was available for this document."
        if len(excerpt) > self.max_input_chars:
            excerpt = excerpt[: self.max_input_chars].rstrip() + "\n\n[truncated]"
        return excerpt

    def _prompt(self, document_title: str, domain: str, section_slug: str, pages: list[dict[str, object]]) -> str:
        """Build the entity-extraction prompt from document context and page text."""
        return (
            "Extract domain-aware entities from this atomised PDF text.\n"
            f"Document title: {document_title}\n"
            f"Document domain: {domain}\n"
            f"Default section slug: {section_slug}\n"
            f"{self._domain_guidance(domain)}\n"
            "Return only entities clearly supported by the provided text.\n"
            "Use stable kebab-case entity_type values.\n"
            "entity_name should be human-readable.\n"
            "page_number must point to the page where the evidence appears.\n"
            "section_slug should be a stable kebab-case section label; reuse the default section slug when no better section name is obvious.\n"
            "evidence_text should be a short verbatim excerpt from the document.\n"
            "attributes should contain only small grounded fields such as trigger, role, unit, category, or notes.\n"
            "confidence must be a number between 0 and 1.\n"
            "Do not invent ontology links.\n"
            "If no strong entities exist, return an empty entities array.\n\n"
            "Document text:\n"
            f"{self._pages_excerpt(pages)}"
        )

    def extract_entities(
        self,
        document_title: str,
        domain: str,
        section_slug: str,
        pages: list[dict[str, object]],
    ) -> EntityExtractionResult:
        """Extract structured domain entities from text pages using the Responses API."""
        prompt = self._prompt(document_title, domain, section_slug, pages)
        self.logger.info("Requesting OpenAI stage-11 entity extraction for domain=%s", domain)
        max_output_tokens = self.max_output_tokens
        response = None
        while True:
            response = self.client.responses.create(
                model=self.model,
                input=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "input_text", "text": prompt},
                        ],
                    }
                ],
                text={
                    "format": {
                        "type": "json_schema",
                        "name": "document_entity_extraction",
                        "schema": LLM_ENTITY_EXTRACTION_SCHEMA,
                        "strict": True,
                    }
                },
                max_output_tokens=max_output_tokens,
            )
            if getattr(response, "status", None) != "incomplete":
                break

            reason = getattr(getattr(response, "incomplete_details", None), "reason", "unknown")
            if reason != "max_output_tokens" or max_output_tokens >= self.retry_max_output_tokens:
                break

            next_budget = min(max_output_tokens * 2, self.retry_max_output_tokens)
            self.logger.warning(
                "OpenAI stage-11 extraction hit max_output_tokens=%s; retrying with %s",
                max_output_tokens,
                next_budget,
            )
            max_output_tokens = next_budget

        raw_text = _response_text(response)
        parsed = json.loads(raw_text)
        validate_simple_schema(parsed, LLM_ENTITY_EXTRACTION_SCHEMA)
        parsed["domain"] = str(parsed["domain"]).strip() or domain
        parsed["reasoning"] = str(parsed["reasoning"]).strip()

        normalized_entities: list[dict[str, Any]] = []
        for entity in parsed["entities"]:
            normalized_entities.append(
                {
                    "entity_type": str(entity["entity_type"]).strip(),
                    "entity_name": str(entity["entity_name"]).strip(),
                    "page_number": int(entity["page_number"]),
                    "section_slug": str(entity["section_slug"]).strip() or section_slug,
                    "evidence_text": str(entity["evidence_text"]).strip(),
                    "attributes": dict(entity.get("attributes", {})),
                    "confidence": max(0.0, min(float(entity["confidence"]), 1.0)),
                }
            )
        parsed["entities"] = normalized_entities

        self.logger.info("Completed OpenAI stage-11 entity extraction with %s entities", len(normalized_entities))
        raw_response = response.model_dump(mode="json") if hasattr(response, "model_dump") else {"output_text": raw_text}
        return EntityExtractionResult(parsed=parsed, raw_response=raw_response)


def get_openai_page_extractor(ctx: PipelineContext) -> OpenAIPageExtractor | None:
    """Return a configured page extractor when stage 3 OpenAI use is enabled."""
    if _bool_env("PDF_PARSER_DISABLE_OPENAI_STAGE3"):
        return None

    config = load_config(ctx, "openai")
    if not config.get("enabled", True):
        return None
    if OpenAI is None:
        return None

    api_key_env = config.get("api_key_env", "OPENAI_API_KEY")
    api_key = os.getenv(api_key_env, "").strip()
    if not api_key:
        return None

    return OpenAIPageExtractor(ctx, config, api_key)


def get_openai_document_categorizer(ctx: PipelineContext) -> OpenAIDocumentCategorizer | None:
    """Return a configured categorizer when stage 4 OpenAI use is enabled."""
    if _bool_env("PDF_PARSER_DISABLE_OPENAI_STAGE4"):
        return None

    config = load_config(ctx, "openai")
    if not config.get("enabled", True):
        return None
    if not config.get("categorisation_enabled", True):
        return None
    if OpenAI is None:
        return None

    api_key_env = config.get("api_key_env", "OPENAI_API_KEY")
    api_key = os.getenv(api_key_env, "").strip()
    if not api_key:
        return None

    return OpenAIDocumentCategorizer(ctx, config, api_key)


def get_openai_entity_extractor(ctx: PipelineContext) -> OpenAIEntityExtractor | None:
    """Return a configured entity extractor when stage 11 OpenAI use is enabled."""
    if _bool_env("PDF_PARSER_DISABLE_OPENAI_STAGE11"):
        return None

    config = load_config(ctx, "openai")
    if not config.get("enabled", True):
        return None
    if not config.get("entity_extraction_enabled", True):
        return None
    if OpenAI is None:
        return None

    api_key_env = config.get("api_key_env", "OPENAI_API_KEY")
    api_key = os.getenv(api_key_env, "").strip()
    if not api_key:
        return None

    return OpenAIEntityExtractor(ctx, config, api_key)
