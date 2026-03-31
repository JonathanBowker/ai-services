"""Creative role helpers for deterministic concept route generation.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Translate the strategic frame into named concept routes and a recommended route.

Inputs:
    A validated `BrandBrief` and the strategist's output dictionary.

Outputs:
    A list of concept routes plus a selected route.

Side effects:
    None.

Runtime assumptions:
    Pure Python 3 logic with no model calls.
"""

from __future__ import annotations

from service.models.brief import BrandBrief


def build_concept_routes(
    brief: BrandBrief, strategic_frame: dict[str, object], route_count: int = 3
) -> list[dict[str, object]]:
    """Generate a small, deterministic set of concept routes."""

    platform = str(strategic_frame["strategic_platform"])
    tone = ", ".join(brief.desired_tone[:2])
    benefit_anchor = brief.brand_truths[0]

    routes = [
        {
            "route_id": "route_1",
            "name": "Proof You Can Feel",
            "territory": (
                f"Lead with tangible evidence that {benefit_anchor.lower()} creates a "
                "better customer experience right now."
            ),
            "narrative": (
                f"{brief.project_name} makes the promise of the category concrete, "
                f"credible, and emotionally satisfying through {tone.lower()} delivery."
            ),
            "why_it_works": "It connects quickly to the brief's need for clarity and trust.",
            "tone_of_voice": brief.desired_tone,
        },
        {
            "route_id": "route_2",
            "name": "Ritual With Momentum",
            "territory": (
                f"Position {brief.project_name} as the brand that turns everyday usage "
                "into a meaningful forward step."
            ),
            "narrative": (
                f"Instead of selling features alone, the brand frames each interaction as "
                f"a repeatable advantage. {platform}"
            ),
            "why_it_works": "It links strategic relevance with a memorable, ownable story.",
            "tone_of_voice": brief.desired_tone,
        },
        {
            "route_id": "route_3",
            "name": "Cut Through The Clutter",
            "territory": (
                "Take a sharper stance against sameness and make distinction the central "
                "creative idea."
            ),
            "narrative": (
                f"{brief.project_name} rejects vague category polish and speaks with clear, "
                f"human confidence about why it matters."
            ),
            "why_it_works": "It creates strong memorability when the category feels noisy.",
            "tone_of_voice": brief.desired_tone,
        },
    ]
    return routes[:route_count]


def select_route(brief: BrandBrief, routes: list[dict[str, object]]) -> dict[str, object]:
    """Choose the most balanced route for the brief."""

    if any("launch" in deliverable.lower() for deliverable in brief.deliverables):
        return routes[1]
    if any("bold" in tone.lower() for tone in brief.desired_tone):
        return routes[2]
    return routes[0]

