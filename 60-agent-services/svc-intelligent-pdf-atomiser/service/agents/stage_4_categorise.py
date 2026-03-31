"""Stage 4: categorise the document using heuristics plus optional LLM refinement."""

from __future__ import annotations

from service.state.common import (
    PipelineContext,
    get_logger,
    load_config,
    read_json,
    relative_to,
    slugify,
    write_json,
    write_stage_manifest,
    write_validated_json,
)
from service.adapters.openai_extraction import get_openai_document_categorizer


STAGE_NUMBER = 4
STAGE_NAME = "document_categorisation"
BROAD_TYPES_FOR_LLM_REFINEMENT = {"general-document", "report"}


def _detect_type(text: str) -> tuple[str, list[str], float]:
    """Return a heuristic category guess from combined document text."""
    lowered = text.lower()
    rules = [
        (("brand book", "brand guidelines", "brand guidelines are produced", "visual identity"), "brand-book", ["brand", "guidelines"]),
        (("business integrity questionnaire", "questionnaire", "survey", "application form", "form"), "questionnaire", ["questionnaire", "compliance"]),
        (("clearance in principle", " cip "), "clearance-in-principle", ["cip", "approval"]),
        (("invoice",), "invoice", ["billing", "finance"]),
        (("statement",), "statement", ["finance"]),
        (("report",), "report", ["analysis"]),
        (("policy",), "policy", ["governance"]),
        (("manual",), "manual", ["documentation"]),
        (("contract", "agreement"), "contract", ["legal"]),
    ]
    for triggers, primary, sub_categories in rules:
        if any(trigger in f" {lowered} " for trigger in triggers):
            return primary, sub_categories, 0.8
    return "general-document", ["uncategorised"], 0.45


def run(ctx: PipelineContext) -> None:
    """Write document categorisation and refine broad labels when configured."""
    text_pages = read_json(ctx.workspace_path("extracted", "text_pages.json"))
    combined_text = "\n\n".join(page["text"] for page in text_pages["pages"]).strip()
    title = next((line.strip() for line in combined_text.splitlines() if line.strip()), ctx.input_pdf.stem)
    primary_type, sub_categories, confidence = _detect_type(combined_text)
    warnings: list[str] = []
    output_files: list[str] = []
    classification_method = "heuristic"
    classification_reasoning = "Matched a built-in keyword rule."
    refine_types = set(load_config(ctx, "openai").get("categorisation_refine_types", sorted(BROAD_TYPES_FOR_LLM_REFINEMENT)))

    if primary_type in refine_types:
        categorizer = get_openai_document_categorizer(ctx)
        if categorizer is None:
            if primary_type == "general-document":
                warnings.append("Stage 4 heuristic rules did not find a specific category, and no OpenAI fallback categoriser was available.")
                classification_reasoning = "No heuristic rule matched."
            else:
                warnings.append(f"Stage 4 kept the broad heuristic category '{primary_type}' because no OpenAI refinement categoriser was available.")
                classification_reasoning = f"Matched the broad heuristic category '{primary_type}', but no OpenAI refinement was available."
        else:
            try:
                llm_result = categorizer.classify_document(title, combined_text)
            except Exception as exc:
                get_logger().warning("OpenAI fallback categorisation failed: %s", exc)
                warnings.append(f"Stage 4 OpenAI categorisation failed; retained the heuristic category '{primary_type}'.")
                classification_reasoning = f"Matched the heuristic category '{primary_type}', and the OpenAI refinement failed."
            else:
                primary_type = slugify(llm_result.parsed["primary_type"], "general-document")
                sub_categories = [slugify(tag, "tag") for tag in llm_result.parsed["sub_categories"]]
                confidence = round(float(llm_result.parsed["confidence"]), 3)
                title = llm_result.parsed["document_title"].strip() or title
                classification_method = "openai-refinement"
                classification_reasoning = llm_result.parsed["reasoning"].strip()
                warnings.append("Stage 4 used OpenAI categorisation to refine a broad or unknown heuristic category.")
                llm_response_path = ctx.workspace_path("classification", "openai_categorisation.response.json")
                write_json(llm_response_path, llm_result.raw_response)
                output_files.append(relative_to(ctx.repo_root, llm_response_path))

    categorisation = {
        "document_id": ctx.document_id,
        "primary_type": primary_type,
        "sub_categories": sub_categories,
        "document_title": title,
        "issuing_body": title.split(" - ")[0][:120],
        "detected_sections": [
            {
                "section_slug": slugify(title, "document"),
                "title": title,
                "page_range": [1, text_pages["page_count"]],
            }
        ],
        "confidence": confidence,
    }
    categorisation_path = ctx.workspace_path("categorisation.json")
    write_validated_json(categorisation_path, categorisation, ctx.schema_root, "categorisation.schema.json")
    output_files.insert(0, relative_to(ctx.repo_root, categorisation_path))

    write_stage_manifest(
        ctx=ctx,
        stage_number=STAGE_NUMBER,
        stage_name=STAGE_NAME,
        status="success",
        output_files=output_files,
        warnings=warnings,
        metrics={"confidence": confidence, "page_count": text_pages["page_count"], "classification_method": classification_method},
        data={
            **categorisation,
            "classification_method": classification_method,
            "classification_reasoning": classification_reasoning,
        },
    )
