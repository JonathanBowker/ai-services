"""CLI entrypoint for initializing a contextual risk assessment run.

Purpose:
    Initialize a new assessment workspace and optionally ingest Stage 0A input documents.
Inputs:
    `--assessment-id`, optional `--input-dir`, plus company name, notes, and verbosity flags.
Outputs:
    Run directories, a run manifest, a stage status file, a starter assumptions log,
    and when provided, copied intake documents plus an intake manifest.
Side effects:
    Creates directories and files under `CRA_STORAGE_ROOT` and writes a pipeline log.
Expected runtime context:
    Run from this repository after optional `.env` loading; the full stage pipeline is not
    implemented yet, so this command currently initializes the governed workspace and Stage 0A.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

try:
    from dotenv import load_dotenv  # type: ignore
except ImportError:  # pragma: no cover
    load_dotenv = None

from service.logging.runtime import configure_logging  # noqa: E402
from service.models.runtime import RuntimeConfig  # noqa: E402
from service.workflows.bootstrap import bootstrap_assessment  # noqa: E402
from service.workflows.intake import initialize_assessment_with_intake  # noqa: E402


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments for assessment bootstrap."""
    parser = argparse.ArgumentParser(
        description="Initialize the contextual risk assessor workspace for a new assessment."
    )
    parser.add_argument("--assessment-id", required=True, help="Stable identifier for the assessment run.")
    parser.add_argument(
        "--input-dir",
        help="Optional directory containing source documents for Stage 0A intake.",
    )
    parser.add_argument("--company-name", help="Optional company or investment name for the manifest.")
    parser.add_argument("--notes", help="Optional free-text notes stored in the manifest.")
    parser.add_argument("--verbose", action="store_true", help="Emit info-level console logs.")
    parser.add_argument("--debug", action="store_true", help="Emit debug-level console logs.")
    return parser.parse_args()


def load_repo_env(env_path: Path) -> None:
    """Load repo-local environment variables with a stdlib fallback."""
    if load_dotenv is not None:
        load_dotenv(env_path)
        return

    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


def main() -> int:
    """Initialize the run scaffold, optionally perform Stage 0A, and print created locations."""
    args = parse_args()
    load_repo_env(REPO_ROOT / ".env")

    config = RuntimeConfig.from_env(REPO_ROOT)
    preview_runs_root = config.storage_root.resolve()
    preview_log_path = preview_runs_root / "logs" / args.assessment_id / "pipeline.log"
    configure_logging(
        preview_log_path,
        level=config.log_level,
        log_to_file=config.log_to_file,
        verbose=args.verbose,
        debug=args.debug,
    )

    if args.input_dir:
        paths, manifest, intake_manifest = initialize_assessment_with_intake(
            REPO_ROOT,
            args.assessment_id,
            Path(args.input_dir),
            company_name=args.company_name,
            notes=args.notes,
        )
        print(f"assessment initialized with intake: {manifest['assessment_id']}")
        print(f"accepted files: {intake_manifest['accepted_count']}")
        print(f"rejected files: {intake_manifest['rejected_count']}")
        print(f"intake manifest: {paths.intake_dir / 'manifest.json'}")
        print("next step: implement or invoke stage 0B normalization")
        return 0

    _, paths, manifest = bootstrap_assessment(
        REPO_ROOT,
        args.assessment_id,
        company_name=args.company_name,
        notes=args.notes,
    )

    print(f"assessment scaffold initialized: {manifest['assessment_id']}")
    print(f"checkpoint dir: {paths.assessment_checkpoint_dir}")
    print(f"log file: {paths.pipeline_log_path}")
    print(f"manifest: {paths.manifest_path}")
    print(f"outputs dir: {paths.assessment_output_dir}")
    print("next step: rerun with --input-dir to execute Stage 0A document intake")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
