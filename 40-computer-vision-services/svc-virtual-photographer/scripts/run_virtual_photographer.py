"""CLI runner for svc-virtual-photographer.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Run the virtual photographer workflow against a JSON or YAML shoot brief.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.workflows.orchestrator import VirtualPhotographerOrchestrator


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the virtual photographer workflow.")
    parser.add_argument(
        "--brief",
        default="examples/briefs/sample_editorial_shoot.yaml",
        help="Repo-relative or absolute path to the input brief file.",
    )
    parser.add_argument(
        "--run-id",
        default=datetime.now(timezone.utc).strftime("virtual-shoot-%Y%m%dT%H%M%SZ"),
        help="Unique run identifier.",
    )
    parser.add_argument(
        "--generate-images",
        action="store_true",
        help="Enable OpenAI image generation. Omit this flag for a dry-run planning pass.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    brief_path = Path(args.brief)
    if not brief_path.is_absolute():
        brief_path = REPO_ROOT / brief_path
    orchestrator = VirtualPhotographerOrchestrator(repo_root=REPO_ROOT)
    result = orchestrator.run(
        brief_path=brief_path,
        run_id=args.run_id,
        generate_images_enabled=args.generate_images,
    )
    print(f"Run complete: {result['run_id']}")
    print(f"Manifest: {result['manifest_path']}")
    print(f"Batch export: {result['batch_export_path']}")
    print(f"Shoot package: {result['shoot_package_path']}")
    print(f"Log: {result['log_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

