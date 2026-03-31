"""Stage 0A intake workflow for validating and copying input documents.

Purpose:
    Validate assessment source documents and copy supported files into the governed
    `runs/checkpoints/<assessment_id>/intake/` workspace.
Inputs:
    Repository root path, assessment id, and a source directory containing uploaded files.
Outputs:
    An intake manifest plus copied source files in the run workspace.
Side effects:
    Reads files from the source directory and writes copies and metadata into `runs/`.
Expected runtime context:
    Invoked by `scripts/run_assessment.py` as the first concrete assessment stage.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from service.logging.runtime import get_logger
from service.models.runtime import AssessmentPaths
from service.state.filesystem import copy_file, utc_now_iso, write_json
from service.workflows.bootstrap import bootstrap_assessment


SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".doc",
    ".xlsx",
    ".xls",
    ".csv",
    ".txt",
    ".md",
}


def initialize_assessment_with_intake(
    repo_root: Path,
    assessment_id: str,
    source_dir: Path,
    *,
    company_name: str | None = None,
    notes: str | None = None,
) -> tuple[AssessmentPaths, dict[str, Any], dict[str, Any]]:
    """Bootstrap an assessment and perform Stage 0A intake from a source directory."""
    _, paths, run_manifest = bootstrap_assessment(
        repo_root,
        assessment_id,
        company_name=company_name,
        notes=notes,
    )
    intake_manifest = ingest_input_documents(paths, source_dir)
    run_manifest["status"] = "intake_completed"
    run_manifest["current_stage"] = "0A"
    run_manifest["intake_manifest_path"] = _repo_relative(paths.intake_dir / "manifest.json", repo_root)
    run_manifest["input_summary"] = {
        "accepted_count": intake_manifest["accepted_count"],
        "rejected_count": intake_manifest["rejected_count"],
        "source_dir": intake_manifest["source_dir"],
    }
    write_json(paths.manifest_path, run_manifest)
    write_json(
        paths.status_path,
        {
            "assessment_id": assessment_id,
            "status": "intake_completed",
            "updated_at": utc_now_iso(),
            "current_stage": "0A",
            "next_stage": "0B",
        },
    )
    return paths, run_manifest, intake_manifest


def ingest_input_documents(paths: AssessmentPaths, source_dir: Path) -> dict[str, Any]:
    """Validate supported files and copy them into the intake workspace."""
    source_dir = source_dir.expanduser().resolve()
    if not source_dir.exists():
        raise FileNotFoundError(f"input directory does not exist: {source_dir}")
    if not source_dir.is_dir():
        raise NotADirectoryError(f"input path is not a directory: {source_dir}")

    accepted_files: list[dict[str, Any]] = []
    rejected_files: list[dict[str, Any]] = []
    logger = get_logger()

    for source_file in sorted(source_dir.iterdir()):
        if not source_file.is_file():
            continue
        extension = source_file.suffix.lower()
        if extension not in SUPPORTED_EXTENSIONS:
            rejected_files.append(
                {
                    "file_name": source_file.name,
                    "source_path": str(source_file),
                    "status": "rejected",
                    "reason": f"unsupported extension: {extension or '<none>'}",
                }
            )
            logger.warning("Rejected input file %s due to unsupported extension", source_file.name)
            continue

        destination = paths.intake_dir / source_file.name
        copy_file(source_file, destination)
        accepted_files.append(
            {
                "file_name": source_file.name,
                "extension": extension,
                "source_path": str(source_file),
                "stored_path": _repo_relative(destination, paths.repo_root),
                "size_bytes": source_file.stat().st_size,
                "status": "accepted",
                "uploaded_at": utc_now_iso(),
            }
        )
        logger.info("Accepted input file %s", source_file.name)

    intake_manifest = {
        "assessment_id": paths.assessment_id,
        "stage": "0A",
        "created_at": utc_now_iso(),
        "source_dir": str(source_dir),
        "accepted_count": len(accepted_files),
        "rejected_count": len(rejected_files),
        "accepted_files": accepted_files,
        "rejected_files": rejected_files,
        "supported_extensions": sorted(SUPPORTED_EXTENSIONS),
    }
    write_json(paths.intake_dir / "manifest.json", intake_manifest)
    return intake_manifest


def _repo_relative(path: Path, repo_root: Path) -> str:
    """Return a repo-relative path when possible."""
    try:
        return str(path.relative_to(repo_root))
    except ValueError:
        return str(path)
