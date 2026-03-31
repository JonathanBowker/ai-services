#!/usr/bin/env python3
"""Append a source-grounding stub to a study register.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Add a new source stub to `analysis/secondary-source-register.yaml`.

Inputs:
    A study slug plus source metadata from the command line.

Outputs:
    An updated source register written to the study analysis directory.

Side effects:
    Reads and rewrites the source register YAML file.

Runtime assumptions:
    Python 3 with YAML support available in the environment.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from research_repo import ROOT, RepoValidationError, load_yaml_file


def append_source_stub(study_slug: str, source_id: str, title: str, organization: str, publication_date: str | None, url: str | None) -> Path:
    study_root = ROOT / "studies" / study_slug
    target = study_root / "analysis" / "secondary-source-register.yaml"
    if not target.exists():
        raise RepoValidationError(f"Missing source register: {target}")

    document = load_yaml_file(target)
    sources = document.get("secondary_source_register")
    if not isinstance(sources, list):
        raise RepoValidationError(f"Invalid source register format: {target}")

    sources.append(
        {
            "source_id": source_id,
            "title": title,
            "organization": organization,
            "publication_date": publication_date,
            "source_type": "report",
            "access_type": "public",
            "audience_or_scope": "Fill in the source audience or scope.",
            "methodology_summary": "Fill in the source methodology, sample, and limitations.",
            "relevance": "Explain why this source matters to the study.",
            "study_applicability": "Explain what this source can and cannot support for this study.",
            "url": url,
            "file_ref": None,
            "notes": "Record uncertainty, recency issues, or caveats here."
        }
    )

    try:
        import yaml  # type: ignore
    except ImportError as exc:
        raise RepoValidationError("PyYAML is required to update the source register with this script.") from exc

    target.write_text(yaml.safe_dump(document, sort_keys=False, allow_unicode=False), encoding="utf-8")
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description="Append a starter entry to a study's secondary source register.")
    parser.add_argument("study_slug", help="Study slug to update.")
    parser.add_argument("source_id", help="Stable source ID such as acfe-2024-rttn.")
    parser.add_argument("title", help="Source title.")
    parser.add_argument("organization", help="Publishing organization.")
    parser.add_argument("--publication-date", help="Publication date in YYYY-MM-DD or YYYY format.")
    parser.add_argument("--url", help="Source URL.")
    args = parser.parse_args()

    try:
        target = append_source_stub(
            args.study_slug,
            args.source_id,
            args.title,
            args.organization,
            args.publication_date,
            args.url,
        )
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
