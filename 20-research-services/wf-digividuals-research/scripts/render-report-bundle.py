#!/usr/bin/env python3
"""Render the bundled report outputs for a study.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Render report, summary, and data-summary markdown outputs from structured YAML.

Inputs:
    A study slug.

Outputs:
    Rendered markdown files under the study outputs directory.

Side effects:
    Reads YAML sources and writes markdown outputs.

Runtime assumptions:
    Python 3 and a valid canonical study structure.
"""

from __future__ import annotations

import argparse
import sys

from research_repo import ROOT, render_study_report_bundle


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render outputs/report.md, outputs/summary.md, and outputs/data-summary.md from structured YAML sources."
    )
    parser.add_argument("slug", help="Study slug to render.")
    args = parser.parse_args()

    try:
        rendered = render_study_report_bundle(ROOT, args.slug)
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    for path in rendered:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
