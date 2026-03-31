"""Stage 10: package the final workflow outputs for downstream delivery."""

from __future__ import annotations

from service.state.common import (
    PipelineContext,
    bundle_zip,
    collect_stage_manifests,
    copy_file,
    copy_tree,
    load_config,
    relative_to,
    write_json,
    write_stage_manifest,
)


STAGE_NUMBER = 10
STAGE_NAME = "packaging_and_storage"


def run(ctx: PipelineContext) -> None:
    """Assemble the package directory and optional zip bundle."""
    config = load_config(ctx, "output")
    package_dir = ctx.output_path("package")
    package_dir.mkdir(parents=True, exist_ok=True)
    active_input_pdf = ctx.active_input_pdf()

    copied_files = []
    copied_files.append(relative_to(ctx.repo_root, copy_file(ctx.input_pdf, package_dir / ctx.input_pdf.name)))
    if active_input_pdf != ctx.input_pdf:
        copied_files.append(relative_to(ctx.repo_root, copy_file(active_input_pdf, package_dir / "normalised" / active_input_pdf.name)))
    copied_files.append(relative_to(ctx.repo_root, copy_file(ctx.workspace_path("output.md"), package_dir / "output.md")))
    copied_files.append(relative_to(ctx.repo_root, copy_file(ctx.workspace_path("output_cdn.md"), package_dir / "output_cdn.md")))
    copied_files.append(relative_to(ctx.repo_root, copy_file(ctx.workspace_path("categorisation.json"), package_dir / "categorisation.json")))
    copied_files.append(relative_to(ctx.repo_root, copy_file(ctx.workspace_path("accuracy_report.md"), package_dir / "accuracy_report.md")))
    copied_files.append(relative_to(ctx.repo_root, copy_file(ctx.workspace_path("accuracy_report.json"), package_dir / "accuracy_report.json")))
    copied_files.append(relative_to(ctx.repo_root, copy_file(ctx.workspace_path("image_registry.json"), package_dir / "image_registry.json")))

    named_images = ctx.workspace_path("named_images")
    if named_images.exists():
        copied_files.append(relative_to(ctx.repo_root, copy_tree(named_images, package_dir / "named_images")))

    image_metadata = ctx.workspace_path("image_metadata")
    if image_metadata.exists():
        copied_files.append(relative_to(ctx.repo_root, copy_tree(image_metadata, package_dir / "image_metadata")))

    pipeline_log_path = package_dir / "pipeline_log.json"
    pipeline_log = {
        "job_id": ctx.job_id,
        "document_id": ctx.document_id,
        "stages": collect_stage_manifests(ctx, up_to=9),
    }
    write_json(pipeline_log_path, pipeline_log)
    copied_files.append(relative_to(ctx.repo_root, pipeline_log_path))

    zip_path = None
    if config.get("zip_bundle", True):
        zip_path = bundle_zip(package_dir, ctx.output_path(f"{ctx.job_id}.zip"))
        copied_files.append(relative_to(ctx.repo_root, zip_path))

    write_stage_manifest(
        ctx=ctx,
        stage_number=STAGE_NUMBER,
        stage_name=STAGE_NAME,
        status="success",
        output_files=copied_files,
        metrics={"included_file_count": len(copied_files)},
        data={
            "package_dir": relative_to(ctx.repo_root, package_dir),
            "zip_path": relative_to(ctx.repo_root, zip_path) if zip_path else None,
        },
    )
