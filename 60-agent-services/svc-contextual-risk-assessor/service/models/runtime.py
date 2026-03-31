"""Runtime configuration and path models for contextual risk assessment runs.

Purpose:
    Centralize environment-backed runtime settings and run-path derivation.
Inputs:
    Repository root path plus `CRA_*` environment variables.
Outputs:
    Typed configuration and assessment workspace path objects.
Side effects:
    None.
Expected runtime context:
    Imported by CLI entrypoints and workflow helpers inside this repository.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os
from typing import Any


def _env_flag(name: str, default: bool) -> bool:
    """Parse a boolean-like environment variable with a safe default."""
    raw_value = os.getenv(name)
    if raw_value is None:
        return default
    return raw_value.strip().lower() in {"1", "true", "yes", "on"}


def _resolve_storage_root(repo_root: Path, raw_value: str) -> Path:
    """Resolve storage paths relative to the repo root when needed."""
    candidate = Path(raw_value).expanduser()
    if candidate.is_absolute():
        return candidate.resolve()
    return (repo_root / candidate).resolve()


@dataclass(frozen=True)
class RuntimeConfig:
    """Environment-backed runtime settings for the scaffold workflow."""

    repo_root: Path
    storage_root: Path
    research_provider: str
    model_agent_1: str
    model_agent_3: str
    model_agent_5: str
    model_agent_6: str
    tier_shift_auto_rerun: bool
    human_checkpoint: str
    log_level: str
    log_to_file: bool

    @classmethod
    def from_env(cls, repo_root: Path) -> "RuntimeConfig":
        """Build a runtime configuration object from repo-local environment variables."""
        return cls(
            repo_root=repo_root,
            storage_root=_resolve_storage_root(repo_root, os.getenv("CRA_STORAGE_ROOT", "./runs")),
            research_provider=os.getenv("CRA_RESEARCH_PROVIDER", "openai-web-search"),
            model_agent_1=os.getenv("CRA_MODEL_AGENT_1", "gpt-5-mini"),
            model_agent_3=os.getenv("CRA_MODEL_AGENT_3", "gpt-5"),
            model_agent_5=os.getenv("CRA_MODEL_AGENT_5", "gpt-5"),
            model_agent_6=os.getenv("CRA_MODEL_AGENT_6", "gpt-5-mini"),
            tier_shift_auto_rerun=_env_flag("CRA_TIER_SHIFT_AUTO_RERUN", True),
            human_checkpoint=os.getenv("CRA_HUMAN_CHECKPOINT", "end_only"),
            log_level=os.getenv("CRA_LOG_LEVEL", "INFO").upper(),
            log_to_file=_env_flag("CRA_LOG_TO_FILE", True),
        )

    def as_manifest_dict(self) -> dict[str, Any]:
        """Return a JSON-friendly view of the runtime config."""
        return {
            "storage_root": str(self.storage_root),
            "research_provider": self.research_provider,
            "models": {
                "agent_1": self.model_agent_1,
                "agent_3": self.model_agent_3,
                "agent_5": self.model_agent_5,
                "agent_6": self.model_agent_6,
            },
            "tier_shift_auto_rerun": self.tier_shift_auto_rerun,
            "human_checkpoint": self.human_checkpoint,
            "log_level": self.log_level,
            "log_to_file": self.log_to_file,
        }


@dataclass(frozen=True)
class AssessmentPaths:
    """Filesystem paths for a single assessment run."""

    repo_root: Path
    runs_root: Path
    assessment_id: str
    checkpoints_root: Path
    logs_root: Path
    manifests_root: Path
    outputs_root: Path
    assessment_checkpoint_dir: Path
    assessment_log_dir: Path
    assessment_output_dir: Path
    intake_dir: Path
    normalized_dir: Path
    categorized_dir: Path
    extracted_dir: Path
    osint_dir: Path
    calibration_dir: Path
    manifest_path: Path
    pipeline_log_path: Path
    status_path: Path
    assumptions_log_path: Path

    @classmethod
    def build(cls, repo_root: Path, runs_root: Path, assessment_id: str) -> "AssessmentPaths":
        """Construct the standard run paths for a stable assessment id."""
        checkpoints_root = runs_root / "checkpoints"
        logs_root = runs_root / "logs"
        manifests_root = runs_root / "manifests"
        outputs_root = runs_root / "outputs"
        assessment_checkpoint_dir = checkpoints_root / assessment_id
        assessment_log_dir = logs_root / assessment_id
        assessment_output_dir = outputs_root / assessment_id
        return cls(
            repo_root=repo_root,
            runs_root=runs_root,
            assessment_id=assessment_id,
            checkpoints_root=checkpoints_root,
            logs_root=logs_root,
            manifests_root=manifests_root,
            outputs_root=outputs_root,
            assessment_checkpoint_dir=assessment_checkpoint_dir,
            assessment_log_dir=assessment_log_dir,
            assessment_output_dir=assessment_output_dir,
            intake_dir=assessment_checkpoint_dir / "intake",
            normalized_dir=assessment_checkpoint_dir / "normalized",
            categorized_dir=assessment_checkpoint_dir / "categorized",
            extracted_dir=assessment_checkpoint_dir / "extracted",
            osint_dir=assessment_checkpoint_dir / "osint",
            calibration_dir=assessment_checkpoint_dir / "calibration",
            manifest_path=manifests_root / f"{assessment_id}.json",
            pipeline_log_path=assessment_log_dir / "pipeline.log",
            status_path=assessment_checkpoint_dir / "status.json",
            assumptions_log_path=assessment_checkpoint_dir / "assumptions_log.md",
        )

    def as_manifest_dict(self) -> dict[str, str]:
        """Return repo-relative strings for manifest output."""
        return {
            "runs_root": _safe_relative(self.runs_root, self.repo_root),
            "checkpoint_dir": _safe_relative(self.assessment_checkpoint_dir, self.repo_root),
            "intake_dir": _safe_relative(self.intake_dir, self.repo_root),
            "log_dir": _safe_relative(self.assessment_log_dir, self.repo_root),
            "output_dir": _safe_relative(self.assessment_output_dir, self.repo_root),
            "manifest_path": _safe_relative(self.manifest_path, self.repo_root),
            "pipeline_log_path": _safe_relative(self.pipeline_log_path, self.repo_root),
            "status_path": _safe_relative(self.status_path, self.repo_root),
            "assumptions_log_path": _safe_relative(self.assumptions_log_path, self.repo_root),
        }


def _safe_relative(path: Path, base: Path) -> str:
    """Return a repo-relative path when possible, otherwise an absolute string."""
    try:
        return str(path.relative_to(base))
    except ValueError:
        return str(path)
