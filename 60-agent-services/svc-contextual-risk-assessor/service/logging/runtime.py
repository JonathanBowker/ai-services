"""Logging setup for contextual risk assessment workflows.

Purpose:
    Configure predictable console and file logging for scaffold runs.
Inputs:
    Log path, configured log level, and verbosity flags.
Outputs:
    A configured logger instance for workflow use.
Side effects:
    Creates file-log parents when enabled and attaches logging handlers.
Expected runtime context:
    Used by CLI entrypoints before workflow execution begins.
"""

from __future__ import annotations

import logging
from pathlib import Path


LOGGER_NAME = "svc_contextual_risk_assessor"


def configure_logging(
    log_path: Path,
    *,
    level: str = "INFO",
    log_to_file: bool = True,
    verbose: bool = False,
    debug: bool = False,
) -> logging.Logger:
    """Configure repository-standard console and file logging."""
    logger = logging.getLogger(LOGGER_NAME)
    logger.handlers.clear()
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(_console_level(verbose=verbose, debug=debug))
    logger.addHandler(console_handler)

    if log_to_file:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setFormatter(formatter)
        file_handler.setLevel(_coerce_level(level))
        logger.addHandler(file_handler)

    return logger


def get_logger() -> logging.Logger:
    """Return the shared repo logger."""
    return logging.getLogger(LOGGER_NAME)


def _console_level(*, verbose: bool, debug: bool) -> int:
    if debug:
        return logging.DEBUG
    if verbose:
        return logging.INFO
    return logging.WARNING


def _coerce_level(level: str) -> int:
    return getattr(logging, level.upper(), logging.INFO)
