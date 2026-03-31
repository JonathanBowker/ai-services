"""Output packaging helpers for the virtual photographer workflow.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from service.models.brief import ShootBrief


def build_batch_export(
    brief: ShootBrief,
    prompts: list[dict[str, object]],
    results: list[dict[str, object]],
    run_id: str,
    prompt_version: str,
) -> list[dict[str, object]]:
    """Build a PixLex-like batch export for generated or planned shots."""

    batch = []
    timestamp = datetime.now(timezone.utc).isoformat()
    for index, (prompt, result) in enumerate(zip(prompts, results), start=1):
        size = str(result["size"])
        width, height = _parse_size(size)
        image_id = f"{brief.shoot_slug}_{index:03d}.png"
        prompt_keywords = list(prompt["keywords"])
        record = {
            "source_json": f"{brief.shoot_slug}_{index:03d}_prompt.json",
            "shoot_number": "0001",
            "batch_number": "001",
            "source_directory": f"runs/outputs/{run_id}/images",
            "image_id": image_id,
            "title": prompt["title"],
            "title_final": prompt["title"],
            "image_description": result["description"],
            "image_description_final": result["description"],
            "keywords": prompt_keywords,
            "keywords_exif": [],
            "keywords_gpt": prompt_keywords,
            "keywords_final": prompt_keywords,
            "total_keywords": len(prompt_keywords),
            "total_keywords_exif": 0,
            "total_keywords_gpt": len(prompt_keywords),
            "total_keywords_final": len(prompt_keywords),
            "gpt_title": prompt["title"],
            "gpt_description": result["description"],
            "gpt_model": result["model"],
            "gpt_timestamp": result["timestamp"],
            "gpt_prompt_version": prompt_version,
            "gpt_lighting": result["lighting"],
            "gpt_camera_distance": result["camera_distance"],
            "gpt_lens_look": result["lens_look"],
            "gpt_composition": result["composition"],
            "gpt_primary_subject": result["primary_subject"],
            "artist": brief.client_name,
            "ip_protection": None,
            "file_size": result.get("file_size"),
            "metadata_created": None,
            "image_created": None,
            "width": width,
            "height": height,
            "resolution": width * height,
            "aspect_ratio": round(width / height, 4),
            "orientation": "Portrait" if height > width else "Landscape" if width > height else "Square",
            "aperture": None,
            "focal_length": None,
            "lens_category": None,
            "directory_hash": None,
            "source_url": None,
            "mime_type": "image/png" if result.get("image_path") else None,
            "property_release": None,
            "model_release": None,
            "location": None,
            "city": None,
            "state": None,
            "region": None,
            "country": None,
            "timestamp": timestamp,
            "processed_by": "Virtual Photographer V.1.0.0",
            "generation_status": result["status"],
            "shot_name": result["shot_name"],
            "storyboard_panel": result["storyboard_panel"],
            "openai_prompt": result["prompt_text"],
            "image_path": result.get("image_path"),
        }
        batch.append(record)
    return batch


def build_markdown_package(brief: ShootBrief, storyboard: list[dict[str, object]], prompts: list[dict[str, object]], results: list[dict[str, object]]) -> str:
    """Render a simple markdown shoot package."""

    storyboard_block = "\n\n".join(
        f"### {panel['panel_name']}\n- Intent: {panel['intent']}\n- Scene: {panel['scene']}\n- Mood: {panel['mood']}"
        for panel in storyboard
    )
    shots_block = "\n\n".join(
        f"### {result['shot_name']}\n- Title: {prompt['title']}\n- Status: {result['status']}\n- Prompt: {result['prompt_text']}\n- Lighting: {result['lighting']}\n- Composition: {result['composition']}"
        for prompt, result in zip(prompts, results)
    )
    return "\n\n".join(
        [
            f"# {brief.shoot_name} Shoot Package",
            "## Creative Goal",
            brief.creative_goal,
            "## Storyboard",
            storyboard_block,
            "## Shot Package",
            shots_block,
        ]
    )


def _parse_size(size: str) -> tuple[int, int]:
    width_text, height_text = size.lower().split("x")
    return int(width_text), int(height_text)

