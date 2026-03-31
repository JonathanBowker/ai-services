#!/usr/bin/env python3
"""Convert the governed dataset CSV into per-shoot JSON outputs.

Inputs:
- `runs/outputs/datasets/datasets_knowledge_base.csv` by default

Outputs:
- one JSON file per shoot under `runs/outputs/shoot_jsons/` by default

Side effects:
- creates output directories if they do not already exist
- optionally writes debug logs to `runs/logs/` when `LOG_TO_FILE=1`

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.runtime import DATASETS_DIR, SHOOT_JSONS_DIR, configure_logging, ensure_runtime_dirs, path_str

DEFAULT_CSV_PATH = path_str(DATASETS_DIR / "datasets_knowledge_base.csv")
DEFAULT_OUTPUT_DIRECTORY = path_str(SHOOT_JSONS_DIR)


def _safe_shoot_filename(shoot_key: int | str) -> str:
    if isinstance(shoot_key, int):
        return f"shoot_{shoot_key:04d}.json"
    safe = re.sub(r"[^a-zA-Z0-9_-]+", "-", str(shoot_key).strip()).strip("-") or "unknown"
    return f"shoot_{safe}.json"


def convert_csv_to_json_by_shoot(csv_filepath: str, output_directory: str) -> list[str]:
    grouped_data: dict[int | str, list[dict[str, object]]] = {}

    with open(csv_filepath, mode="r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)

        for row in reader:
            entry = {
                "dataset_id": row.get("dataset_id", "").strip(),
                "artist": row.get("artist", "").strip(),
                "file_name": row.get("file_name", "").strip(),
                "image_title": row.get("image_title", "").strip(),
                "image_description": row.get("image_description", "").strip(),
                "image_keywords": row.get("image_keywords", "").strip(),
                "image_url": row.get("image_url", "").strip(),
                "ip_protection": row.get("ip_protection", "").strip(),
                "orientation": row.get("orientation", "").strip(),
            }

            shoot_value = row.get("linked_shoot", "").strip()
            if shoot_value.isdigit():
                entry["linked_shoot"] = int(shoot_value)
                shoot_key: int | str = int(shoot_value)
            else:
                entry["linked_shoot"] = shoot_value
                shoot_key = shoot_value or "unknown"

            grouped_data.setdefault(shoot_key, []).append(entry)

    os.makedirs(output_directory, exist_ok=True)

    written_files: list[str] = []
    for shoot_key, entries in grouped_data.items():
        file_path = os.path.join(output_directory, _safe_shoot_filename(shoot_key))
        with open(file_path, mode="w", encoding="utf-8") as handle:
            json.dump(entries, handle, indent=4, ensure_ascii=False)
            handle.write("\n")
        print(f"Written {len(entries)} entries to {file_path}")
        written_files.append(file_path)

    return written_files


def main() -> int:
    ensure_runtime_dirs()
    logger = configure_logging("03_batch_transform_csv_to_json")
    parser = argparse.ArgumentParser(
        description="Convert a knowledge-base CSV into per-shoot JSON files."
    )
    parser.add_argument(
        "--csv-path",
        default=DEFAULT_CSV_PATH,
        help=f"Input CSV path (default: {DEFAULT_CSV_PATH}).",
    )
    parser.add_argument(
        "--output-dir",
        default=DEFAULT_OUTPUT_DIRECTORY,
        help=f"Output directory for per-shoot JSON files (default: {DEFAULT_OUTPUT_DIRECTORY}).",
    )
    args = parser.parse_args()

    if not os.path.exists(args.csv_path):
        logger.error("Missing CSV input: %s", args.csv_path)
        print(f"❌ Missing CSV input: {args.csv_path}", file=sys.stderr)
        return 2

    written_files = convert_csv_to_json_by_shoot(args.csv_path, args.output_dir)
    logger.info("Wrote %s per-shoot JSON files into %s", len(written_files), args.output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
