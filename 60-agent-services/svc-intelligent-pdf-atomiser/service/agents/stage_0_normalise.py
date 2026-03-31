"""Stage 0: normalize source inputs into a canonical PDF path for downstream stages."""

from __future__ import annotations

from service.state.common import (
    PipelineContext,
    PipelineError,
    copy_file,
    relative_to,
    slugify,
    write_json,
    write_stage_manifest,
)


STAGE_NUMBER = 0
STAGE_NAME = "input_normalisation"


def run(ctx: PipelineContext) -> None:
    """Normalize supported source files into a canonical workspace PDF path."""
    source_path = ctx.input_pdf
    source_extension = source_path.suffix.lower()
    normalised_pdf = ctx.normalised_input_pdf
    warnings: list[str] = []

    if source_extension != ".pdf":
        raise PipelineError(
            f"Stage 0 currently supports PDF passthrough only; received unsupported input type: {source_path.suffix or '<none>'}"
        )

    copy_file(source_path, normalised_pdf)
    profile = {
        "document_id": ctx.document_id,
        "source_filename": source_path.name,
        "source_extension": source_extension,
        "normalised_filename": normalised_pdf.name,
        "normalised_format": "pdf",
        "conversion_performed": False,
        "normalisation_method": "pdf-passthrough-copy",
        "normalised_path": relative_to(ctx.repo_root, normalised_pdf),
    }
    profile_path = ctx.workspace_path("normalisation.json")
    write_json(profile_path, profile)

    write_stage_manifest(
        ctx=ctx,
        stage_number=STAGE_NUMBER,
        stage_name=STAGE_NAME,
        status="success",
        output_files=[
            relative_to(ctx.repo_root, profile_path),
            relative_to(ctx.repo_root, normalised_pdf),
        ],
        warnings=warnings + [
            "Stage 0 currently performs canonical PDF passthrough and reserves the stage boundary for future DOCX/PPTX/XLSX/HTML conversion."
        ],
        metrics={"conversion_performed": 0, "source_file_count": 1},
        data={
            "source_extension": source_extension,
            "active_input_filename": normalised_pdf.name,
            "active_input_slug": slugify(normalised_pdf.stem, "input"),
            "normalisation_method": "pdf-passthrough-copy",
        },
    )
