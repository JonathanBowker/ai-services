#!/usr/bin/env python3
"""Group per-batch PixLex exports into broader batch-range artifacts.

Inputs:
- per-batch JSON and CSV files under `runs/outputs/batch_exports/` by default

Outputs:
- grouped range JSON and CSV files under `runs/outputs/grouped_exports/` by default

Side effects:
- creates the grouped output directory if needed
- optionally writes debug logs to `runs/logs/` when `LOG_TO_FILE=1`

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.runtime import OUTPUT_BATCHES_DIR, OUTPUT_GROUPED_DIR, configure_logging, ensure_runtime_dirs, path_str


DEFAULT_GROUP_RANGES = {
    "batch_0001_to_0029": range(1, 30),
    "batch_0030_to_0059": range(30, 60),
    "batch_0060_to_0089": range(60, 90),
    "batch_0090_to_0119": range(90, 120),
}


def _extract_batch_number(filename: str) -> int | None:
    match = re.match(r"batch_(\d{3,4})_metadata\.(json|csv)$", filename)
    if not match:
        return None
    return int(match.group(1))


def group_batch_outputs(source_dir: str, output_dir: str) -> list[str]:
    grouped_json = {group: [] for group in DEFAULT_GROUP_RANGES}
    grouped_csv = {group: [] for group in DEFAULT_GROUP_RANGES}
    csv_headers = None

    for filename in sorted(os.listdir(source_dir)):
        batch_number = _extract_batch_number(filename)
        if batch_number is None:
            continue

        group_name = next(
            (name for name, batch_range in DEFAULT_GROUP_RANGES.items() if batch_number in batch_range),
            None,
        )
        if group_name is None:
            continue

        file_path = os.path.join(source_dir, filename)
        if filename.endswith(".json"):
            with open(file_path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
            if isinstance(data, list):
                grouped_json[group_name].extend(data)
        elif filename.endswith(".csv"):
            with open(file_path, "r", encoding="utf-8") as handle:
                lines = handle.readlines()
            if lines:
                if csv_headers is None:
                    csv_headers = lines[0]
                grouped_csv[group_name].extend(lines[1:])

    os.makedirs(output_dir, exist_ok=True)

    written_files: list[str] = []
    for group_name in DEFAULT_GROUP_RANGES:
        json_path = os.path.join(output_dir, f"{group_name}_combined.json")
        with open(json_path, "w", encoding="utf-8") as json_handle:
            json.dump(grouped_json[group_name], json_handle, indent=4, ensure_ascii=False)
            json_handle.write("\n")
        written_files.append(json_path)

        csv_path = os.path.join(output_dir, f"{group_name}_combined.csv")
        with open(csv_path, "w", encoding="utf-8") as csv_handle:
            if csv_headers:
                csv_handle.write(csv_headers)
            csv_handle.writelines(grouped_csv[group_name])
        written_files.append(csv_path)

    return written_files


def main() -> int:
    ensure_runtime_dirs()
    logger = configure_logging("02_big_batch")
    parser = argparse.ArgumentParser(
        description="Group per-batch PixLex exports into ranged combined outputs."
    )
    parser.add_argument(
        "--input-dir",
        default=path_str(OUTPUT_BATCHES_DIR),
        help=f"Directory containing per-batch exports (default: {path_str(OUTPUT_BATCHES_DIR)}).",
    )
    parser.add_argument(
        "--output-dir",
        default=path_str(OUTPUT_GROUPED_DIR),
        help=f"Directory to write grouped outputs (default: {path_str(OUTPUT_GROUPED_DIR)}).",
    )
    args = parser.parse_args()

    if not os.path.isdir(args.input_dir):
        logger.error("Missing grouped input directory: %s", args.input_dir)
        raise SystemExit(f"❌ Missing grouped input directory: {args.input_dir}")

    written_files = group_batch_outputs(args.input_dir, args.output_dir)
    logger.info("Wrote %s grouped output files into %s", len(written_files), args.output_dir)
    print(f"✅ Wrote {len(written_files)} grouped output files into {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
