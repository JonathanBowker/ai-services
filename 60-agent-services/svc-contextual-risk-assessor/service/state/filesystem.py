"""Filesystem helpers for bootstrap and resumable run-state management.

Purpose:
    Create the governed run directory structure and write manifest artifacts.
Inputs:
    Assessment path objects plus structured content to persist.
Outputs:
    Directories and JSON or Markdown files under `runs/`.
Side effects:
    Creates directories and writes files on disk.
Expected runtime context:
    Called by workflow code from the repository root during local development.
"""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from service.models.runtime import AssessmentPaths


STAGE_DIRECTORIES = (
    "intake",
    "normalized",
    "categorized",
    "extracted",
    "osint",
    "calibration",
)


def utc_now_iso() -> str:
    """Return the current timestamp in a stable UTC format."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def ensure_run_directories(paths: AssessmentPaths) -> None:
    """Create the standard run-state directory structure for an assessment."""
    paths.checkpoints_root.mkdir(parents=True, exist_ok=True)
    paths.logs_root.mkdir(parents=True, exist_ok=True)
    paths.manifests_root.mkdir(parents=True, exist_ok=True)
    paths.outputs_root.mkdir(parents=True, exist_ok=True)
    paths.assessment_checkpoint_dir.mkdir(parents=True, exist_ok=True)
    paths.assessment_log_dir.mkdir(parents=True, exist_ok=True)
    paths.assessment_output_dir.mkdir(parents=True, exist_ok=True)

    for stage_name in STAGE_DIRECTORIES:
        (paths.assessment_checkpoint_dir / stage_name).mkdir(parents=True, exist_ok=True)


def write_json(path: Path, payload: object) -> None:
    """Write structured JSON with stable formatting."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    """Write UTF-8 text content to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def copy_file(source: Path, destination: Path) -> None:
    """Copy a file into the governed run workspace."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
