"""Structured logging setup for svc-virtual-photographer.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.
"""

from __future__ import annotations

import logging
from pathlib import Path


def build_run_logger(name: str, log_dir: Path) -> tuple[logging.Logger, Path]:
    """Create a file-backed logger for a workflow run."""

    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / "pipeline.log"
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    for existing_handler in logger.handlers[:]:
        existing_handler.close()
        logger.removeHandler(existing_handler)
    logger.propagate = False
    handler = logging.FileHandler(log_path, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s"))
    logger.addHandler(handler)
    return logger, log_path

