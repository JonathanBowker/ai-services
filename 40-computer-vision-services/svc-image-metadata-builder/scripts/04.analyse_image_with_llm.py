# ------------------------------------------------------------------------------
# Script Name: 04.analyse_image_with_llm.py
#
# Description:
# This script analyses a local image or a remote image URL using an OpenAI
# multimodal model. It supports both local file paths and HTTP image URLs, converting
# the image to base64 and sending it to OpenAI's API for visual and contextual analysis.
# The script uses environment variables (via dotenv) to securely load the OpenAI API key.
# The result is returned as natural language output from the model.
#
# Requirements:
# - Python 3.7+
# - openai, requests, python-dotenv
# - Set OPENAI_API_KEY in a .env file or your environment variables
# - Optional model override via OPENAI_IMAGE_ANALYSIS_MODEL
#
# Version: 1.0.0
# Author: Jonathan Bowker
#
# © Copyright Advanced Analytica Ltd, January 2025. All rights reserved.
# ------------------------------------------------------------------------------

from __future__ import annotations

import base64
import os
import requests
from openai import OpenAI
import mimetypes
import tempfile

DEFAULT_IMAGE_ANALYSIS_MODEL = "gpt-4o"
IMAGE_ANALYSIS_MODEL_ENV_VAR = "OPENAI_IMAGE_ANALYSIS_MODEL"


def _load_dotenv_fallback(path: str = ".env") -> None:
    if not os.path.exists(path):
        return
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip().strip("'\"")
                if key and key not in os.environ:
                    os.environ[key] = value
    except Exception:
        return


def resolve_analysis_model(model: str | None = None) -> str:
    """Resolve the model for single-image analysis."""

    if model:
        return model
    return os.getenv(IMAGE_ANALYSIS_MODEL_ENV_VAR, DEFAULT_IMAGE_ANALYSIS_MODEL)


def analyze_image_with_llm(image_path, *, model=None, prompt="Analyze this image."):
    _load_dotenv_fallback()
    model = resolve_analysis_model(model)

    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("OpenAI API key is missing. Set OPENAI_API_KEY in environment variables or in a .env file.")

    client = OpenAI()

    tmp_path = None
    try:
        # If the image path is a URL, download it and save locally.
        if image_path.startswith("http"):
            response = requests.get(image_path, stream=True, timeout=60)
            response.raise_for_status()
            suffix = os.path.splitext(image_path.split("?", 1)[0])[1] or ".jpg"
            fd, tmp_path = tempfile.mkstemp(prefix="pixlex_img_", suffix=suffix)
            os.close(fd)
            with open(tmp_path, "wb") as f:
                f.write(response.content)
            image_path = tmp_path

        mime_type, _ = mimetypes.guess_type(image_path)
        mime_type = mime_type or "image/jpeg"

        with open(image_path, "rb") as image_file:
            image_b64 = base64.b64encode(image_file.read()).decode()

        resp = client.responses.create(
            model=model,
            input=[
                {
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": prompt},
                        {"type": "input_image", "image_url": f"data:{mime_type};base64,{image_b64}"},
                    ],
                }
            ],
        )

        return resp.output_text
    finally:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except Exception:
                pass
