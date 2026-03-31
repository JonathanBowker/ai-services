"""Prompt builder helpers for the virtual photographer workflow.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.
"""

from __future__ import annotations

import os

from service.models.brief import ShootBrief


def build_prompt_package(brief: ShootBrief, shot_plan: list[dict[str, object]]) -> list[dict[str, object]]:
    """Build prompt payloads for each planned shot."""

    prompts = []
    configured_size = os.getenv("OPENAI_IMAGE_SIZE", "").strip()
    for shot in shot_plan:
        output_orientation = str(shot.get("output_orientation", brief.orientation))
        positive_prompt = (
            f"Create a {output_orientation.lower()} editorial photograph for {brief.client_name}. "
            f"Subject: {brief.hero_subject}. "
            f"Scene: {shot['description']}. "
            f"Visual style: {', '.join(brief.visual_style)}. "
            f"Lighting: {shot['lighting']}. "
            f"Camera distance: {shot['camera_distance']}. "
            f"Lens look: {shot['lens_look']}. "
            f"Composition: {shot['composition']}. "
            f"Props: {', '.join(brief.props[:4])}. "
            f"Wardrobe cues: {', '.join(brief.wardrobe[:3])}. "
            f"Constraints: {', '.join(brief.constraints)}."
        )
        prompts.append(
            {
                "shot_id": shot["shot_id"],
                "title": shot["title"],
                "positive_prompt": positive_prompt,
                "negative_prompt": "No visible brand logos on props, no warped anatomy, no unreadable text, no duplicated objects.",
                "size": _resolve_size(configured_size=configured_size, orientation=output_orientation),
                "quality": "high",
                "orientation": output_orientation,
                "keywords": shot["keywords"],
            }
        )
    return prompts


def _resolve_size(configured_size: str, orientation: str) -> str:
    if configured_size in {"1024x1024", "1024x1536", "1536x1024"}:
        return configured_size
    return _size_from_orientation(orientation)


def _size_from_orientation(orientation: str) -> str:
    if orientation == "Landscape":
        return "1536x1024"
    if orientation == "Square":
        return "1024x1024"
    return "1024x1536"
