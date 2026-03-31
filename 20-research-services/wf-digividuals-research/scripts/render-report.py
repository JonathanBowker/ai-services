#!/usr/bin/env python3
"""Render a study report markdown file from structured YAML.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Render `outputs/report.md` from `outputs/report.yaml`.

Inputs:
    A study slug.

Outputs:
    A rendered report markdown file.

Side effects:
    Reads YAML source material and writes a markdown report.

Runtime assumptions:
    Python 3 and a valid study output source file.
"""

from __future__ import annotations

import argparse
import sys

from research_repo import ROOT, render_study_report


def main() -> int:
    parser = argparse.ArgumentParser(description="Render outputs/report.md from outputs/report.yaml.")
    parser.add_argument("slug", help="Study slug to render.")
    args = parser.parse_args()

    try:
        target = render_study_report(ROOT, args.slug)
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
