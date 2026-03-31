"""Stage 7: reconstruct a markdown document from categorised extraction output."""

from __future__ import annotations

from pathlib import Path

from service.state.common import PipelineContext, markdown_with_frontmatter, read_json, relative_to, write_stage_manifest, write_text


STAGE_NUMBER = 7
STAGE_NAME = "markdown_reconstruction"


def _normalize_heading_text(markdown: str) -> str:
    """Normalize a heading block for duplicate-title comparison."""
    return markdown.lstrip("#").strip().lower()


def _load_llm_page_markdown(llm_pages_dir: Path, document_title: str) -> dict[int, str]:
    """Load markdown-ready page blocks from saved LLM page outputs."""
    page_markdown: dict[int, str] = {}
    if not llm_pages_dir.exists():
        return page_markdown

    for path in sorted(llm_pages_dir.glob("page_*.json")):
        page_payload = read_json(path)
        blocks = page_payload.get("blocks", [])
        if blocks:
            first_block = blocks[0]
            if (
                first_block.get("kind") == "heading"
                and _normalize_heading_text(first_block.get("markdown", "")) == document_title.strip().lower()
            ):
                blocks = blocks[1:]
        markdown_blocks = []
        for block in blocks:
            markdown = block.get("markdown", "").strip()
            if markdown:
                markdown_blocks.append(markdown)
        if markdown_blocks:
            page_markdown[int(page_payload["page_number"])] = "\n\n".join(markdown_blocks)
    return page_markdown


def run(ctx: PipelineContext) -> None:
    """Assemble the final markdown document from extracted pages and images."""
    categorisation = read_json(ctx.workspace_path("categorisation.json"))
    text_pages = read_json(ctx.workspace_path("extracted", "text_pages.json"))
    registry = read_json(ctx.workspace_path("image_registry.json"))
    llm_page_markdown = _load_llm_page_markdown(
        ctx.workspace_path("extracted", "llm_pages"),
        categorisation["document_title"],
    )

    images_by_page: dict[int, list[dict[str, object]]] = {}
    for image in registry["images"]:
        images_by_page.setdefault(image["page_number"], []).append(image)

    lines = [
        f"# {categorisation['document_title']}",
        "",
        f"- Document ID: `{ctx.document_id}`",
        f"- Primary type: `{categorisation['primary_type']}`",
        f"- Confidence: `{categorisation['confidence']}`",
        "",
    ]

    for page in text_pages["pages"]:
        lines.append(f"## Page {page['page_number']}")
        lines.append("")
        page_body = llm_page_markdown.get(page["page_number"], page["text"])
        if page_body:
            lines.append(page_body)
        else:
            lines.append("_No extractable text detected on this page in the MVP workflow._")
        lines.append("")
        for image in images_by_page.get(page["page_number"], []):
            lines.append(f"![{image['descriptor_slug']}]({image['local_path']})")
            lines.append("")

    if images_by_page.get(0):
        lines.append("## Unplaced Images")
        lines.append("")
        for image in images_by_page[0]:
            lines.append(f"![{image['descriptor_slug']}]({image['local_path']})")
            lines.append("")

    output_path = ctx.workspace_path("output.md")
    write_text(
        output_path,
        markdown_with_frontmatter(
            {
                "title": categorisation["document_title"],
                "path": relative_to(ctx.repo_root, output_path),
                "document_id": ctx.document_id,
                "artifact": "output",
                "primary_type": categorisation["primary_type"],
            },
            "\n".join(lines).strip(),
        ),
    )

    write_stage_manifest(
        ctx=ctx,
        stage_number=STAGE_NUMBER,
        stage_name=STAGE_NAME,
        status="success",
        output_files=[relative_to(ctx.repo_root, output_path)],
        warnings=["Stage 7 reconstructs markdown from layout-aware LLM blocks when available, with text-page fallback otherwise."],
        metrics={"page_count": text_pages["page_count"], "image_count": registry["image_count"]},
        data={"page_count": text_pages["page_count"], "image_count": registry["image_count"]},
    )
