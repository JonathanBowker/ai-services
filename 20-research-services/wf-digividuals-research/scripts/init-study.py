#!/usr/bin/env python3
"""Initialize a new study from the canonical repo template.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Create a new study scaffold under `studies/<study-slug>/`.

Inputs:
    A study slug and an optional title.

Outputs:
    A newly created study directory tree.

Side effects:
    Writes study files and directories to disk.

Runtime assumptions:
    Python 3 and access to the bundled template structure.
"""

from __future__ import annotations

import argparse
import sys

from research_repo import ROOT, initialize_study


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize a new canonical study scaffold.")
    parser.add_argument("slug", help="Lowercase hyphenated study slug.")
    parser.add_argument("--title", help="Optional study title.")
    args = parser.parse_args()

    try:
        target = initialize_study(ROOT, args.slug, args.title)
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
