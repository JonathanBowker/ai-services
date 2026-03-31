#!/usr/bin/env python3
"""Export a study's YAML artefacts to JSON.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Export all YAML files inside a study to JSON for interoperability.

Inputs:
    A study slug and an optional output directory.

Outputs:
    JSON files written under the study output area or a supplied directory.

Side effects:
    Reads study files and writes JSON artefacts to disk.

Runtime assumptions:
    Run with Python 3 from any location. The script resolves repo paths via
    `research_repo`.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from research_repo import ROOT, export_study_yaml_to_json


def main() -> int:
    parser = argparse.ArgumentParser(description="Export all YAML files in a study to JSON.")
    parser.add_argument("slug", help="Study slug to export.")
    parser.add_argument(
        "--output-dir",
        help="Optional output directory. Defaults to studies/<slug>/outputs/exports.",
    )
    args = parser.parse_args()

    output_dir = Path(args.output_dir).resolve() if args.output_dir else None

    try:
        exported = export_study_yaml_to_json(ROOT, args.slug, output_dir)
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    for path in exported:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
