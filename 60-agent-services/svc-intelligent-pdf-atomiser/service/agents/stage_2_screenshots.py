"""Stage 2: render page screenshots for downstream multimodal extraction."""

from __future__ import annotations

from service.state.common import PipelineContext, PipelineError, read_stage_manifest, relative_to, write_stage_manifest
from service.core.pdf_tools import render_pdf_pages


STAGE_NUMBER = 2
STAGE_NAME = "screenshot_generation"


def run(ctx: PipelineContext) -> None:
    """Render and validate one screenshot per PDF page."""
    stage_1 = read_stage_manifest(ctx, 1)
    page_count = stage_1["data"]["page_count"]
    active_input_pdf = ctx.active_input_pdf()
    screenshots_dir = ctx.workspace_path("screenshots")
    screenshots_dir.mkdir(parents=True, exist_ok=True)

    rendered_pages, warnings = render_pdf_pages(active_input_pdf, screenshots_dir)
    if len(rendered_pages) != page_count:
        raise PipelineError(
            f"Stage 2 rendered {len(rendered_pages)} screenshots but expected {page_count} pages for {active_input_pdf.name}"
        )
    missing_files = [page["filename"] for page in rendered_pages if not (screenshots_dir / page["filename"]).exists()]
    if missing_files:
        raise PipelineError(f"Stage 2 reported screenshots that do not exist on disk: {', '.join(missing_files[:10])}")
    output_files = [relative_to(ctx.repo_root, screenshots_dir / page["filename"]) for page in rendered_pages]
    render_modes = sorted({page["render_mode"] for page in rendered_pages})

    write_stage_manifest(
        ctx=ctx,
        stage_number=STAGE_NUMBER,
        stage_name=STAGE_NAME,
        status="success",
        output_files=output_files,
        warnings=warnings,
        metrics={"page_count": page_count, "screenshot_count": len(output_files)},
        data={"page_count": page_count, "render_mode": render_modes[0] if len(render_modes) == 1 else "mixed"},
    )
