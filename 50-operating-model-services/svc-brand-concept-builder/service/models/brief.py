"""Brief model and validation helpers for svc-brand-concept-builder.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Load and validate an incoming brand brief before orchestration begins.

Inputs:
    JSON or YAML brief files that follow the repo brief schema.

Outputs:
    A validated `BrandBrief` dataclass instance.

Side effects:
    Reads files from disk.

Runtime assumptions:
    Python 3 plus PyYAML for YAML input support. Briefs are UTF-8 encoded.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path

import yaml


REQUIRED_FIELDS = {
    "project_name": str,
    "client_name": str,
    "category": str,
    "objective": str,
    "audience": list,
    "problem_statement": str,
    "brand_truths": list,
    "competitive_context": list,
    "deliverables": list,
    "constraints": list,
    "desired_tone": list,
    "assumptions": list,
    "notes": str,
}


@dataclass
class BrandBrief:
    """Normalized input brief for the concept workflow."""

    project_name: str
    client_name: str
    category: str
    objective: str
    audience: list[str]
    problem_statement: str
    brand_truths: list[str]
    competitive_context: list[str]
    deliverables: list[str]
    constraints: list[str]
    desired_tone: list[str]
    assumptions: list[str]
    notes: str

    @property
    def project_slug(self) -> str:
        """Return a filesystem-safe slug for the brief."""

        return (
            self.project_name.lower()
            .replace("&", "and")
            .replace("/", "-")
            .replace(" ", "-")
        )


def _validate_list_of_strings(field_name: str, value: object) -> list[str]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"Field '{field_name}' must be a non-empty list.")
    if any(not isinstance(item, str) or not item.strip() for item in value):
        raise ValueError(f"Field '{field_name}' must contain non-empty strings only.")
    return [item.strip() for item in value]


def _load_payload(brief_path: Path) -> dict[str, object]:
    """Load a JSON or YAML payload from disk."""

    suffix = brief_path.suffix.lower()
    try:
        raw_text = brief_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"Could not read brief file: {brief_path}") from exc

    if suffix == ".json":
        try:
            payload = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Brief file is not valid JSON: {brief_path}") from exc
    elif suffix in {".yaml", ".yml"}:
        try:
            payload = yaml.safe_load(raw_text)
        except yaml.YAMLError as exc:
            raise ValueError(f"Brief file is not valid YAML: {brief_path}") from exc
    else:
        raise ValueError(
            f"Unsupported brief format '{suffix}'. Use .json, .yaml, or .yml."
        )

    if not isinstance(payload, dict):
        raise ValueError(f"Brief file must decode to an object: {brief_path}")
    return payload


def load_brief(brief_path: Path) -> BrandBrief:
    """Load and validate a brand brief from a JSON or YAML file."""

    payload = _load_payload(brief_path)

    missing = [field for field in REQUIRED_FIELDS if field not in payload]
    if missing:
        raise ValueError(f"Brief is missing required fields: {', '.join(sorted(missing))}")

    normalized: dict[str, object] = {}
    for field_name, expected_type in REQUIRED_FIELDS.items():
        value = payload[field_name]
        if expected_type is str:
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Field '{field_name}' must be a non-empty string.")
            normalized[field_name] = value.strip()
        else:
            normalized[field_name] = _validate_list_of_strings(field_name, value)

    return BrandBrief(**normalized)
