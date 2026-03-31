#!/usr/bin/env python3
"""Generate GPT-based metadata tags for images in a PixLex batch.

Inputs:
- source images from `data/inputs/batches/<batch>/`
- existing per-image metadata JSON from `runs/outputs/image_json/`
- `OPENAI_API_KEY` from the environment or `.env`
- optional model override via `OPENAI_IMAGE_TAG_MODEL`

Outputs:
- updated per-image metadata JSON files with GPT-generated fields

Side effects:
- calls the OpenAI API
- writes updated JSON metadata in place
- optionally writes debug logs to `runs/logs/` when `LOG_TO_FILE=1`

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.
"""

from __future__ import annotations

import argparse
import base64
import concurrent.futures
import json
import mimetypes
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from openai import OpenAI
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.runtime import BATCHES_DIR, OUTPUT_JSON_DIR, path_str

DEFAULT_IMAGE_TAG_MODEL = "gpt-5"
IMAGE_TAG_MODEL_ENV_VAR = "OPENAI_IMAGE_TAG_MODEL"


def _normalize_batch_name(batch: str | None) -> str | None:
    if batch is None:
        return None
    batch = str(batch).strip()
    if not batch:
        return None
    if os.path.isdir(batch):
        return batch
    if batch.isdigit():
        return f"batch_{int(batch):03d}"
    if batch.lower().startswith("batch_"):
        return batch
    return batch


def _iter_images(directory: str, exts: tuple[str, ...]):
    for root, _, files in os.walk(directory):
        for name in files:
            if name.lower().endswith(exts):
                yield os.path.join(root, name)


def _safe_mime(path: str) -> str:
    mime, _ = mimetypes.guess_type(path)
    return mime or "image/jpeg"


def _resize_to_jpeg_bytes(path: str, *, max_dim: int, quality: int) -> bytes:
    with Image.open(path) as img:
        img = img.convert("RGB")
        w, h = img.size
        scale = min(1.0, float(max_dim) / float(max(w, h))) if max_dim else 1.0
        if scale < 1.0:
            img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
        import io

        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=quality, optimize=True, progressive=True)
        return buf.getvalue()


def _dedupe_preserve_order(items: list[str]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for item in items:
        key = item.strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(item.strip())
    return out


def _clean_keywords(keywords) -> list[str]:
    if not keywords:
        return []
    if isinstance(keywords, str):
        parts = re.split(r"[,\n;]+", keywords)
        keywords = [p.strip() for p in parts if p.strip()]
    if not isinstance(keywords, list):
        return []
    cleaned: list[str] = []
    for kw in keywords:
        if not isinstance(kw, (str, int, float)):
            continue
        s = str(kw).strip()
        if not s:
            continue
        cleaned.append(s)
    return _dedupe_preserve_order(cleaned)


def resolve_tag_model(model: str | None = None) -> str:
    """Resolve the model for batch image tagging."""

    if model:
        return model
    return os.getenv(IMAGE_TAG_MODEL_ENV_VAR, DEFAULT_IMAGE_TAG_MODEL)


def _build_prompt(*, keyword_count: int) -> str:
    return (
        "Create a NEW metadata set for this image by assessing the full image content.\n\n"
        "Return STRICT JSON ONLY with exactly these keys:\n"
        '  - "title": brand-new title (max 12 words, do not copy any filename)\n'
        '  - "description": 1-2 sentences describing the full scene\n'
        f'  - "keywords": array of {keyword_count} concise keywords/phrases (2-4 words each), no duplicates\n'
        '  - "lighting": short phrase (e.g. \"bright daylight\", \"soft indoor warm light\", \"dramatic backlight\")\n'
        '  - "camera_distance": short phrase (e.g. \"close-up\", \"medium shot\", \"wide shot\")\n'
        '  - "lens_look": short phrase describing perspective (e.g. \"wide-angle perspective\", \"telephoto compression\", \"standard perspective\")\n'
        '  - "composition": short phrase (e.g. \"centered subject\", \"rule of thirds\", \"leading lines\")\n'
        '  - "primary_subject": short phrase describing the main subject\n\n'
        "Do not include any extra keys or commentary. Do not wrap in markdown."
    )


def _extract_exif_context(meta: dict) -> dict:
    out: dict = {}
    one = meta.get("1")
    if not isinstance(one, dict):
        return out

    def getv(key: str):
        v = one.get(key)
        if isinstance(v, dict):
            return v.get("value")
        return None

    for k in [
        "file_name",
        "mimetype",
        "file_type_extension",
        "make",
        "model",
        "lens_model",
        "focal_length",
        "fnumber",
        "exposure_time",
        "iso",
        "date_time_original",
        "create_date",
        "image_width",
        "image_height",
        "orientation",
    ]:
        val = getv(k)
        if val is not None and val != "":
            out[k] = val
    return out

def _load_dotenv_fallback(path: str = ".env", *, override: bool = False) -> None:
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
                if not key:
                    continue
                if override or key not in os.environ:
                    os.environ[key] = value
    except Exception:
        return


def _gpt_tag_one(
    *,
    client: OpenAI,
    image_path: str,
    metadata_json_path: str,
    model: str,
    max_dim: int,
    jpeg_quality: int,
    keyword_count: int,
    min_keywords: int,
    overwrite: bool,
) -> tuple[str, str]:
    try:
        with open(metadata_json_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
    except FileNotFoundError:
        return ("skipped", f"missing_metadata_json:{metadata_json_path}")
    except Exception as e:
        return ("failed", f"read_metadata_json:{type(e).__name__}:{e}")

    if not overwrite and isinstance(meta, dict) and isinstance(meta.get("gpt"), dict) and meta["gpt"].get("keywords"):
        return ("skipped", "already_tagged")

    try:
        jpeg_bytes = _resize_to_jpeg_bytes(image_path, max_dim=max_dim, quality=jpeg_quality)
        image_b64 = base64.b64encode(jpeg_bytes).decode()
        prompt = _build_prompt(keyword_count=keyword_count)
        exif_ctx = _extract_exif_context(meta) if isinstance(meta, dict) else {}
        exif_text = ""
        if exif_ctx:
            exif_text = "Existing EXIF context (may be incomplete): " + json.dumps(exif_ctx, ensure_ascii=False)

        resp = client.responses.create(
            model=model,
            text={"format": {"type": "json_object"}},
            input=[
                {
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": prompt},
                        *([{"type": "input_text", "text": exif_text}] if exif_text else []),
                        {"type": "input_image", "image_url": f"data:image/jpeg;base64,{image_b64}"},
                    ],
                }
            ],
        )
        text = resp.output_text.strip()
        try:
            payload = json.loads(text)
        except json.JSONDecodeError:
            # Some models may still add a small preface; fall back to extracting the first JSON object.
            start = text.find("{")
            end = text.rfind("}")
            if start != -1 and end != -1 and end > start:
                payload = json.loads(text[start : end + 1])
            else:
                raise

        title = payload.get("title")
        description = payload.get("description")
        keywords = _clean_keywords(payload.get("keywords"))
        lighting = payload.get("lighting")
        camera_distance = payload.get("camera_distance")
        lens_look = payload.get("lens_look")
        composition = payload.get("composition")
        primary_subject = payload.get("primary_subject")

        if len(keywords) < min_keywords:
            return ("failed", f"too_few_keywords:{len(keywords)}<{min_keywords}")

        now = datetime.now(timezone.utc).isoformat()
        meta["gpt"] = {
            "model": model,
            "prompt_version": "pixlex_gpt_tags_v2",
            "timestamp": now,
            "title": title,
            "description": description,
            "keywords": keywords,
            "lighting": lighting,
            "camera_distance": camera_distance,
            "lens_look": lens_look,
            "composition": composition,
            "primary_subject": primary_subject,
        }

        tmp_path = metadata_json_path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=4, ensure_ascii=False)
        os.replace(tmp_path, metadata_json_path)
        return ("ok", f"tagged:{os.path.basename(image_path)}")
    except json.JSONDecodeError:
        return ("failed", "non_json_model_output")
    except Exception as e:
        if type(e).__name__ == "AuthenticationError":
            return ("failed", "openai_auth_failed")
        return ("failed", f"{type(e).__name__}:{e}")


def main():
    parser = argparse.ArgumentParser(description="Generate GPT tags for images in a PixLex batch and write into governed per-image metadata JSON.")
    parser.add_argument(
        "--batch",
        required=True,
        help=f"Batch number/name/path (e.g. 102, batch_102, or {path_str(BATCHES_DIR)}/batch_102).",
    )
    parser.add_argument(
        "--batches-dir",
        default=path_str(BATCHES_DIR),
        help=f"Root batches directory (default: {path_str(BATCHES_DIR)}).",
    )
    parser.add_argument(
        "--json-dir",
        default=path_str(OUTPUT_JSON_DIR),
        help=f"Directory containing per-image metadata JSON (default: {path_str(OUTPUT_JSON_DIR)}).",
    )
    parser.add_argument(
        "--model",
        default=None,
        help=f"OpenAI model override (otherwise use {IMAGE_TAG_MODEL_ENV_VAR} or {DEFAULT_IMAGE_TAG_MODEL}).",
    )
    parser.add_argument("--workers", type=int, default=2, help="Concurrent workers (default: 2).")
    parser.add_argument("--limit", type=int, default=0, help="Process at most N images (default: 0 = no limit).")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing GPT tags in metadata JSON.")
    parser.add_argument(
        "--dotenv-override",
        action="store_true",
        help="Let values in `.env` override existing environment variables.",
    )
    parser.add_argument("--max-dim", type=int, default=1024, help="Resize longest edge to this many pixels (default: 1024).")
    parser.add_argument("--jpeg-quality", type=int, default=85, help="JPEG quality for uploads (default: 85).")
    parser.add_argument("--keyword-count", type=int, default=20, help="Number of keywords to request (default: 20).")
    parser.add_argument("--min-keywords", type=int, default=10, help="Minimum keywords required per image (default: 10).")
    args = parser.parse_args()

    _load_dotenv_fallback(override=args.dotenv_override)
    model = resolve_tag_model(args.model)
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY is missing.", file=sys.stderr)
        return 2
    if args.min_keywords < 1:
        print("❌ --min-keywords must be >= 1.", file=sys.stderr)
        return 2
    if args.keyword_count < args.min_keywords:
        print(f"❌ --keyword-count must be >= --min-keywords ({args.min_keywords}).", file=sys.stderr)
        return 2

    batch_norm = _normalize_batch_name(args.batch)
    if not batch_norm:
        print("❌ Invalid --batch.", file=sys.stderr)
        return 2

    batch_dir = batch_norm if os.path.isdir(batch_norm) else os.path.join(args.batches_dir, batch_norm)
    if not os.path.isdir(batch_dir):
        print(f"❌ Batch directory not found: {batch_dir}", file=sys.stderr)
        return 2

    os.makedirs(args.json_dir, exist_ok=True)

    exts = (".jpg", ".jpeg", ".png", ".gif", ".webp", ".tif", ".tiff", ".bmp")
    images = list(_iter_images(batch_dir, exts))
    images.sort()
    if args.limit and args.limit > 0:
        images = images[: args.limit]

    if not images:
        print("❌ No images found.", file=sys.stderr)
        return 2

    client = OpenAI()

    # Fast auth preflight (avoid spamming per-image failures).
    try:
        client.models.list()
    except Exception as e:
        if type(e).__name__ == "AuthenticationError":
            print("❌ openai_auth_failed (check OPENAI_API_KEY)", file=sys.stderr)
            return 2
        print(f"❌ openai_client_error:{type(e).__name__}:{e}", file=sys.stderr)
        return 2

    ok = 0
    skipped = 0
    failed = 0

    def job(image_path: str):
        stem = os.path.splitext(os.path.basename(image_path))[0]
        metadata_json_path = os.path.join(args.json_dir, f"{stem}_metadata.json")
        return _gpt_tag_one(
            client=client,
            image_path=image_path,
            metadata_json_path=metadata_json_path,
            model=model,
            max_dim=args.max_dim,
            jpeg_quality=args.jpeg_quality,
            keyword_count=args.keyword_count,
            min_keywords=args.min_keywords,
            overwrite=args.overwrite,
        )

    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as executor:
        futures = {executor.submit(job, p): p for p in images}
        for fut in concurrent.futures.as_completed(futures):
            status, info = fut.result()
            if status == "ok":
                ok += 1
                print(f"✅ {info}")
            elif status == "skipped":
                skipped += 1
                print(f"⏭️  {info}")
            else:
                failed += 1
                print(f"❌ {info}", file=sys.stderr)

    print(f"\nSummary: ok={ok} skipped={skipped} failed={failed} batch={batch_dir} model={model}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
