#!/usr/bin/env python3
"""Validate the digividuals research repo against its canonical structure.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Run repo-level structural validation and print warnings or errors.

Inputs:
    None. The repo root is resolved internally.

Outputs:
    Console validation results and a process exit code.

Side effects:
    None.

Runtime assumptions:
    Python 3 and access to the repo root.
"""

from __future__ import annotations

import sys

from research_repo import ROOT, validate_repo


def main() -> int:
    result = validate_repo(ROOT)

    for warning in result.warnings:
        print(f"WARNING: {warning}")

    if result.ok:
        print("Validation passed.")
        return 0

    for error in result.errors:
        print(f"ERROR: {error}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
