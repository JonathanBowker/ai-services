"""Stage 3: extract page text and image hints from screenshots and PDF data."""

from __future__ import annotations

from service.state.common import PipelineContext, get_logger, read_json, relative_to, write_json, write_stage_manifest, write_validated_json
from service.adapters.openai_extraction import get_openai_page_extractor
from service.core.pdf_tools import count_pages, extract_images, extract_text_fragments, extract_text_pages, render_pdf_pages


STAGE_NUMBER = 3
STAGE_NAME = "llm_text_and_image_extraction"


def _ensure_screenshots(ctx: PipelineContext, expected_page_count: int) -> tuple[list[object], list[str]]:
    """Ensure a complete screenshot set exists before vision extraction starts."""
    active_input_pdf = ctx.active_input_pdf()
    screenshots_dir = ctx.workspace_path("screenshots")
    screenshot_paths = sorted(screenshots_dir.glob("page_*.png"))
    if len(screenshot_paths) == expected_page_count and all(path.exists() for path in screenshot_paths):
        return screenshot_paths, []

    warnings = [
        f"Stage 3 detected {len(screenshot_paths)} screenshots for {expected_page_count} pages; rerendering screenshots before extraction."
    ]
    screenshots_dir.mkdir(parents=True, exist_ok=True)
    rendered_pages, render_warnings = render_pdf_pages(active_input_pdf, screenshots_dir)
    warnings.extend(render_warnings)
    screenshot_paths = sorted(screenshots_dir.glob("page_*.png"))
    if len(rendered_pages) != expected_page_count or len(screenshot_paths) != expected_page_count:
        raise FileNotFoundError(
            f"Unable to prepare screenshots for all pages: expected {expected_page_count}, rendered {len(rendered_pages)}, found {len(screenshot_paths)}"
        )
    return screenshot_paths, warnings


def _merge_visual_hints(image_index: list[dict[str, object]], page_visuals: dict[int, list[dict[str, str]]]) -> list[str]:
    """Merge page-level visual hints from the LLM into extracted image records."""
    warnings: list[str] = []
    images_by_page: dict[int, list[dict[str, object]]] = {}
    for image in image_index:
        page_number = int(image.get("page_number") or 0)
        images_by_page.setdefault(page_number, []).append(image)

    for page_number, images in images_by_page.items():
        visuals = page_visuals.get(page_number, [])
        if visuals and len(visuals) != len(images):
            warnings.append(
                f"LLM detected {len(visuals)} visual elements on page {page_number} but direct extraction produced {len(images)} images."
            )
        for image, visual in zip(images, visuals):
            image["type_hint"] = visual.get("type_hint", image.get("type_hint", "image"))
            image["llm_summary"] = visual.get("summary", "")
            if visual.get("caption"):
                image["llm_caption"] = visual["caption"]
    return warnings


def run(ctx: PipelineContext) -> None:
    """Run text and image extraction, using OpenAI vision when configured."""
    logger = get_logger()
    active_input_pdf = ctx.active_input_pdf()
    data = active_input_pdf.read_bytes()
    page_count = count_pages(data, active_input_pdf)
    native_text_page_items = extract_text_pages(active_input_pdf)
    fragments = extract_text_fragments(data, active_input_pdf)
    text_pages = {
        "document_id": ctx.document_id,
        "page_count": len(native_text_page_items),
        "pages": native_text_page_items,
    }

    extracted_dir = ctx.workspace_path("extracted")
    images_dir = extracted_dir / "images"
    images_dir.mkdir(parents=True, exist_ok=True)
    llm_pages_dir = extracted_dir / "llm_pages"
    llm_pages_dir.mkdir(parents=True, exist_ok=True)

    warnings: list[str] = []
    extraction_mode = "native-fallback"
    page_visuals: dict[int, list[dict[str, str]]] = {}

    extractor = get_openai_page_extractor(ctx)
    if extractor is not None:
        logger.info("Stage 3 using OpenAI vision extraction model=%s", extractor.model)
        llm_page_items = []
        screenshot_paths, screenshot_warnings = _ensure_screenshots(ctx, page_count)
        warnings.extend(screenshot_warnings)
        for page_number, screenshot_path in enumerate(screenshot_paths, start=1):
            support_text = native_text_page_items[page_number - 1]["text"] if page_number - 1 < len(native_text_page_items) else ""
            parsed_path = llm_pages_dir / f"page_{page_number:02d}.json"
            response_path = llm_pages_dir / f"page_{page_number:02d}.response.json"

            if parsed_path.exists():
                logger.info("Reusing existing LLM extraction for page %s", page_number)
                parsed_payload = read_json(parsed_path)
            else:
                result = extractor.extract_page(screenshot_path, page_number, support_text)
                write_json(parsed_path, result.parsed)
                write_json(response_path, result.raw_response)
                parsed_payload = result.parsed

            text = parsed_payload["text"].strip()
            llm_page_items.append(
                {
                    "page_number": page_number,
                    "text": text,
                    "char_count": len(text),
                    "extraction_confidence": parsed_payload["extraction_confidence"],
                }
            )
            page_visuals[page_number] = list(parsed_payload.get("visual_elements", []))

        if llm_page_items:
            text_pages["page_count"] = len(llm_page_items)
            text_pages["pages"] = llm_page_items
            extraction_mode = "openai-vision"
            fragments = [page["text"] for page in llm_page_items if page["text"]]
        else:
            warnings.append("OpenAI extraction produced no page items; using native fallback.")

    text_pages_path = extracted_dir / "text_pages.json"
    write_validated_json(text_pages_path, text_pages, ctx.schema_root, "text_pages.schema.json")

    image_index, image_warnings = extract_images(data, images_dir, active_input_pdf)
    warnings.extend(image_warnings)
    warnings.extend(_merge_visual_hints(image_index, page_visuals))
    image_index_payload = {
        "document_id": ctx.document_id,
        "image_count": len(image_index),
        "images": image_index,
    }
    image_index_path = extracted_dir / "image_index.json"
    write_validated_json(image_index_path, image_index_payload, ctx.schema_root, "image_index.schema.json")

    output_files = [
        relative_to(ctx.repo_root, text_pages_path),
        relative_to(ctx.repo_root, image_index_path),
    ]
    output_files.extend(relative_to(ctx.repo_root, images_dir / image["filename"]) for image in image_index)
    output_files.extend(relative_to(ctx.repo_root, path) for path in sorted(llm_pages_dir.glob("*.json")))

    write_stage_manifest(
        ctx=ctx,
        stage_number=STAGE_NUMBER,
        stage_name=STAGE_NAME,
        status="success",
        output_files=output_files,
        warnings=warnings + [
            "Stage 3 uses OpenAI vision extraction when configured, with native PDF extraction as the fallback path."
        ],
        metrics={
            "page_count": len(text_pages["pages"]),
            "text_fragment_count": len(fragments),
            "image_count": len(image_index),
        },
        data={
            "page_count": len(text_pages["pages"]),
            "image_count": len(image_index),
            "used_ocr": False,
            "low_confidence": not fragments,
            "extraction_mode": extraction_mode,
        },
    )
