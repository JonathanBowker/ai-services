"""Stage 1: inspect the source PDF and write a basic document profile."""

from __future__ import annotations

from service.state.common import PipelineContext, PipelineError, relative_to, write_stage_manifest, write_validated_json
from service.core.pdf_tools import count_pages, extract_text_fragments, has_embedded_images, parse_pdf_version


STAGE_NUMBER = 1
STAGE_NAME = "pdf_ingestion_and_structure_analysis"


def run(ctx: PipelineContext) -> None:
    """Profile the input PDF and persist the stage 1 manifest."""
    active_input_pdf = ctx.active_input_pdf()
    data = active_input_pdf.read_bytes()
    if not data.startswith(b"%PDF-"):
        raise PipelineError(f"Input file is not a PDF: {active_input_pdf}")

    fragments = extract_text_fragments(data, active_input_pdf)
    page_count = count_pages(data, active_input_pdf)
    embedded_images = has_embedded_images(data, active_input_pdf)
    profile = {
        "document_id": ctx.document_id,
        "source_filename": ctx.input_pdf.name,
        "active_input_filename": active_input_pdf.name,
        "file_size_kb": round(len(data) / 1024, 2),
        "pdf_version": parse_pdf_version(data),
        "page_count": page_count,
        "has_extractable_images": embedded_images,
        "has_embedded_images": embedded_images,
        "is_scanned": not fragments and embedded_images,
        "document_profile": "text-native" if fragments else "image-heavy",
        "text_fragment_count": len(fragments),
    }

    profile_path = ctx.workspace_path("document_profile.json")
    write_validated_json(profile_path, profile, ctx.schema_root, "document_profile.schema.json")
    write_stage_manifest(
        ctx=ctx,
        stage_number=STAGE_NUMBER,
        stage_name=STAGE_NAME,
        status="success",
        output_files=[relative_to(ctx.repo_root, profile_path)],
        warnings=["Stage 1 uses native PDF libraries when available and falls back to heuristic inspection otherwise."],
        metrics={"page_count": page_count, "text_fragment_count": len(fragments)},
        data=profile,
    )
