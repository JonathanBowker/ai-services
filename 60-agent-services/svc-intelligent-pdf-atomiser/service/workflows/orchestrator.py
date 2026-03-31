"""Pipeline orchestration for the staged PDF processing workflow."""

from __future__ import annotations

from service.agents import (
    stage_0_normalise,
    stage_1_ingest,
    stage_2_screenshots,
    stage_3_extract,
    stage_4_categorise,
    stage_5_images,
    stage_6_naming,
    stage_7_markdown,
    stage_8_verify,
    stage_9_cdn,
    stage_10_package,
    stage_11_see,
)
from service.state.common import PipelineContext, PipelineError, get_logger, read_stage_manifest, write_stage_manifest


STAGES = [
    (0, stage_0_normalise),
    (1, stage_1_ingest),
    (2, stage_2_screenshots),
    (3, stage_3_extract),
    (4, stage_4_categorise),
    (5, stage_5_images),
    (6, stage_6_naming),
    (7, stage_7_markdown),
    (8, stage_8_verify),
    (9, stage_9_cdn),
    (10, stage_10_package),
    (11, stage_11_see),
]


def _is_successful(ctx: PipelineContext, stage_number: int) -> bool:
    """Return whether a stage manifest exists and finished successfully."""
    path = ctx.manifest_path(stage_number)
    if not path.exists():
        return False
    return read_stage_manifest(ctx, stage_number)["status"] == "success"


def run_pipeline(
    ctx: PipelineContext,
    start_stage: int = 0,
    end_stage: int = 11,
    resume: bool = False,
) -> None:
    """Run the configured pipeline stages in order for a single job."""
    logger = get_logger()
    if start_stage < 0 or end_stage > 11 or start_stage > end_stage:
        raise PipelineError("Invalid stage range requested")

    logger.info(
        "Starting pipeline job_id=%s document_id=%s start_stage=%s end_stage=%s resume=%s",
        ctx.job_id,
        ctx.document_id,
        start_stage,
        end_stage,
        resume,
    )

    for stage_number, module in STAGES:
        if stage_number < start_stage or stage_number > end_stage:
            continue

        if stage_number > 0 and not _is_successful(ctx, stage_number - 1):
            logger.error("Stage %s blocked because stage %s is not successful", stage_number, stage_number - 1)
            raise PipelineError(f"Cannot run stage {stage_number} before stage {stage_number - 1} succeeds")

        if resume and _is_successful(ctx, stage_number):
            logger.info("Skipping stage %s because it already completed successfully", stage_number)
            continue

        stage_name = getattr(module, "STAGE_NAME", f"stage_{stage_number}")
        logger.info("Running stage %s (%s)", stage_number, stage_name)
        try:
            module.run(ctx)
        except Exception as exc:
            logger.exception("Stage %s (%s) failed: %s", stage_number, stage_name, exc)
            write_stage_manifest(
                ctx=ctx,
                stage_number=stage_number,
                stage_name=stage_name,
                status="failed",
                errors=[str(exc)],
                data={"exception_type": exc.__class__.__name__},
            )
            raise

        if not _is_successful(ctx, stage_number):
            logger.error("Stage %s (%s) did not finish successfully", stage_number, stage_name)
            raise PipelineError(f"Stage {stage_number} did not finish successfully")

        logger.info("Completed stage %s (%s)", stage_number, stage_name)

    logger.info("Pipeline completed job_id=%s document_id=%s", ctx.job_id, ctx.document_id)
