"""Documentation packager for svc-brand-concept-builder.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Package the selected concept and rationale into a human-readable markdown output.

Inputs:
    A validated brief, strategic frame, concept routes, selected route, and workflow state.

Outputs:
    Markdown content and a structured package payload dictionary.

Side effects:
    None.

Runtime assumptions:
    Pure Python 3 logic with no external dependencies.
"""

from __future__ import annotations

from service.models.brief import BrandBrief


def build_concept_package(
    brief: BrandBrief,
    strategic_frame: dict[str, object],
    concept_routes: list[dict[str, object]],
    selected_route: dict[str, object],
    workflow_state: dict[str, object],
) -> dict[str, object]:
    """Build the structured output package for the documenter role."""

    package = {
        "project_name": brief.project_name,
        "client_name": brief.client_name,
        "current_mode": workflow_state["current_mode"],
        "current_checkpoint": workflow_state["current_checkpoint"],
        "brief": {
            "objective": brief.objective,
            "audience": brief.audience,
            "deliverables": brief.deliverables,
            "constraints": brief.constraints,
        },
        "strategic_frame": strategic_frame,
        "concept_routes": concept_routes,
        "selected_route": selected_route,
        "recommended_next_steps": [
            "Pressure-test the chosen route with stakeholders against the stated constraints.",
            "Draft message variants for the top two use cases or channels.",
            "Translate the route into a presentation-ready outline or working deck.",
        ],
    }
    package["markdown"] = build_markdown_package(package)
    return package


def build_markdown_package(package: dict[str, object]) -> str:
    """Render a concept package as markdown."""

    selected = package["selected_route"]
    strategic_frame = package["strategic_frame"]
    routes = package["concept_routes"]
    brief = package["brief"]

    route_lines = []
    for route in routes:
        route_lines.append(
            "\n".join(
                [
                    f"### {route['name']}",
                    f"- Territory: {route['territory']}",
                    f"- Narrative: {route['narrative']}",
                    f"- Why it works: {route['why_it_works']}",
                ]
            )
        )

    return "\n\n".join(
        [
            f"# {package['project_name']} Brand Concept Package",
            "## Brief",
            f"- Objective: {brief['objective']}",
            f"- Audience: {', '.join(brief['audience'])}",
            f"- Deliverables: {', '.join(brief['deliverables'])}",
            f"- Constraints: {', '.join(brief['constraints'])}",
            "## Strategic Frame",
            f"- Strategic platform: {strategic_frame['strategic_platform']}",
            f"- Positioning: {strategic_frame['positioning']}",
            f"- Tension: {strategic_frame['strategic_tension']}",
            "## Messaging Pillars",
            "\n".join(f"- {pillar}" for pillar in strategic_frame["messaging_pillars"]),
            "## Concept Routes",
            "\n\n".join(route_lines),
            "## Recommended Route",
            f"- Name: {selected['name']}",
            f"- Territory: {selected['territory']}",
            f"- Narrative: {selected['narrative']}",
            "## Next Steps",
            "\n".join(f"- {step}" for step in package["recommended_next_steps"]),
        ]
    )

