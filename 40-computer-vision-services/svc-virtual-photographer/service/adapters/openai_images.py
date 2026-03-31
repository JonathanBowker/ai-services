"""OpenAI image generation adapter for svc-virtual-photographer.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Optionally call OpenAI image generation for shot prompts and persist image files.

Inputs:
    Prompt payloads, output directories, and model configuration.

Outputs:
    A list of generation results with optional image file paths.

Side effects:
    May write generated image files to disk and make paid API calls.

Runtime assumptions:
    Requires `OPENAI_API_KEY` and the `openai` Python package when generation is enabled.
"""

from __future__ import annotations

import base64
from datetime import datetime, timezone
import os
from pathlib import Path
from typing import Optional


def generate_images(
    prompts: list[dict[str, object]],
    output_dir: Path,
    model: str,
    generate_images_enabled: bool,
) -> list[dict[str, object]]:
    """Generate images when enabled, otherwise return dry-run results."""

    results = []
    output_dir.mkdir(parents=True, exist_ok=True)
    client = _build_client() if generate_images_enabled else None

    for prompt in prompts:
        result = {
            "shot_id": prompt["shot_id"],
            "shot_name": prompt["title"],
            "storyboard_panel": None,
            "prompt_text": prompt["positive_prompt"],
            "description": prompt["positive_prompt"],
            "model": model,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "lighting": _extract_clause(prompt["positive_prompt"], "Lighting: "),
            "camera_distance": _extract_clause(prompt["positive_prompt"], "Camera distance: "),
            "lens_look": _extract_clause(prompt["positive_prompt"], "Lens look: "),
            "composition": _extract_clause(prompt["positive_prompt"], "Composition: "),
            "primary_subject": _extract_clause(prompt["positive_prompt"], "Subject: "),
            "size": prompt["size"],
            "status": "planned",
            "image_path": None,
            "file_size": None,
        }

        if client is not None:
            response = client.images.generate(
                model=model,
                prompt=str(prompt["positive_prompt"]),
                size=str(prompt["size"]),
                quality=str(prompt["quality"]),
            )
            image_bytes = base64.b64decode(response.data[0].b64_json)
            image_path = output_dir / f"{prompt['shot_id']}.png"
            image_path.write_bytes(image_bytes)
            result["status"] = "generated"
            result["image_path"] = str(image_path)
            result["file_size"] = f"{round(image_path.stat().st_size / 1024)} kB"

        results.append(result)
    return results


def _build_client():
    from openai import OpenAI

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY is required when --generate-images is enabled.")
    return OpenAI(api_key=api_key)


def _extract_clause(prompt_text: str, marker: str) -> Optional[str]:
    if marker not in prompt_text:
        return None
    remainder = prompt_text.split(marker, 1)[1]
    return remainder.split(". ", 1)[0].strip().rstrip(".")
