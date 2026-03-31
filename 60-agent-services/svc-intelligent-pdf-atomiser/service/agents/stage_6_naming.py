"""Stage 6: assign stable downstream filenames to extracted images."""

from __future__ import annotations

from service.state.common import PipelineContext, copy_file, read_json, relative_to, slugify, write_stage_manifest, write_validated_json


STAGE_NUMBER = 6
STAGE_NAME = "image_naming_and_standardisation"


def run(ctx: PipelineContext) -> None:
    """Copy extracted images into a named registry for downstream packaging."""
    image_index = read_json(ctx.workspace_path("extracted", "image_index.json"))
    named_images_dir = ctx.workspace_path("named_images")
    named_images_dir.mkdir(parents=True, exist_ok=True)

    registry_images = []
    output_files: list[str] = []
    for image in image_index["images"]:
        metadata = read_json(ctx.workspace_path("image_metadata", f"{image['image_id']}.json"))
        page_number = metadata["page_number"] or 0
        extension = image["extension"]
        filename = (
            f"{ctx.document_id}__page_{page_number:02d}__{metadata['image_type']}__"
            f"{metadata['section_slug']}__{metadata['descriptor_slug']}.{extension}"
        )
        destination = named_images_dir / filename
        copy_file(ctx.workspace_path("extracted", "images", image["filename"]), destination)
        registry_images.append(
            {
                "image_id": image["image_id"],
                "filename": filename,
                "local_path": f"named_images/{filename}",
                "page_number": page_number,
                "image_type": metadata["image_type"],
                "section_slug": metadata["section_slug"],
                "descriptor_slug": metadata["descriptor_slug"],
                "source_filename": image["filename"],
            }
        )
        output_files.append(relative_to(ctx.repo_root, destination))

    registry = {
        "document_id": ctx.document_id,
        "image_count": len(registry_images),
        "images": registry_images,
    }
    registry_path = ctx.workspace_path("image_registry.json")
    write_validated_json(registry_path, registry, ctx.schema_root, "image_registry.schema.json")
    output_files.append(relative_to(ctx.repo_root, registry_path))

    write_stage_manifest(
        ctx=ctx,
        stage_number=STAGE_NUMBER,
        stage_name=STAGE_NAME,
        status="success",
        output_files=output_files,
        metrics={"image_count": len(registry_images)},
        data={"image_count": len(registry_images), "document_id": ctx.document_id},
    )
