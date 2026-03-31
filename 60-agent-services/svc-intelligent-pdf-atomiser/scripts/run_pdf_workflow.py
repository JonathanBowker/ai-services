"""CLI entrypoint for running the PDF workflow against a single input file."""

from __future__ import annotations

import argparse
import sys
import traceback
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

try:
    from dotenv import load_dotenv  # type: ignore
except ImportError:  # pragma: no cover - fallback when dotenv is not installed
    load_dotenv = None

from service.state.common import PipelineError, build_context, configure_logging, get_logger  # noqa: E402
from service.workflows.orchestrator import run_pipeline  # noqa: E402


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments for the workflow runner."""
    parser = argparse.ArgumentParser(description="Run the intelligent PDF atomiser workflow.")
    parser.add_argument("--input", required=True, help="Path to the source PDF")
    parser.add_argument("--job-id", help="Optional stable job identifier")
    parser.add_argument("--start-stage", type=int, default=0, help="Stage number to start from")
    parser.add_argument("--end-stage", type=int, default=11, help="Stage number to stop at")
    parser.add_argument("--resume", action="store_true", help="Skip stages that already finished successfully")
    parser.add_argument("--verbose", action="store_true", help="Show info-level logs in the terminal")
    parser.add_argument("--debug", action="store_true", help="Show debug-level logs in the terminal")
    return parser.parse_args()


def main() -> int:
    """Execute the workflow CLI and translate failures into exit codes."""
    args = parse_args()
    ctx = None
    try:
        if load_dotenv is not None:
            load_dotenv(REPO_ROOT / ".env")
        ctx = build_context(REPO_ROOT, Path(args.input), job_id=args.job_id)
        logger = configure_logging(ctx, verbose=args.verbose, debug=args.debug)
        logger.info("CLI invocation started input=%s", args.input)
        run_pipeline(ctx, start_stage=args.start_stage, end_stage=args.end_stage, resume=args.resume)
    except PipelineError as exc:
        if ctx is not None:
            get_logger().error("Pipeline error: %s", exc)
        print(f"pipeline error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        if ctx is not None:
            get_logger().exception("Unexpected error: %s", exc)
        else:
            traceback.print_exc()
        print(f"unexpected error: {exc}", file=sys.stderr)
        return 1

    print(f"workflow completed for job {ctx.job_id}")
    print(f"workspace: {ctx.job_dir}")
    print(f"outputs: {ctx.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
