"""Stage 8: score reconstruction quality, graph quality, token usage, and cost."""

from __future__ import annotations

import re
from pathlib import Path

from service.state.common import (
    PipelineContext,
    load_config,
    markdown_with_frontmatter,
    read_json,
    relative_to,
    write_stage_manifest,
    write_text,
    write_validated_json,
)


STAGE_NUMBER = 8
STAGE_NAME = "accuracy_verification"


def _word_set(text: str) -> set[str]:
    """Tokenize text into a simple lowercase alphanumeric word set."""
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def _aggregate_openai_usage(*response_roots: Path) -> dict[str, int]:
    """Aggregate token usage across saved OpenAI response payloads."""
    totals = {
        "input_tokens": 0,
        "cached_input_tokens": 0,
        "output_tokens": 0,
        "reasoning_tokens": 0,
        "total_tokens": 0,
    }
    for response_root in response_roots:
        if not response_root.exists():
            continue
        for response_path in sorted(response_root.glob("*.response.json")):
            response = read_json(response_path)
            usage = response.get("usage", {})
            input_details = usage.get("input_tokens_details", {})
            output_details = usage.get("output_tokens_details", {})
            totals["input_tokens"] += int(usage.get("input_tokens", 0))
            totals["cached_input_tokens"] += int(input_details.get("cached_tokens", 0))
            totals["output_tokens"] += int(usage.get("output_tokens", 0))
            totals["reasoning_tokens"] += int(output_details.get("reasoning_tokens", 0))
            totals["total_tokens"] += int(usage.get("total_tokens", 0))
    return totals


def _empty_token_usage() -> dict[str, int]:
    """Return a zeroed token-usage payload in the shared report shape."""
    return {
        "input_tokens": 0,
        "cached_input_tokens": 0,
        "output_tokens": 0,
        "reasoning_tokens": 0,
        "total_tokens": 0,
    }


def _token_usage_by_stage(ctx: PipelineContext) -> dict[str, dict[str, int]]:
    """Break token usage out by workflow stage so expensive steps are visible in reports."""
    return {
        "stage_3_extraction": _aggregate_openai_usage(ctx.workspace_path("extracted", "llm_pages")),
        "stage_4_categorisation": _aggregate_openai_usage(ctx.workspace_path("classification")),
        "stage_11_entity_extraction": _aggregate_openai_usage(ctx.workspace_path("entity_extraction")),
    }


def _validate_stage11_graph(ctx: PipelineContext) -> dict[str, object] | None:
    """Validate the generated brand graph and return a lightweight QA report."""
    graph_path = ctx.workspace_path("brand_graph.jsonld")
    if not graph_path.exists():
        return None

    graph_payload = read_json(graph_path)
    graph_nodes = list(graph_payload.get("@graph", []))
    issues: list[str] = []

    node_ids = [str(node.get("@id", "")).strip() for node in graph_nodes if isinstance(node, dict)]
    duplicate_node_ids = len(node_ids) - len(set(node_ids))
    if duplicate_node_ids:
        issues.append("Brand graph contains duplicate node IDs.")

    brand_node = next((node for node in graph_nodes if node.get("@type") == "brando:Brand"), None)
    policy_refs = []
    if isinstance(brand_node, dict):
        policy_refs = [str(item.get("@id", "")).strip() for item in brand_node.get("brando:hasPolicy", []) if isinstance(item, dict)]
    duplicate_policy_refs = len(policy_refs) - len(set(policy_refs))
    if duplicate_policy_refs:
        issues.append("Brand graph contains duplicate brand-to-policy references.")

    policy_node_ids = {
        str(node.get("@id", "")).strip()
        for node in graph_nodes
        if isinstance(node, dict) and node.get("@type") == "brando:Policy"
    }
    missing_policy_refs = sorted(ref for ref in set(policy_refs) if ref and ref not in policy_node_ids)
    if missing_policy_refs:
        issues.append("Brand graph references policies that are not present as policy nodes.")

    unreferenced_policy_nodes = sorted(policy_id for policy_id in policy_node_ids if policy_id not in set(policy_refs))
    if unreferenced_policy_nodes:
        issues.append("Brand graph contains policy nodes that are not linked from the brand node.")

    overlong_fields = 0
    for node in graph_nodes:
        if not isinstance(node, dict):
            continue
        for key in ("brando:toneOfVoice", "schema:description", "brando:logo", "brando:typography", "brando:iconography", "brando:imageryStyles"):
            value = node.get(key)
            if isinstance(value, str) and len(value) > 1200:
                overlong_fields += 1
    if overlong_fields:
        issues.append("Brand graph contains overlong summary fields that likely flatten too much source detail.")

    score = 1.0
    score -= min(duplicate_node_ids * 0.15, 0.45)
    score -= min(duplicate_policy_refs * 0.01, 0.35)
    score -= min(len(missing_policy_refs) * 0.05, 0.2)
    score -= min(len(unreferenced_policy_nodes) * 0.02, 0.15)
    score -= min(overlong_fields * 0.1, 0.2)
    score = round(max(score, 0.0), 3)

    return {
        "score": score,
        "issues": issues,
        "metrics": {
            "node_count": len(graph_nodes),
            "policy_reference_count": len(policy_refs),
            "duplicate_node_id_count": duplicate_node_ids,
            "duplicate_policy_reference_count": duplicate_policy_refs,
            "missing_policy_reference_count": len(missing_policy_refs),
            "unreferenced_policy_node_count": len(unreferenced_policy_nodes),
            "overlong_summary_field_count": overlong_fields,
        },
    }


def _estimate_openai_cost_usd(ctx: PipelineContext, token_usage: dict[str, int]) -> float:
    """Estimate API cost from token totals and configured pricing."""
    pricing = load_config(ctx, "openai").get("pricing", {})
    cached_input_tokens = token_usage["cached_input_tokens"]
    billable_input_tokens = max(token_usage["input_tokens"] - cached_input_tokens, 0)
    cost = (
        (billable_input_tokens / 1_000_000) * float(pricing.get("input_per_million_usd", 0.0))
        + (cached_input_tokens / 1_000_000) * float(pricing.get("cached_input_per_million_usd", 0.0))
        + (token_usage["output_tokens"] / 1_000_000) * float(pricing.get("output_per_million_usd", 0.0))
    )
    return round(cost, 6)


def run(ctx: PipelineContext) -> None:
    """Write deterministic verification reports for the reconstructed document."""
    markdown = ctx.workspace_path("output.md").read_text(encoding="utf-8")
    text_pages = read_json(ctx.workspace_path("extracted", "text_pages.json"))
    registry = read_json(ctx.workspace_path("image_registry.json"))

    extracted_text = "\n".join(page["text"] for page in text_pages["pages"])
    source_words = _word_set(extracted_text)
    markdown_words = _word_set(markdown)
    word_recall = 1.0 if not source_words else len(source_words & markdown_words) / len(source_words)
    image_placement = 1.0 if registry["image_count"] == 0 else markdown.count("![") / registry["image_count"]
    structure_score = 1.0 if markdown.count("## Page") == text_pages["page_count"] else 0.5
    token_usage_by_stage = _token_usage_by_stage(ctx)
    token_usage = _empty_token_usage()
    for stage_usage in token_usage_by_stage.values():
        for key, value in stage_usage.items():
            token_usage[key] += int(value)
    estimated_openai_cost_usd = _estimate_openai_cost_usd(ctx, token_usage)
    graph_validation = _validate_stage11_graph(ctx)
    score_parts = [word_recall, min(image_placement, 1.0), structure_score]
    if graph_validation is not None:
        score_parts.append(float(graph_validation["score"]))
    overall_score = round(sum(score_parts) / len(score_parts), 3)

    report = {
        "document_id": ctx.document_id,
        "overall_score": overall_score,
        "text_fidelity_score": round(word_recall, 3),
        "image_placement_score": round(min(image_placement, 1.0), 3),
        "structure_score": round(structure_score, 3),
        "token_usage": token_usage,
        "token_usage_by_stage": token_usage_by_stage,
        "estimated_openai_cost_usd": estimated_openai_cost_usd,
        "issues": [],
    }
    if graph_validation is not None:
        report["graph_validation"] = graph_validation
    if word_recall < 0.75:
        report["issues"].append("Markdown text coverage is low relative to extracted text.")
    if image_placement < 1.0:
        report["issues"].append("Not all extracted images were referenced in the markdown output.")
    if graph_validation is not None:
        report["issues"].extend(str(issue) for issue in graph_validation["issues"])

    report_json = ctx.workspace_path("accuracy_report.json")
    report_md = ctx.workspace_path("accuracy_report.md")
    write_validated_json(report_json, report, ctx.schema_root, "accuracy_report.schema.json")
    issue_lines = [f"- {issue}" for issue in report["issues"]]
    if not issue_lines:
        issue_lines = ["- No major issues detected in the MVP verification pass."]

    markdown_lines = [
        f"# Accuracy Report for {ctx.document_id}",
        "",
        f"- Overall score: `{report['overall_score']}`",
        f"- Text fidelity: `{report['text_fidelity_score']}`",
        f"- Image placement: `{report['image_placement_score']}`",
        f"- Structure: `{report['structure_score']}`",
    ]
    if graph_validation is not None:
        markdown_lines.append(f"- Graph score: `{graph_validation['score']}`")
    markdown_lines.extend(
        [
            f"- Input tokens: `{report['token_usage']['input_tokens']}`",
            f"- Cached input tokens: `{report['token_usage']['cached_input_tokens']}`",
            f"- Output tokens: `{report['token_usage']['output_tokens']}`",
            f"- Reasoning tokens: `{report['token_usage']['reasoning_tokens']}`",
            f"- Total tokens: `{report['token_usage']['total_tokens']}`",
            f"- Estimated OpenAI cost (USD): `{report['estimated_openai_cost_usd']}`",
            "",
            "## Token Usage by Stage",
            "",
            f"- Stage 3 extraction total tokens: `{report['token_usage_by_stage']['stage_3_extraction']['total_tokens']}`",
            f"- Stage 4 categorisation total tokens: `{report['token_usage_by_stage']['stage_4_categorisation']['total_tokens']}`",
            f"- Stage 11 entity extraction total tokens: `{report['token_usage_by_stage']['stage_11_entity_extraction']['total_tokens']}`",
        ]
    )
    if graph_validation is not None:
        markdown_lines.extend(
            [
                "",
                "## Graph Validation",
                "",
                f"- Score: `{graph_validation['score']}`",
                f"- Node count: `{graph_validation['metrics']['node_count']}`",
                f"- Policy refs: `{graph_validation['metrics']['policy_reference_count']}`",
                f"- Duplicate node IDs: `{graph_validation['metrics']['duplicate_node_id_count']}`",
                f"- Duplicate policy refs: `{graph_validation['metrics']['duplicate_policy_reference_count']}`",
                f"- Missing policy refs: `{graph_validation['metrics']['missing_policy_reference_count']}`",
                f"- Unreferenced policy nodes: `{graph_validation['metrics']['unreferenced_policy_node_count']}`",
                f"- Overlong summary fields: `{graph_validation['metrics']['overlong_summary_field_count']}`",
            ]
        )

    write_text(
        report_md,
        markdown_with_frontmatter(
            {
                "title": f"Accuracy Report for {ctx.document_id}",
                "document_id": ctx.document_id,
                "artifact": "accuracy-report",
            },
            "\n".join([*markdown_lines, "", "## Issues", "", *issue_lines]),
        ),
    )

    write_stage_manifest(
        ctx=ctx,
        stage_number=STAGE_NUMBER,
        stage_name=STAGE_NAME,
        status="success",
        output_files=[relative_to(ctx.repo_root, report_json), relative_to(ctx.repo_root, report_md)],
        warnings=["Stage 8 uses deterministic text, structure, and graph heuristics instead of full screenshot-vs-markdown visual verification."],
        metrics={"overall_score": overall_score, "total_tokens": token_usage["total_tokens"], "estimated_openai_cost_usd": estimated_openai_cost_usd},
        data=report,
    )
