#!/usr/bin/env python3
"""Export batch metadata into governed knowledge-base CSV and JSON outputs.

Inputs:
- `runs/outputs/batch_exports/<batch>_metadata.json` by default

Outputs:
- `runs/outputs/datasets/datasets_knowledge_base.json`
- `runs/outputs/datasets/datasets_knowledge_base.csv`

Side effects:
- creates dataset output directories if they do not already exist
- optionally writes debug logs to `runs/logs/` when `LOG_TO_FILE=1`

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.runtime import (
    DATASETS_DIR,
    OUTPUT_BATCHES_DIR,
    configure_logging,
    ensure_runtime_dirs,
    path_str,
)


def _normalize_batch_name(batch: str | None) -> str | None:
    if batch is None:
        return None
    batch = str(batch).strip()
    if not batch:
        return None
    if batch.isdigit():
        return f"batch_{int(batch):03d}"
    if batch.lower().startswith("batch_"):
        return batch
    return batch


def _kw_to_csv_string(keywords) -> str:
    if keywords is None:
        return ""
    if isinstance(keywords, str):
        return keywords.strip()
    if isinstance(keywords, list):
        return ",".join([str(k).strip() for k in keywords if str(k).strip()])
    return ""


def _count_keywords_csv_string(s: str) -> int:
    if not s:
        return 0
    return len([p for p in (x.strip() for x in s.split(",")) if p])


def main():
    ensure_runtime_dirs()
    logger = configure_logging("07_export_batch_to_knowledge_base")
    parser = argparse.ArgumentParser(
        description="Export PixLex batch metadata into governed datasets_knowledge_base JSON and CSV records."
    )
    parser.add_argument("--batch", required=True, help="Batch number/name (e.g. 102 or batch_102).")
    parser.add_argument(
        "--input-json",
        default=None,
        help=f"Path to batch export JSON (default: {path_str(OUTPUT_BATCHES_DIR)}/<batch>_metadata.json).",
    )
    parser.add_argument(
        "--output-json",
        default=None,
        help=f"Path to write output JSON (default: {path_str(DATASETS_DIR)}/datasets_knowledge_base.json).",
    )
    parser.add_argument(
        "--output-csv",
        default=None,
        help=f"Path to write output CSV (default: {path_str(DATASETS_DIR)}/datasets_knowledge_base.csv).",
    )
    parser.add_argument(
        "--min-keywords",
        type=int,
        default=10,
        help="Minimum number of comma-separated keywords required (default: 10).",
    )
    parser.add_argument(
        "--require-gpt",
        action="store_true",
        help="Only export records that have GPT tags (gpt_model present).",
    )
    args = parser.parse_args()

    batch = _normalize_batch_name(args.batch)
    if not batch:
        logger.error("Invalid --batch argument.")
        print("❌ Invalid --batch.", file=sys.stderr)
        return 2

    input_json = args.input_json or path_str(OUTPUT_BATCHES_DIR / f"{batch}_metadata.json")
    output_json = args.output_json or path_str(DATASETS_DIR / "datasets_knowledge_base.json")
    output_csv = args.output_csv or path_str(DATASETS_DIR / "datasets_knowledge_base.csv")

    if args.min_keywords < 0:
        logger.error("Invalid --min-keywords value: %s", args.min_keywords)
        print("❌ --min-keywords must be >= 0.", file=sys.stderr)
        return 2

    with open(input_json, "r", encoding="utf-8") as f:
        records = json.load(f)

    if not isinstance(records, list):
        logger.error("Expected a list in %s", input_json)
        print(f"❌ Expected a list in {input_json}", file=sys.stderr)
        return 2

    os.makedirs(os.path.dirname(output_json) or ".", exist_ok=True)

    out = []
    skipped_no_gpt = 0
    skipped_too_few_keywords = 0

    for r in records:
        if not isinstance(r, dict):
            continue

        if args.require_gpt and not r.get("gpt_model"):
            skipped_no_gpt += 1
            continue

        keywords_str = _kw_to_csv_string(r.get("keywords_final") or r.get("keywords"))
        kw_count = _count_keywords_csv_string(keywords_str)
        if kw_count < args.min_keywords:
            skipped_too_few_keywords += 1
            continue

        file_name = r.get("image_id")
        out.append(
            {
                "dataset_id": r.get("image_id"),
                "artist": r.get("artist"),
                "file_name": file_name,
                "image_title": r.get("title_final") or r.get("title"),
                "image_description": r.get("image_description_final") or r.get("image_description"),
                "image_keywords": keywords_str,
                "image_url": r.get("source_url") or "",
                "ip_protection": r.get("ip_protection"),
                "linked_shoot": r.get("shoot_number"),
                "orientation": r.get("orientation"),
                "gpt_model": r.get("gpt_model"),
                "gpt_timestamp": r.get("gpt_timestamp"),
                "gpt_prompt_version": r.get("gpt_prompt_version"),
                "gpt_lighting": r.get("gpt_lighting"),
                "gpt_camera_distance": r.get("gpt_camera_distance"),
                "gpt_lens_look": r.get("gpt_lens_look"),
                "gpt_composition": r.get("gpt_composition"),
                "gpt_primary_subject": r.get("gpt_primary_subject"),
            }
        )

    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=4, ensure_ascii=False)

    if out:
        with open(output_csv, "w", newline="", encoding="utf-8") as f:
            fieldnames = list(out[0].keys())
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            w.writerows(out)

    print(
        f"✅ Exported {len(out)} records to {output_json} (csv: {output_csv}) "
        f"skipped_no_gpt={skipped_no_gpt} skipped_too_few_keywords={skipped_too_few_keywords}"
    )
    logger.info(
        "Exported %s records to %s and %s (skipped_no_gpt=%s skipped_too_few_keywords=%s)",
        len(out),
        output_json,
        output_csv,
        skipped_no_gpt,
        skipped_too_few_keywords,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
