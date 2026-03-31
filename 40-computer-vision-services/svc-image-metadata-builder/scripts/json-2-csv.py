#!/usr/bin/env python3
"""Flatten per-image PixLex JSON metadata files into a single CSV export.

Inputs:
- per-image metadata JSON files under `runs/outputs/image_json/` by default

Outputs:
- one combined CSV file under `runs/outputs/image_csv/` by default

Side effects:
- creates the CSV output directory if needed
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

from service.runtime import OUTPUT_CSV_DIR, OUTPUT_JSON_DIR, configure_logging, ensure_runtime_dirs, path_str


DEFAULT_OUTPUT_FILE = OUTPUT_CSV_DIR / "batch-all_combined_metadata.csv"


def flatten_json(json_data):
    """Flatten nested PixLex metadata into a single CSV-ready record."""

    flattened_data = {}
    for section, section_value in json_data.items():
        if isinstance(section_value, dict):
            for key, value in section_value.items():
                if isinstance(value, dict) and "value" in value:
                    flattened_data[value["key_formatted"]] = value["value"]
                else:
                    flattened_data[key] = value
        else:
            flattened_data[section] = section_value
    return flattened_data


def convert_json_dir_to_csv(json_dir: str, csv_file: str) -> int:
    os.makedirs(os.path.dirname(csv_file) or ".", exist_ok=True)

    all_data = []
    fieldnames = set()
    processed_files = []

    for filename in sorted(os.listdir(json_dir)):
        if not filename.endswith(".json"):
            continue
        json_path = os.path.join(json_dir, filename)
        try:
            with open(json_path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
            flattened = flatten_json(data)
            all_data.append(flattened)
            fieldnames.update(flattened.keys())
            processed_files.append(filename)
        except (json.JSONDecodeError, FileNotFoundError) as exc:
            print(f"❌ Error processing {filename}: {exc}")

    if not all_data:
        print("⚠️ No valid JSON files found in the directory.")
        return 1

    with open(csv_file, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=sorted(fieldnames))
        writer.writeheader()
        writer.writerows(all_data)

    print(f"✅ Combined {len(processed_files)} JSON files into {csv_file}")
    return 0


def main() -> int:
    ensure_runtime_dirs()
    logger = configure_logging("json_2_csv")
    parser = argparse.ArgumentParser(
        description="Flatten per-image metadata JSON into a single CSV export."
    )
    parser.add_argument(
        "--json-dir",
        default=path_str(OUTPUT_JSON_DIR),
        help=f"Directory containing JSON metadata files (default: {path_str(OUTPUT_JSON_DIR)}).",
    )
    parser.add_argument(
        "--output-file",
        default=path_str(DEFAULT_OUTPUT_FILE),
        help=f"Output CSV path (default: {path_str(DEFAULT_OUTPUT_FILE)}).",
    )
    args = parser.parse_args()

    if not os.path.isdir(args.json_dir):
        logger.error("Missing JSON input directory: %s", args.json_dir)
        raise SystemExit(f"❌ Missing JSON input directory: {args.json_dir}")

    status = convert_json_dir_to_csv(args.json_dir, args.output_file)
    if status == 0:
        logger.info("Wrote combined CSV export to %s", args.output_file)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
