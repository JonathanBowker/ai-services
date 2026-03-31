"""Shot designer helpers for the virtual photographer workflow.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.
"""

from __future__ import annotations

from service.models.brief import ShootBrief


def build_shot_plan(brief: ShootBrief, storyboard: list[dict[str, object]]) -> list[dict[str, object]]:
    """Convert storyboard panels into structured shots."""

    shots: list[dict[str, object]] = []
    for index, panel in enumerate(storyboard, start=1):
        distance, lens_look, composition, primary_subject = _design_shot_attributes(panel)
        output_orientation = _orientation_for_shot(distance=distance, composition=composition, lens_look=lens_look)
        shots.append(
            {
                "shot_id": f"shot_{index:03d}",
                "shot_name": panel["panel_name"],
                "storyboard_panel": panel["panel_id"],
                "title": f"{brief.client_name} {panel['panel_name']}",
                "description": panel["scene"],
                "lighting": brief.lighting_style,
                "camera_distance": distance,
                "lens_look": lens_look,
                "composition": composition,
                "primary_subject": primary_subject,
                "output_orientation": output_orientation,
                "keywords": [
                    brief.client_name.lower(),
                    brief.hero_subject.lower(),
                    brief.location_style.lower(),
                    brief.lighting_style.lower(),
                    *[style.lower() for style in brief.visual_style[:4]],
                    "visible model face" if index >= 5 else "product-led composition",
                ],
            }
        )
    return shots


def _design_shot_attributes(panel: dict[str, object]) -> tuple[str, str, str, str]:
    panel_name = str(panel["panel_name"]).lower()
    scene = str(panel["scene"]).lower()
    intent = str(panel["intent"]).lower()
    panel_text = " ".join([panel_name, scene, intent])
    if "aerial" in panel_text or "drone" in panel_text or "overhead" in panel_text:
        return (
            "aerial wide shot",
            "drone perspective",
            "field-pattern composition",
            "combine harvester cutting through crop rows",
        )
    if any(keyword in panel_name for keyword in ["close", "detail", "macro", "header", "wheel", "cab"]):
        return (
            "close-up",
            "macro perspective",
            "detail-led crop",
            "machinery detail and harvested grain texture",
        )
    if "mid-distance" in panel_text or "mid distant" in panel_text:
        return (
            "mid shot",
            "telephoto perspective",
            "subject framed against field depth",
            "combine harvester moving through field",
        )
    if (
        "wide" in panel_name
        or "environment" in panel_name
        or "landscape" in panel_name
        or ("hero" in panel_name and "field" in panel_name)
    ):
        return (
            "wide shot",
            "standard perspective",
            "environmental landscape framing",
            "combine harvester within working field environment",
        )
    if any(keyword in panel_name for keyword in ["dust trail", "side profile", "front three-quarter", "approach"]):
        return (
            "medium-wide shot",
            "telephoto perspective",
            "dynamic field-action framing",
            "combine harvester in active harvest motion",
        )
    return (
        "medium shot",
        "standard perspective",
        "balanced editorial framing",
        "working machine in active field setting",
    )


def _orientation_for_shot(distance: str, composition: str, lens_look: str) -> str:
    """Choose the largest suitable output orientation for the shot type."""

    distance_lower = distance.lower()
    composition_lower = composition.lower()
    lens_lower = lens_look.lower()
    if (
        "wide" in distance_lower
        or "aerial" in distance_lower
        or "environmental" in composition_lower
        or "landscape" in composition_lower
        or "drone" in lens_lower
    ):
        return "Landscape"
    return "Portrait"
