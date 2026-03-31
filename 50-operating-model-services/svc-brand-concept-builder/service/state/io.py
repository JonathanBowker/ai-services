"""Artifact writing helpers for svc-brand-concept-builder.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Persist structured workflow state, manifests, and markdown outputs.

Inputs:
    Dictionaries, lists, strings, and filesystem paths.

Outputs:
    JSON and markdown files on disk.

Side effects:
    Creates parent directories and writes files.

Runtime assumptions:
    Python 3 standard library only.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def ensure_dir(path: Path) -> Path:
    """Create a directory if needed and return it."""

    path.mkdir(parents=True, exist_ok=True)
    return path


def write_json(path: Path, payload: Any) -> Path:
    """Write JSON with stable indentation and trailing newline."""

    ensure_dir(path.parent)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path


def write_markdown(path: Path, content: str) -> Path:
    """Write markdown content with a trailing newline."""

    ensure_dir(path.parent)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")
    return path

