"""Runtime paths and logging helpers for ``svc-image-metadata-builder``.

This module centralizes the governed repo structure for the service so the
script entrypoints can share the same path defaults and optional file logging.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.
"""

from __future__ import annotations

import logging
import os
import re
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]

CONFIG_DIR = Path("config")
SCHEMAS_DIR = Path("schemas")
DATA_DIR = Path("data")
DATA_INPUTS_DIR = DATA_DIR / "inputs"
BATCHES_DIR = DATA_INPUTS_DIR / "batches"
RUNS_DIR = Path("runs")
RUNS_CHECKPOINTS_DIR = RUNS_DIR / "checkpoints"
RUNS_LOGS_DIR = RUNS_DIR / "logs"
RUNS_MANIFESTS_DIR = RUNS_DIR / "manifests"
RUNS_OUTPUTS_DIR = RUNS_DIR / "outputs"
DATASETS_DIR = RUNS_OUTPUTS_DIR / "datasets"
OUTPUT_JSON_DIR = RUNS_OUTPUTS_DIR / "image_json"
OUTPUT_CSV_DIR = RUNS_OUTPUTS_DIR / "image_csv"
OUTPUT_BATCHES_DIR = RUNS_OUTPUTS_DIR / "batch_exports"
OUTPUT_GROUPED_DIR = RUNS_OUTPUTS_DIR / "grouped_exports"
SHOOT_JSONS_DIR = RUNS_OUTPUTS_DIR / "shoot_jsons"

GOVERNED_DIRECTORIES = (
    CONFIG_DIR,
    SCHEMAS_DIR,
    DATA_INPUTS_DIR,
    RUNS_CHECKPOINTS_DIR,
    RUNS_LOGS_DIR,
    RUNS_MANIFESTS_DIR,
    RUNS_OUTPUTS_DIR,
    BATCHES_DIR,
    DATASETS_DIR,
    OUTPUT_JSON_DIR,
    OUTPUT_CSV_DIR,
    OUTPUT_BATCHES_DIR,
    OUTPUT_GROUPED_DIR,
    SHOOT_JSONS_DIR,
)


def path_str(path: Path) -> str:
    """Return a stable POSIX-style relative path string for CLI defaults."""

    return path.as_posix()


def ensure_runtime_dirs() -> None:
    """Create the governed runtime directories used by the service."""

    for directory in GOVERNED_DIRECTORIES:
        (REPO_ROOT / directory).mkdir(parents=True, exist_ok=True)


def env_flag(name: str, default: bool = False) -> bool:
    """Interpret a truthy environment variable."""

    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _safe_slug(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", text).strip("_") or "service"


def current_log_dir() -> Path:
    """Return the active log directory, allowing an env override."""

    override = os.getenv("IMAGE_METADATA_BUILDER_LOG_DIR")
    if override:
        return Path(override).expanduser()
    return REPO_ROOT / RUNS_LOGS_DIR


def log_path_for(script_name: str) -> Path:
    """Return the default file path for a script log."""

    return current_log_dir() / f"{_safe_slug(script_name)}.log"


def configure_logging(script_name: str) -> logging.Logger:
    """Configure console logging and optional file logging for a script."""

    level_name = "DEBUG" if env_flag("DEBUG") else os.getenv("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)
    logger_name = f"svc_image_metadata_builder.{_safe_slug(script_name)}"
    logger = logging.getLogger(logger_name)
    if getattr(logger, "_svc_image_metadata_builder_configured", False):
        return logger

    logger.setLevel(level)
    logger.propagate = False

    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")

    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    if env_flag("LOG_TO_FILE"):
        log_path = log_path_for(script_name)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    logger._svc_image_metadata_builder_configured = True  # type: ignore[attr-defined]
    return logger
