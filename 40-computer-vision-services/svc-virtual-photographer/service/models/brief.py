"""Brief loading and validation helpers for svc-virtual-photographer.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Load and validate JSON or YAML shoot briefs for the virtual photographer workflow.

Inputs:
    JSON or YAML brief files that follow the shoot brief schema.

Outputs:
    A normalized `ShootBrief` dataclass.

Side effects:
    Reads files from disk.

Runtime assumptions:
    Python 3 with PyYAML available.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

import yaml


REQUIRED_FIELDS = {
    "project_name": str,
    "client_name": str,
    "shoot_name": str,
    "creative_goal": str,
    "brand_context": str,
    "audience": list,
    "hero_subject": str,
    "deliverables": list,
    "visual_style": list,
    "location_style": str,
    "lighting_style": str,
    "props": list,
    "wardrobe": list,
    "constraints": list,
    "aspect_ratio": str,
    "orientation": str,
    "shot_count": int,
    "notes": str,
}


@dataclass
class ShootBrief:
    """Normalized shoot brief used by the virtual photographer workflow."""

    project_name: str
    client_name: str
    shoot_name: str
    creative_goal: str
    brand_context: str
    audience: list[str]
    hero_subject: str
    deliverables: list[str]
    visual_style: list[str]
    location_style: str
    lighting_style: str
    props: list[str]
    wardrobe: list[str]
    constraints: list[str]
    aspect_ratio: str
    orientation: str
    shot_count: int
    notes: str

    @property
    def shoot_slug(self) -> str:
        """Return a filesystem-safe slug for the shoot."""

        return (
            self.shoot_name.lower()
            .replace("&", "and")
            .replace("/", "-")
            .replace(" ", "-")
        )


def _load_payload(brief_path: Path) -> dict[str, Any]:
    suffix = brief_path.suffix.lower()
    raw_text = brief_path.read_text(encoding="utf-8")
    if suffix == ".json":
        payload = json.loads(raw_text)
    elif suffix in {".yaml", ".yml"}:
        payload = yaml.safe_load(raw_text)
    else:
        raise ValueError(f"Unsupported brief format '{suffix}'. Use .json, .yaml, or .yml.")
    if not isinstance(payload, dict):
        raise ValueError(f"Brief file must decode to an object: {brief_path}")
    return payload


def _validate_list(field_name: str, value: object) -> list[str]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"Field '{field_name}' must be a non-empty list.")
    if any(not isinstance(item, str) or not item.strip() for item in value):
        raise ValueError(f"Field '{field_name}' must contain non-empty strings only.")
    return [item.strip() for item in value]


def load_brief(brief_path: Path) -> ShootBrief:
    """Load and validate a shoot brief from JSON or YAML."""

    payload = _load_payload(brief_path)
    missing = [field for field in REQUIRED_FIELDS if field not in payload]
    if missing:
        raise ValueError(f"Brief is missing required fields: {', '.join(sorted(missing))}")

    normalized: dict[str, Any] = {}
    for field_name, expected_type in REQUIRED_FIELDS.items():
        value = payload[field_name]
        if expected_type is str:
            if field_name == "aspect_ratio" and not isinstance(value, str):
                value = str(value)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Field '{field_name}' must be a non-empty string.")
            normalized[field_name] = value.strip()
        elif expected_type is int:
            if not isinstance(value, int) or value < 1:
                raise ValueError(f"Field '{field_name}' must be a positive integer.")
            normalized[field_name] = value
        else:
            normalized[field_name] = _validate_list(field_name, value)

    return ShootBrief(**normalized)
