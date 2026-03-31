"""Stage 5: enrich extracted image records with document-aware metadata."""

from __future__ import annotations

from service.state.common import PipelineContext, read_json, relative_to, slugify, write_stage_manifest, write_validated_json


STAGE_NUMBER = 5
STAGE_NAME = "detailed_image_processing"


def run(ctx: PipelineContext) -> None:
    """Create per-image metadata documents from extracted image records."""
    image_index = read_json(ctx.workspace_path("extracted", "image_index.json"))
    categorisation = read_json(ctx.workspace_path("categorisation.json"))
    metadata_dir = ctx.workspace_path("image_metadata")
    metadata_dir.mkdir(parents=True, exist_ok=True)

    output_files: list[str] = []
    for image in image_index["images"]:
        title = f"{categorisation['document_title']} image {image['image_id']}"
        metadata = {
            "image_id": image["image_id"],
            "document_id": ctx.document_id,
            "title": title,
            "description": f"Extracted {image['type_hint']} from {categorisation['document_title']}.",
            "keywords": [
                categorisation["primary_type"],
                image["type_hint"],
                slugify(categorisation["document_title"], "document"),
            ],
            "image_type": image["type_hint"],
            "page_number": image["page_number"] or 0,
            "section_slug": categorisation["detected_sections"][0]["section_slug"],
            "descriptor_slug": slugify(title, image["image_id"]),
            "source_filename": image["filename"],
            "structured_data": None,
        }
        metadata_path = metadata_dir / f"{image['image_id']}.json"
        write_validated_json(metadata_path, metadata, ctx.schema_root, "image_metadata.schema.json")
        output_files.append(relative_to(ctx.repo_root, metadata_path))

    write_stage_manifest(
        ctx=ctx,
        stage_number=STAGE_NUMBER,
        stage_name=STAGE_NAME,
        status="success",
        output_files=output_files,
        warnings=["Stage 5 currently generates deterministic metadata and does not yet extract chart or table structure."],
        metrics={"image_count": image_index["image_count"]},
        data={"image_count": image_index["image_count"]},
    )
