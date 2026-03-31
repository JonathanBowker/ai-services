"""Bootstrap workflow for initializing a contextual risk assessment run.

Purpose:
    Create the governed run workspace, starter manifests, and assumptions log.
Inputs:
    Repository root path, assessment id, and optional descriptive metadata.
Outputs:
    Files and directories under `runs/` that establish a resumable assessment.
Side effects:
    Creates directories, writes manifests, writes a starter assumptions log.
Expected runtime context:
    Invoked by `scripts/run_assessment.py` during scaffold initialization.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from service.logging.runtime import get_logger
from service.models.runtime import AssessmentPaths, RuntimeConfig
from service.state.filesystem import ensure_run_directories, utc_now_iso, write_json, write_text


EXPECTED_OUTPUT_FILES = [
    "contextual_risk_narrative_investor.md",
    "contextual_risk_narrative_portfolio.md",
    "gap_analysis_matrix_investor.md",
    "gap_analysis_matrix_portfolio.md",
    "risk_register_investor.md",
    "risk_register_portfolio.md",
    "action_plan_investor.md",
    "action_plan_portfolio.md",
]


def bootstrap_assessment(
    repo_root: Path,
    assessment_id: str,
    *,
    company_name: str | None = None,
    notes: str | None = None,
) -> tuple[RuntimeConfig, AssessmentPaths, dict[str, Any]]:
    """Initialize the run workspace and manifest for a new assessment."""
    config = RuntimeConfig.from_env(repo_root)
    paths = AssessmentPaths.build(repo_root, config.storage_root, assessment_id)
    ensure_run_directories(paths)

    manifest = {
        "assessment_id": assessment_id,
        "company_name": company_name or assessment_id,
        "notes": notes or "",
        "created_at": utc_now_iso(),
        "status": "initialized",
        "current_stage": "bootstrap",
        "repo": "svc-contextual-risk-assessor",
        "config": config.as_manifest_dict(),
        "paths": paths.as_manifest_dict(),
        "expected_outputs": EXPECTED_OUTPUT_FILES,
        "stage_directories": [
            "intake",
            "normalized",
            "categorized",
            "extracted",
            "osint",
            "calibration",
        ],
    }

    status = {
        "assessment_id": assessment_id,
        "status": "initialized",
        "updated_at": manifest["created_at"],
        "current_stage": "bootstrap",
        "next_stage": "0A",
    }

    assumptions_log = (
        "# Assumptions Log\n\n"
        "No assumptions recorded yet.\n"
    )

    write_json(paths.manifest_path, manifest)
    write_json(paths.status_path, status)
    write_text(paths.assumptions_log_path, assumptions_log)

    logger = get_logger()
    logger.info("Initialized assessment scaffold assessment_id=%s", assessment_id)
    logger.info("Run manifest written to %s", paths.manifest_path)

    return config, paths, manifest
