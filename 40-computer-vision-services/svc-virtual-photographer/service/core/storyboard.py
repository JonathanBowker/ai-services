"""Storyboard role helpers for the virtual photographer workflow.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Turn a shoot brief into deterministic storyboard panels.
"""

from __future__ import annotations

import re

from service.models.brief import ShootBrief


def build_storyboard(brief: ShootBrief) -> list[dict[str, object]]:
    """Create deterministic storyboard panels from the brief."""

    styles = ", ".join(brief.visual_style[:3]).lower()
    panels: list[dict[str, object]] = []
    for index in range(brief.shot_count):
        deliverable = _deliverable_for_index(brief, index)
        panels.append(
            {
                "panel_id": f"panel_{index + 1:03d}",
                "panel_name": _panel_name(deliverable, index),
                "intent": _intent_from_deliverable(deliverable),
                "scene": _scene_from_deliverable(brief, deliverable),
                "mood": _mood_from_deliverable(brief, deliverable, styles),
            }
        )
    return panels


def _deliverable_for_index(brief: ShootBrief, index: int) -> str:
    if index < len(brief.deliverables):
        return brief.deliverables[index]
    return f"Supporting shot {index + 1}"


def _panel_name(deliverable: str, index: int) -> str:
    cleaned = re.sub(r"\s+", " ", deliverable.strip())
    if not cleaned:
        return f"Shot {index + 1}"
    return cleaned[0].upper() + cleaned[1:]


def _intent_from_deliverable(deliverable: str) -> str:
    text = deliverable.lower()
    if "hero" in text:
        return "Establish the main subject and the overall mood of the shoot."
    if "close" in text or "detail" in text or "macro" in text:
        return "Show precise machinery detail and tactile surface character."
    if "aerial" in text or "drone" in text or "overhead" in text:
        return "Show the subject from above and reveal the field pattern and scale."
    if "mid" in text or "distant" in text or "environment" in text or "wide" in text:
        return "Place the subject clearly in its working environment."
    return "Capture a distinct supporting angle for the shoot narrative."


def _scene_from_deliverable(brief: ShootBrief, deliverable: str) -> str:
    text = deliverable.lower()
    subject = brief.hero_subject.lower()
    location = brief.location_style.lower()
    prop = brief.props[0].lower()
    if "aerial" in text or "drone" in text or "overhead" in text:
        return f"Aerial view of {subject} working through {location} beneath a sky with visible clouds"
    if "close" in text or "detail" in text or "macro" in text:
        return f"Tight crop of {subject} showing {prop} and harvest texture"
    if "mid" in text or "mid distant" in text or "mid-distant" in text:
        return f"Mid-distance field view of {subject} in motion across {location}"
    if "wide" in text or "environment" in text or "landscape" in text:
        return f"Wide environmental view of {subject} surrounded by {location} and open sky"
    return f"{subject} working in {location}"


def _mood_from_deliverable(brief: ShootBrief, deliverable: str, styles: str) -> str:
    text = deliverable.lower()
    if "aerial" in text or "drone" in text:
        return f"Expansive, structured, cinematic; {brief.lighting_style.lower()}; {styles}"
    if "close" in text or "detail" in text:
        return f"Mechanical, tactile, precise; {brief.lighting_style.lower()}; {styles}"
    if "mid" in text or "distant" in text or "wide" in text:
        return f"Grounded, hard-working, atmospheric; {brief.lighting_style.lower()}; {styles}"
    return f"{brief.lighting_style}; {styles}"
