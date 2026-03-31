"""CLI runner for the first working brand concept workflow.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Run the deterministic brand concept builder against a validated JSON or YAML brief.

Inputs:
    A brief path and optional run identifier.

Outputs:
    Workflow artifacts beneath `runs/checkpoints/`, `runs/logs/`, `runs/manifests/`,
    and `runs/outputs/`.

Side effects:
    Writes files to the repo runtime directories.

Runtime assumptions:
    Run from anywhere with Python 3. The script resolves the repo root relative
    to this file and uses the local service package directly.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.workflows.orchestrator import BrandConceptOrchestrator


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments for the workflow runner."""

    parser = argparse.ArgumentParser(description="Run the brand concept builder workflow.")
    parser.add_argument(
        "--brief",
        default="examples/briefs/sample_brand_brief.json",
        help="Repo-relative or absolute path to the input brief JSON or YAML file.",
    )
    parser.add_argument(
        "--run-id",
        default=datetime.now(timezone.utc).strftime("brand-concept-%Y%m%dT%H%M%SZ"),
        help="Unique identifier for the run. Defaults to a UTC timestamp.",
    )
    return parser.parse_args()


def main() -> int:
    """Execute the workflow and print the key artifact locations."""

    args = parse_args()
    brief_path = Path(args.brief)
    if not brief_path.is_absolute():
        brief_path = REPO_ROOT / brief_path

    orchestrator = BrandConceptOrchestrator(repo_root=REPO_ROOT)
    result = orchestrator.run(brief_path=brief_path, run_id=args.run_id)

    print(f"Run complete: {result['run_id']}")
    print(f"Manifest: {result['manifest_path']}")
    print(f"Package JSON: {result['package_json']}")
    print(f"Package Markdown: {result['package_markdown']}")
    print(f"Log: {result['log_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
