"""Strategist role helpers for deterministic concept development.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Turn a validated brief into a strategic frame that can guide concept work.

Inputs:
    A validated `BrandBrief`.

Outputs:
    A dictionary containing audience framing, positioning, messaging, and risks.

Side effects:
    None.

Runtime assumptions:
    Pure Python 3 logic with no network calls.
"""

from __future__ import annotations

from service.models.brief import BrandBrief


def build_strategic_frame(brief: BrandBrief) -> dict[str, object]:
    """Create a deterministic strategic frame from the incoming brief."""

    primary_audience = brief.audience[0]
    core_truth = brief.brand_truths[0]
    pressure = brief.competitive_context[0]

    strategic_platform = (
        f"Make {brief.project_name} the brand that turns {primary_audience.lower()} "
        f"into a visible, repeatable advantage."
    )
    positioning = (
        f"{brief.project_name} should stand for {core_truth.lower()} delivered with "
        f"confidence and human clarity, not category noise."
    )
    tension = (
        f"The audience wants the outcome promised by {brief.category.lower()}, but the "
        f"market often feels crowded or undifferentiated next to {pressure}."
    )

    messaging_pillars = [
        f"Proof: Show how {core_truth.lower()} becomes credible in real customer moments.",
        f"Ease: Remove friction against the stated objective of {brief.objective.lower()}",
        f"Distinctiveness: Signal a meaningfully different stance from {pressure}.",
    ]

    risks = [
        "Over-indexing on generic category language instead of a lived customer benefit.",
        f"Violating the stated constraint: {brief.constraints[0]}",
        "Packaging a polished concept before the rationale is explicit enough to defend.",
    ]

    return {
        "brief_summary": brief.objective,
        "audience_definition": brief.audience,
        "problem_statement": brief.problem_statement,
        "strategic_tension": tension,
        "positioning": positioning,
        "strategic_platform": strategic_platform,
        "messaging_pillars": messaging_pillars,
        "risks_and_assumptions": risks + brief.assumptions,
    }

