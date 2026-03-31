"""Stage 11: perform smart entity extraction across supported document domains."""

from __future__ import annotations

import re
from pathlib import Path

from service.state.common import (
    PipelineContext,
    bundle_zip,
    copy_file,
    get_logger,
    load_config,
    read_json,
    relative_to,
    slugify,
    write_json,
    write_stage_manifest,
    write_validated_json,
)
from service.adapters.openai_extraction import get_openai_entity_extractor


STAGE_NUMBER = 11
STAGE_NAME = "smart_entity_extraction"
BRANDO_CONTEXT = {
    "schema": "https://schema.org/",
    "brando": "https://brandoschema.com/",
}

DOMAIN_RULES: dict[str, list[tuple[str, str, str]]] = {
    "brand-book": [
        ("logo", "logo", "Logo"),
        ("typography", "typography", "Typography"),
        ("iconography", "iconography", "Iconography"),
        ("icons", "iconography", "Icons"),
        ("colour", "color-palette", "Colour"),
        ("color", "color-palette", "Color"),
        ("tone of voice", "tone-of-voice", "Tone of Voice"),
        ("photography", "imagery-style", "Photography"),
        ("layout", "layout-rule", "Layout"),
        ("graphic language", "graphic-language", "Graphic Language"),
    ],
    "grain-analysis-report": [
        ("grain yield", "yield-metric", "Grain Yield"),
        ("protein", "protein-metric", "Protein"),
        ("nutrient", "nutrient-metric", "Nutrient"),
        ("offtake", "nutrient-offtake", "Nutrient Offtake"),
        ("field name", "field-identifier", "Field Name"),
    ],
    "questionnaire": [
        ("beneficial owner", "beneficial-owner", "Beneficial Owner"),
        ("jurisdiction", "jurisdiction", "Jurisdiction"),
        ("sanctions", "risk-area", "Sanctions"),
        ("anti-bribery", "control-area", "Anti-Bribery"),
        ("compliance", "control-area", "Compliance"),
    ],
    "clearance-in-principle": [
        ("approval", "approval", "Approval"),
        ("condition", "condition", "Condition"),
        ("clearance in principle", "clearance-in-principle", "Clearance in Principle"),
    ],
    "policy": [
        ("compliance", "control-area", "Compliance"),
        ("responsibilities", "responsibility", "Responsibilities"),
        ("approval", "approval", "Approval"),
        ("definitions", "definition-set", "Definitions"),
    ],
    "report": [
        ("report", "report-subject", "Report"),
        ("analysis", "analysis-subject", "Analysis"),
        ("survey", "survey-subject", "Survey"),
    ],
}
SECTION_CHUNK_MIN_PAGES = 12
PAGE_WINDOW_SIZE = 6


def _brando_registry(ctx: PipelineContext) -> dict[str, dict[str, object]]:
    """Load the canonical BrandoSchema entity registry."""
    return dict(load_config(ctx, "brando_entities").get("entities", {}))


def _brando_entry(ctx: PipelineContext, entity_type: str) -> dict[str, object] | None:
    """Return one canonical BrandoSchema registry entry when present."""
    return _brando_registry(ctx).get(entity_type)


def _evidence_slice(text: str, needle: str, max_length: int = 220) -> str:
    """Return a small snippet centered around a matched entity trigger."""
    lowered = text.lower()
    start = lowered.find(needle.lower())
    if start == -1:
        return text[:max_length].strip()
    end = min(len(text), start + max_length)
    return text[start:end].strip()


def _load_llm_pages(ctx: PipelineContext) -> list[dict[str, object]]:
    """Load saved per-page LLM extraction files when available."""
    llm_dir = ctx.workspace_path("extracted", "llm_pages")
    if not llm_dir.exists():
        return []

    pages: list[dict[str, object]] = []
    for page_path in sorted(llm_dir.glob("page_*.json")):
        if page_path.name.endswith(".response.json"):
            continue
        pages.append(read_json(page_path))
    return pages


def _extract_page_number(text: str) -> int | None:
    """Return the trailing page number from a contents line when present."""
    match = re.search(r"(\d+)\s*$", text)
    if not match:
        return None
    return int(match.group(1))


def _top_level_toc_sections(llm_pages: list[dict[str, object]], page_count: int) -> list[dict[str, object]]:
    """Parse top-level sections from a CONTENTS page bullet list when available."""
    contents_page = next(
        (
            page
            for page in llm_pages
            if any(str(block.get("markdown", "")).strip().upper() == "CONTENTS" for block in page.get("blocks", []))
        ),
        None,
    )
    if not contents_page:
        return []

    bullet_block = next((block for block in contents_page.get("blocks", []) if block.get("kind") == "bullet_list"), None)
    if not bullet_block:
        return []

    starts: list[dict[str, object]] = []
    for raw_line in str(bullet_block.get("markdown", "")).splitlines():
        if not raw_line.startswith("- "):
            continue
        if raw_line.startswith("  - "):
            continue
        line = raw_line[2:].strip()
        page_number = _extract_page_number(line)
        if page_number is None:
            continue
        title = re.sub(r"\s+\d+\s*$", "", line).strip()
        if not title:
            continue
        starts.append(
            {
                "title": title,
                "section_slug": slugify(title, "section"),
                "page_start": page_number,
            }
        )

    if not starts:
        return []

    sections: list[dict[str, object]] = []
    for index, section in enumerate(starts):
        next_start = starts[index + 1]["page_start"] if index + 1 < len(starts) else page_count + 1
        page_end = max(int(next_start) - 1, int(section["page_start"]))
        sections.append(
            {
                "title": section["title"],
                "section_slug": section["section_slug"],
                "page_range": [int(section["page_start"]), min(page_end, page_count)],
            }
        )
    return sections


def _page_chunks(pages: list[dict[str, object]], section_slug: str) -> list[dict[str, object]]:
    """Split pages into fixed-size windows when no better sectioning exists."""
    chunks: list[dict[str, object]] = []
    for start in range(0, len(pages), PAGE_WINDOW_SIZE):
        window = pages[start : start + PAGE_WINDOW_SIZE]
        start_page = int(window[0]["page_number"])
        end_page = int(window[-1]["page_number"])
        chunks.append(
            {
                "title": f"Pages {start_page}-{end_page}",
                "section_slug": f"{section_slug}-pages-{start_page:02d}-{end_page:02d}",
                "pages": window,
            }
        )
    return chunks


def _section_window_chunks(
    title: str,
    section_slug: str,
    pages: list[dict[str, object]],
) -> list[dict[str, object]]:
    """Subdivide one oversized section into page windows while retaining section identity."""
    chunks: list[dict[str, object]] = []
    for start in range(0, len(pages), PAGE_WINDOW_SIZE):
        window = pages[start : start + PAGE_WINDOW_SIZE]
        start_page = int(window[0]["page_number"])
        end_page = int(window[-1]["page_number"])
        chunks.append(
            {
                "title": f"{title} pages {start_page}-{end_page}",
                "section_slug": f"{section_slug}-pages-{start_page:02d}-{end_page:02d}",
                "pages": window,
            }
        )
    return chunks


def _stage11_chunks(
    domain: str,
    text_pages: list[dict[str, object]],
    llm_pages: list[dict[str, object]],
    section_slug: str,
) -> tuple[list[dict[str, object]], str]:
    """Choose section-aware, section-window, or page-window chunks for stage-11 extraction."""
    if domain == "brand-book" and len(text_pages) >= SECTION_CHUNK_MIN_PAGES and llm_pages:
        sections = _top_level_toc_sections(llm_pages, len(text_pages))
        if sections:
            chunks: list[dict[str, object]] = []
            chunk_mode = "section"
            for section in sections:
                start_page, end_page = section["page_range"]
                pages = [page for page in text_pages if start_page <= int(page["page_number"]) <= end_page]
                if not pages:
                    continue
                if len(pages) > PAGE_WINDOW_SIZE:
                    chunk_mode = "section-window"
                    chunks.extend(_section_window_chunks(str(section["title"]), str(section["section_slug"]), pages))
                else:
                    chunks.append(
                        {
                            "title": section["title"],
                            "section_slug": section["section_slug"],
                            "pages": pages,
                        }
                    )
            if chunks:
                return chunks, chunk_mode

    if len(text_pages) > PAGE_WINDOW_SIZE:
        return _page_chunks(text_pages, section_slug), "page-window"

    return [{"title": section_slug.replace("-", " ").title(), "section_slug": section_slug, "pages": text_pages}], "single"


def _policy_attributes(entity_type: str, evidence_text: str) -> dict[str, object]:
    """Return simple rule metadata for required/prohibited entity types."""
    evidence_lower = evidence_text.lower()
    applies_to = None
    for candidate in ("logo", "typography", "colour", "color", "icon", "imagery", "layout", "graphic language", "tone of voice"):
        if candidate in evidence_lower:
            applies_to = candidate.replace(" ", "-")
            break
    polarity = "prohibited" if entity_type in {"must-not-do", "prohibited"} else "required"
    return {
        "trigger": None,
        "rule_polarity": polarity,
        "applies_to": applies_to,
    }


def _confidence_band(value: float) -> str:
    """Convert a numeric confidence score into a stable human-readable band."""
    if value >= 0.85:
        return "high"
    if value >= 0.65:
        return "medium"
    return "low"


def _extract_rule_entities(domain: str, pages: list[dict[str, object]], section_slug: str) -> list[dict[str, object]]:
    """Extract imperative rule entities from page lines for heuristic fallback mode."""
    if domain not in {"brand-book", "policy", "questionnaire", "clearance-in-principle"}:
        return []

    entities: list[dict[str, object]] = []
    seen: set[tuple[str, str, int]] = set()
    negative_prefixes = ("do not ", "don't ", "never ", "must not ", "avoid ", "no ")
    positive_prefixes = ("must ", "always ", "ensure ", "use ", "apply ", "keep ")

    for page in pages:
        page_number = int(page["page_number"])
        for line in str(page.get("text", "")).splitlines():
            normalized_line = " ".join(line.strip().split())
            lowered = normalized_line.lower()
            if len(normalized_line) < 12:
                continue

            entity_type = None
            if lowered.startswith(negative_prefixes):
                entity_type = "must-not-do"
            elif lowered.startswith(positive_prefixes):
                entity_type = "must-do"

            if entity_type is None:
                continue

            entity_name = normalized_line[:120]
            dedupe_key = (entity_type, entity_name, page_number)
            if dedupe_key in seen:
                continue
            seen.add(dedupe_key)
            entity = {
                "entity_id": slugify(f"{entity_type}-{entity_name}-{page_number}", "entity"),
                "entity_type": entity_type,
                "entity_name": entity_name,
                "domain": domain,
                "page_number": page_number,
                "section_slug": section_slug,
                "evidence_text": normalized_line,
                "attributes": _policy_attributes(entity_type, normalized_line),
                "confidence": 0.7,
                "confidence_band": _confidence_band(0.7),
                "extractor": "see-heuristic-v1",
            }
            entities.append(entity)

    return entities


def _canonical_entity_type(ctx: PipelineContext, entity_type: str) -> str:
    """Normalize entity-type variants through the canonical BrandoSchema registry."""
    normalized = slugify(entity_type, "entity")
    registry = _brando_registry(ctx)
    if normalized in registry:
        return normalized
    for canonical, entry in registry.items():
        aliases = {slugify(str(alias), "entity") for alias in entry.get("aliases", [])}
        if normalized in aliases:
            return canonical
    return normalized


def _apply_brando_link(ctx: PipelineContext, domain: str, entity: dict[str, object]) -> None:
    """Attach BrandoSchema linkage for brand-book entities when the registry supports it."""
    if domain != "brand-book":
        return
    entry = _brando_entry(ctx, str(entity["entity_type"]))
    if not entry:
        return
    linked_class = entry.get("linked_class")
    linked_property = entry.get("linked_property")
    if linked_class and linked_property:
        entity["linked_ontology"] = "BrandoSchema"
        entity["linked_class"] = str(linked_class)
        entity["linked_property"] = str(linked_property)


def _extract_entities(ctx: PipelineContext, domain: str, pages: list[dict[str, object]], section_slug: str) -> list[dict[str, object]]:
    """Extract simple domain-specific entities from page text using keyword rules."""
    rules = DOMAIN_RULES.get(domain, [])
    entities: list[dict[str, object]] = []
    seen: set[tuple[str, str, int]] = set()

    for page in pages:
        page_number = int(page["page_number"])
        text = str(page.get("text", ""))
        lowered = text.lower()
        for trigger, entity_type, entity_name in rules:
            if trigger not in lowered:
                continue
            dedupe_key = (entity_type, entity_name, page_number)
            if dedupe_key in seen:
                continue
            seen.add(dedupe_key)
            entity = {
                "entity_id": slugify(f"{entity_type}-{entity_name}-{page_number}", "entity"),
                "entity_type": entity_type,
                "entity_name": entity_name,
                "domain": domain,
                "page_number": page_number,
                "section_slug": section_slug,
                "evidence_text": _evidence_slice(text, trigger),
                "attributes": {"trigger": trigger},
                "confidence": 0.72,
                "confidence_band": _confidence_band(0.72),
                "extractor": "see-heuristic-v1",
            }
            _apply_brando_link(ctx, domain, entity)
            entities.append(entity)

    entities.extend(_extract_rule_entities(domain, pages, section_slug))
    for entity in entities:
        _apply_brando_link(ctx, domain, entity)
    return entities


def _normalise_llm_entities(
    ctx: PipelineContext,
    domain: str,
    section_slug: str,
    entities: list[dict[str, object]],
) -> list[dict[str, object]]:
    """Normalize LLM-returned entities into the shared stage-11 artifact shape."""
    normalized: list[dict[str, object]] = []
    seen: set[tuple[str, str, int]] = set()

    for entity in entities:
        entity_type = _canonical_entity_type(ctx, str(entity.get("entity_type", "")))
        entity_name = str(entity.get("entity_name", "")).strip() or entity_type.replace("-", " ").title()
        page_number = max(1, int(entity.get("page_number", 1)))
        dedupe_key = (entity_type, entity_name, page_number)
        if dedupe_key in seen:
            continue
        seen.add(dedupe_key)
        normalized_entity = {
            "entity_id": slugify(f"{entity_type}-{entity_name}-{page_number}", "entity"),
            "entity_type": entity_type,
            "entity_name": entity_name,
            "domain": domain,
            "page_number": page_number,
            "section_slug": slugify(str(entity.get("section_slug", "")).strip(), section_slug) or section_slug,
            "evidence_text": str(entity.get("evidence_text", "")).strip(),
            "attributes": dict(entity.get("attributes", {})),
            "confidence": round(max(0.0, min(float(entity.get("confidence", 0.75)), 1.0)), 3),
            "confidence_band": _confidence_band(round(max(0.0, min(float(entity.get("confidence", 0.75)), 1.0)), 3)),
            "extractor": str(entity.get("extractor", "see-openai-v1")),
        }
        if entity_type in {"must-do", "must-not-do", "recommended", "prohibited"}:
            normalized_entity["attributes"] = {
                **_policy_attributes(entity_type, normalized_entity["evidence_text"]),
                **normalized_entity["attributes"],
            }
        _apply_brando_link(ctx, domain, normalized_entity)
        normalized.append(normalized_entity)

    return normalized


def _stabilise_entities(
    ctx: PipelineContext,
    domain: str,
    section_slug: str,
    entities: list[dict[str, object]],
    default_extractor: str,
) -> list[dict[str, object]]:
    """Guarantee that final stage-11 entities satisfy the shared schema."""
    stabilized: list[dict[str, object]] = []
    seen: set[tuple[str, str, int]] = set()

    for entity in entities:
        entity_type = _canonical_entity_type(ctx, str(entity.get("entity_type", "entity")))
        entity_name = str(entity.get("entity_name", "")).strip() or entity_type.replace("-", " ").title()
        page_number = max(1, int(entity.get("page_number", 1)))
        dedupe_key = (entity_type, entity_name, page_number)
        if dedupe_key in seen:
            continue
        seen.add(dedupe_key)

        raw_attributes = entity.get("attributes", {})
        attributes = dict(raw_attributes) if isinstance(raw_attributes, dict) else {"value": raw_attributes}
        confidence = round(max(0.0, min(float(entity.get("confidence", 0.75)), 1.0)), 3)
        stabilized_entity = {
            "entity_id": str(entity.get("entity_id", "")).strip()
            or slugify(f"{entity_type}-{entity_name}-{page_number}", "entity"),
            "entity_type": entity_type,
            "entity_name": entity_name,
            "domain": domain,
            "page_number": page_number,
            "section_slug": slugify(str(entity.get("section_slug", "")).strip(), section_slug) or section_slug,
            "evidence_text": str(entity.get("evidence_text", "")).strip(),
            "attributes": attributes,
            "confidence": confidence,
            "confidence_band": str(entity.get("confidence_band") or _confidence_band(confidence)),
            "extractor": str(entity.get("extractor", default_extractor)),
        }
        if entity_type in {"must-do", "must-not-do", "recommended", "prohibited"}:
            stabilized_entity["attributes"] = {
                **_policy_attributes(entity_type, stabilized_entity["evidence_text"]),
                **stabilized_entity["attributes"],
            }
        _apply_brando_link(ctx, domain, stabilized_entity)
        stabilized.append(stabilized_entity)

    return stabilized


def _copy_into_package(ctx: PipelineContext, workspace_artifacts: dict[str, Path]) -> None:
    """Copy stage-11 artifacts into the existing package directory and rebuild the zip if present."""
    package_dir = ctx.output_path("package")
    if not package_dir.exists():
        return

    for source_path in workspace_artifacts.values():
        copy_file(source_path, package_dir / source_path.name)
    zip_path = ctx.output_path(f"{ctx.job_id}.zip")
    if zip_path.exists() and load_config(ctx, "output").get("zip_bundle", True):
        bundle_zip(package_dir, zip_path)


def _filename_brand_hint(input_pdf: Path) -> str:
    """Infer a brand-like name from the source filename when titles are generic."""
    value = input_pdf.stem.replace("_", " ")
    value = re.sub(r"\b20\d{2}\b", " ", value)
    value = re.sub(
        r"\b(brand guidelines|guidelines|brand book|brandbook|style guide|visual guidelines|visual identity)\b",
        " ",
        value,
        flags=re.IGNORECASE,
    )
    value = re.sub(r"[-()]+", " ", value)
    value = " ".join(value.split()).strip()
    return value


def _brand_name(ctx: PipelineContext, categorisation: dict[str, object]) -> str:
    """Choose the best available brand name from categorisation and filename signals."""
    issuing_body = str(categorisation.get("issuing_body", "")).strip()
    document_title = str(categorisation.get("document_title", "")).strip()
    filename_hint = _filename_brand_hint(ctx.input_pdf)
    generic_titles = {
        "brand guidelines",
        "guidelines",
        "brand book",
        "brand-book",
        "style guide",
        "visual guidelines",
    }
    if issuing_body and slugify(issuing_body) != slugify(document_title):
        return issuing_body
    if filename_hint and document_title.lower() in generic_titles:
        return filename_hint
    if document_title.lower() not in generic_titles:
        return document_title
    return filename_hint or issuing_body or document_title or "Unknown Brand"


def _summarise_evidence(entities: list[dict[str, object]], entity_type: str) -> str:
    """Join evidence snippets for one entity type into a single summary string."""
    snippets = [str(entity["evidence_text"]).strip() for entity in entities if entity["entity_type"] == entity_type]
    deduped: list[str] = []
    seen: set[str] = set()
    for snippet in snippets:
        normalized = " ".join(snippet.split())
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        deduped.append(normalized)
    return " | ".join(deduped)


def _evidence_snippets(entities: list[dict[str, object]], entity_types: set[str]) -> list[dict[str, object]]:
    """Return ordered, de-duplicated entity snippets for selected entity types."""
    snippets: list[dict[str, object]] = []
    seen: set[tuple[str, str]] = set()
    for entity in entities:
        entity_type = str(entity.get("entity_type", ""))
        if entity_type not in entity_types:
            continue
        evidence = " ".join(str(entity.get("evidence_text", "")).split()).strip()
        if not evidence:
            continue
        dedupe_key = (entity_type, evidence)
        if dedupe_key in seen:
            continue
        seen.add(dedupe_key)
        snippets.append(entity)
    return snippets


def _brand_policy_nodes(brand_id: str, brand_name: str, entities: list[dict[str, object]]) -> list[dict[str, object]]:
    """Build BrandoSchema policy nodes from extracted brand-rule entities."""
    nodes: list[dict[str, object]] = []
    seen_policy_ids: set[str] = set()

    for entity in entities:
        if entity.get("linked_property") != "brando:hasPolicy":
            continue
        policy_slug = slugify(str(entity.get("entity_id", "")), "policy")
        policy_id = f"{brand_id}/policy/{policy_slug}"
        if policy_id in seen_policy_ids:
            continue
        seen_policy_ids.add(policy_id)
        polarity = entity.get("attributes", {}).get("rule_polarity")
        applies_to = entity.get("attributes", {}).get("applies_to")
        description_parts = [str(entity["evidence_text"]).strip()]
        if polarity:
            description_parts.append(f"Rule polarity: {polarity}.")
        if applies_to:
            description_parts.append(f"Applies to: {applies_to}.")
        nodes.append(
            {
                "@id": policy_id,
                "@type": "brando:Policy",
                "schema:name": f"{brand_name} {entity['entity_name']}",
                "schema:description": " ".join(part for part in description_parts if part),
                "schema:identifier": entity["entity_id"],
            }
        )

    return nodes


def _brand_verbal_statement_nodes(
    brand_id: str,
    brand_name: str,
    verbal_id: str,
    entities: list[dict[str, object]],
) -> list[dict[str, object]]:
    """Build smaller linked verbal statement nodes instead of one oversized summary string."""
    nodes: list[dict[str, object]] = []
    for entity in _evidence_snippets(entities, {"tone-of-voice", "verbal-guideline"}):
        statement_slug = slugify(str(entity.get("entity_id", "")), "statement")
        statement_id = f"{brand_id}/verbal/statement/{statement_slug}"
        nodes.append(
            {
                "@id": statement_id,
                "@type": "schema:CreativeWork",
                "schema:isPartOf": {"@id": verbal_id},
                "schema:name": f"{brand_name} {entity['entity_name']}",
                "schema:description": str(entity["evidence_text"]).strip(),
                "schema:identifier": entity["entity_id"],
            }
        )
    return nodes


def _build_brand_graph(ctx: PipelineContext, categorisation: dict[str, object], entities: list[dict[str, object]]) -> dict[str, object] | None:
    """Build a BrandoSchema-shaped JSON-LD graph for brand-book documents."""
    if categorisation["primary_type"] != "brand-book" or not entities:
        return None

    brand_name = _brand_name(ctx, categorisation)
    brand_slug = slugify(brand_name, "brand")
    brand_id = f"https://brandoschema.com/instance/{ctx.document_id}/{brand_slug}"
    visual_id = f"{brand_id}/visual/default"
    verbal_id = f"{brand_id}/verbal/default"

    graph: list[dict[str, object]] = []
    brand_node: dict[str, object] = {
        "@id": brand_id,
        "@type": "brando:Brand",
        "schema:name": brand_name,
        "schema:identifier": ctx.document_id,
    }
    document_title = str(categorisation.get("document_title", "")).strip()
    if document_title and document_title != brand_name:
        brand_node["schema:alternateName"] = document_title

    visual_node: dict[str, object] | None = None
    if any(entity["entity_type"] in {"logo", "typography", "iconography", "color-palette", "imagery-style"} for entity in entities):
        visual_node = {
            "@id": visual_id,
            "@type": "Brando:VisualIdentity",
            "schema:name": f"{brand_name} core visual identity",
            "brando:brandName": brand_name,
        }
        colour_palette = _summarise_evidence(entities, "color-palette")
        typography = _summarise_evidence(entities, "typography")
        iconography = _summarise_evidence(entities, "iconography")
        imagery = _summarise_evidence(entities, "imagery-style")
        logo = _summarise_evidence(entities, "logo")
        usage_guidelines = [
            guideline
            for guideline in [
                _summarise_evidence(entities, "layout-rule"),
                _summarise_evidence(entities, "graphic-language"),
            ]
            if guideline
        ]
        if logo:
            visual_node["brando:logo"] = logo
        if colour_palette:
            visual_node["brando:colourPalette"] = colour_palette
        if typography:
            visual_node["brando:typography"] = typography
        if iconography:
            visual_node["brando:iconography"] = iconography
        if imagery:
            visual_node["brando:imageryStyles"] = imagery
        if usage_guidelines:
            visual_node["schema:description"] = " | ".join(usage_guidelines)
        brand_node["brando:usesVisual"] = {"@id": visual_id}
        graph.append(visual_node)

    verbal_node: dict[str, object] | None = None
    verbal_statement_nodes = _brand_verbal_statement_nodes(brand_id, brand_name, verbal_id, entities)
    tone_snippets = [
        " ".join(str(node["schema:description"]).split()).strip()
        for node in verbal_statement_nodes[:3]
        if str(node.get("schema:description", "")).strip()
    ]
    tone_of_voice = " | ".join(tone_snippets)
    if tone_of_voice or verbal_statement_nodes:
        verbal_node = {
            "@id": verbal_id,
            "@type": "Brando:VerbalIdentity",
            "schema:name": f"{brand_name} verbal identity",
        }
        if tone_of_voice:
            verbal_node["brando:toneOfVoice"] = tone_of_voice
        if verbal_statement_nodes:
            verbal_node["schema:hasPart"] = [{"@id": node["@id"]} for node in verbal_statement_nodes]
        brand_node["brando:usesVerbal"] = {"@id": verbal_id}
        graph.append(verbal_node)
        graph.extend(verbal_statement_nodes)

    policy_nodes = _brand_policy_nodes(brand_id, brand_name, entities)
    if policy_nodes:
        brand_node["brando:hasPolicy"] = [{"@id": policy["@id"]} for policy in policy_nodes]
        graph.extend(policy_nodes)

    graph.insert(0, brand_node)
    return {"@context": BRANDO_CONTEXT, "@graph": graph}


def run(ctx: PipelineContext) -> None:
    """Extract domain-aware entities and write a shared entities artifact."""
    categorisation = read_json(ctx.workspace_path("categorisation.json"))
    text_pages = read_json(ctx.workspace_path("extracted", "text_pages.json"))
    llm_pages = _load_llm_pages(ctx)

    domain = categorisation["primary_type"]
    section_slug = categorisation["detected_sections"][0]["section_slug"] if categorisation["detected_sections"] else "document"
    document_title = str(categorisation.get("document_title", ctx.input_pdf.stem))
    warnings: list[str] = []
    output_files: list[str] = []
    extraction_method = "heuristic"
    extraction_reasoning = "Used built-in keyword rules for stage-11 entity extraction."
    entities: list[dict[str, object]]
    openai_chunk_count = 0
    heuristic_chunk_count = 0

    extractor = get_openai_entity_extractor(ctx)
    if extractor is None:
        entities = _extract_entities(ctx, domain, text_pages["pages"], section_slug)
        heuristic_chunk_count = 1
        warnings.append("Stage 11 used heuristic extraction because no OpenAI stage-11 extractor was available.")
    else:
        chunks, chunk_mode = _stage11_chunks(domain, text_pages["pages"], llm_pages, section_slug)
        all_entities: list[dict[str, object]] = []
        reasoning_parts: list[str] = []
        for index, chunk in enumerate(chunks, start=1):
            chunk_pages = list(chunk["pages"])
            chunk_slug = str(chunk["section_slug"])
            try:
                llm_result = extractor.extract_entities(document_title, domain, str(chunk["section_slug"]), list(chunk["pages"]))
                all_entities.extend(llm_result.parsed["entities"])
                if llm_result.parsed.get("reasoning"):
                    reasoning_parts.append(str(llm_result.parsed["reasoning"]).strip())
                response_path = ctx.workspace_path("entity_extraction", f"openai_entities_{index:03d}.response.json")
                parsed_path = ctx.workspace_path("entity_extraction", f"openai_entities_{index:03d}.parsed.json")
                write_json(response_path, llm_result.raw_response)
                write_json(parsed_path, llm_result.parsed)
                output_files.extend(
                    [
                        relative_to(ctx.repo_root, response_path),
                        relative_to(ctx.repo_root, parsed_path),
                    ]
                )
                openai_chunk_count += 1
            except Exception as exc:
                get_logger().warning("OpenAI stage-11 entity extraction failed for chunk %s (%s): %s", index, chunk_slug, exc)
                heuristic_entities = _extract_entities(ctx, domain, chunk_pages, chunk_slug)
                all_entities.extend(heuristic_entities)
                heuristic_chunk_count += 1
                warnings.append(
                    f"Stage 11 OpenAI entity extraction failed for chunk {index} ({chunk_slug}); heuristic fallback was used for that chunk."
                )
                reasoning_parts.append(f"Chunk {index} ({chunk_slug}) used heuristic fallback after OpenAI failure.")

        if openai_chunk_count == 0:
            entities = _extract_entities(ctx, domain, text_pages["pages"], section_slug)
            heuristic_chunk_count = max(heuristic_chunk_count, 1)
            extraction_method = "heuristic"
            extraction_reasoning = "OpenAI extraction failed for all chunks, so the heuristic fallback extractor was used."
        else:
            entities = _normalise_llm_entities(ctx, domain, section_slug, all_entities)
            if heuristic_chunk_count == 0:
                extraction_method = "openai" if chunk_mode == "single" else f"openai-{chunk_mode}"
                extraction_reasoning = " ".join(dict.fromkeys(part for part in reasoning_parts if part)) or "Used OpenAI structured entity extraction."
            else:
                extraction_method = f"hybrid-{chunk_mode}"
                extraction_reasoning = " ".join(dict.fromkeys(part for part in reasoning_parts if part)) or "Used a mix of OpenAI extraction and per-chunk heuristic fallback."

    entities = _stabilise_entities(
        ctx,
        domain,
        section_slug,
        entities,
        default_extractor="see-openai-v1" if openai_chunk_count else "see-heuristic-v1",
    )

    if not entities and extraction_method.startswith("openai"):
        warnings.append("Stage 11 OpenAI extraction returned no entities for this document.")
    elif not entities:
        warnings.append("Stage 11 found no heuristic entities for this document domain.")

    payload = {
        "document_id": ctx.document_id,
        "domain": domain,
        "entity_count": len(entities),
        "entities": entities,
    }
    entities_path = ctx.workspace_path("entities.json")
    write_validated_json(entities_path, payload, ctx.schema_root, "entities.schema.json")
    output_files.insert(0, relative_to(ctx.repo_root, entities_path))
    workspace_artifacts = {"entities": entities_path}

    brand_graph = _build_brand_graph(ctx, categorisation, entities)
    if brand_graph:
        payload["linked_ontology"] = "BrandoSchema"
        write_validated_json(entities_path, payload, ctx.schema_root, "entities.schema.json")
        brand_graph_path = ctx.workspace_path("brand_graph.jsonld")
        write_validated_json(brand_graph_path, brand_graph, ctx.schema_root, "brand_graph.schema.json")
        workspace_artifacts["brand_graph"] = brand_graph_path
        output_files.append(relative_to(ctx.repo_root, brand_graph_path))

    _copy_into_package(ctx, workspace_artifacts)

    write_stage_manifest(
        ctx=ctx,
        stage_number=STAGE_NUMBER,
        stage_name=STAGE_NAME,
        status="success",
        output_files=output_files,
        warnings=warnings,
        metrics={
            "entity_count": len(entities),
            "openai_chunk_count": openai_chunk_count,
            "heuristic_chunk_count": heuristic_chunk_count,
        },
        data={
            "domain": domain,
            "entity_count": len(entities),
            "extractor": "see-openai-v1" if openai_chunk_count and heuristic_chunk_count == 0 else "see-hybrid-v1" if openai_chunk_count else "see-heuristic-v1",
            "extraction_method": extraction_method,
            "extraction_reasoning": extraction_reasoning,
            "openai_chunk_count": openai_chunk_count,
            "heuristic_chunk_count": heuristic_chunk_count,
            "brand_graph_written": bool(brand_graph),
        },
    )
