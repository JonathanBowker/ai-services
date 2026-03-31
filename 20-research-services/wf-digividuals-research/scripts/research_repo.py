#!/usr/bin/env python3
"""Core repository helpers for the digividuals research workflow repo.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Provide reusable helpers for initializing studies, validating repo
    structure, exporting YAML, and rendering markdown outputs.

Inputs:
    Repo-root paths, study slugs, and canonical study artefacts.

Outputs:
    Validation results, rendered files, and exported JSON artefacts.

Side effects:
    Reads and writes study files across the repository.

Runtime assumptions:
    Python 3 with YAML support available.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = ROOT / "templates" / "study"
STUDIES_DIR = ROOT / "studies"

TOP_LEVEL_DIRS = (
    "docs",
    "config",
    "schemas",
    "templates",
    "prompts",
    "libraries",
    "studies",
    "scripts",
    "tests",
    "archive",
)

STUDY_SUBDIRS = ("design", "fieldwork", "analysis", "outputs", "logs")

REQUIRED_STUDY_FILES = {
    "study.yaml": "study",
    "design/research-plan.yaml": "research_plan",
    "design/segmentation-analysis.yaml": "segmentation_analysis",
    "design/archetypes.yaml": "archetypes",
    "design/digividual-profiles.yaml": "digividual_profiles",
    "design/interview-guide.md": None,
    "design/survey-instrument.md": None,
    "design/screener.md": None,
    "design/recruitment-criteria.yaml": "recruitment_criteria",
    "fieldwork/outreach-log.csv": None,
    "fieldwork/interview-schedule.csv": None,
    "fieldwork/respondent-data.csv": None,
    "analysis/extracted-profiles.yaml": "extracted_profiles",
    "analysis/coded-themes.yaml": "coded_themes",
    "analysis/codebook.yaml": "codebook",
    "analysis/statistical-summary.yaml": "statistical_summary",
    "analysis/cross-tabs.yaml": "cross_tabs",
    "analysis/secondary-source-register.yaml": "secondary_source_register",
    "analysis/secondary-source-extracts.yaml": "secondary_source_extracts",
    "analysis/grounding-map.yaml": "grounding_map",
    "analysis/quotes.yaml": "quotes",
    "analysis/segment-comparisons.yaml": "segment_comparisons",
    "analysis/insights.yaml": "insights",
    "outputs/data-summary.yaml": "data_summary",
    "outputs/data-summary.md": None,
    "outputs/summary.yaml": "summary",
    "outputs/summary.md": None,
    "outputs/report.yaml": "report",
    "outputs/report.md": None,
    "outputs/presentation.md": None,
}


class RepoValidationError(Exception):
    """Raised when repository validation fails."""


@dataclass
class ValidationResult:
    errors: list[str]
    warnings: list[str]

    @property
    def ok(self) -> bool:
        return not self.errors


def slug_is_valid(slug: str) -> bool:
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        return False
    tokens = slug.split("-")
    if any(re.fullmatch(r"\d{4}", token) for token in tokens):
        return False
    if any(re.fullmatch(r"\d{8}", token) for token in tokens):
        return False
    return True


def title_from_slug(slug: str) -> str:
    return " ".join(token.capitalize() for token in slug.split("-"))


def discover_yaml_loader():
    try:
        import yaml  # type: ignore

        return lambda path: yaml.safe_load(path.read_text(encoding="utf-8"))
    except ImportError:
        pass

    def load_with_ruby(path: Path):
        command = [
            "ruby",
            "-r",
            "yaml",
            "-r",
            "json",
            "-e",
            (
                "print JSON.generate("
                "YAML.safe_load(File.read(ARGV[0]), permitted_classes: [], aliases: true)"
                ")"
            ),
            str(path),
        ]
        result = subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
        )
        return json.loads(result.stdout)

    return load_with_ruby


load_yaml = discover_yaml_loader()


def load_yaml_file(path: Path):
    return load_yaml(path)


def _stringify(value) -> str:
    if value is None:
        return "Not specified."
    if isinstance(value, bool):
        return "Yes" if value else "No"
    return str(value)


def _bullet_lines(items) -> list[str]:
    if not items:
        return ["- None documented."]
    lines: list[str] = []
    for item in items:
        if isinstance(item, dict):
            label = item.get("name") or item.get("title") or item.get("finding_id") or item.get("insight_id") or item.get("recommendation_id") or "Item"
            detail_parts = []
            for key, value in item.items():
                if key in {"name", "title"}:
                    continue
                if value in (None, [], {}):
                    continue
                detail_parts.append(f"{key.replace('_', ' ')}: {_stringify(value)}")
            if detail_parts:
                lines.append(f"- {label}: {'; '.join(detail_parts)}")
            else:
                lines.append(f"- {label}")
        else:
            lines.append(f"- {_stringify(item)}")
    return lines


def _section_lines(title: str, items) -> list[str]:
    return [title, "", *_bullet_lines(items), ""]


def render_report_markdown(report_document: dict) -> str:
    report = report_document["report"]
    scope = report.get("scope", {})
    methodology = report.get("methodology", {})
    sample = report.get("sample", {})
    evidence_summary = report.get("evidence_summary", {})

    lines = [
        f"# {report.get('title', 'Report')}",
        "",
        "## Scope",
        "",
        f"Objective: {_stringify(scope.get('objective'))}",
        "",
        f"Audience: {_stringify(scope.get('audience'))}",
        "",
        f"Research mode: {_stringify(report.get('research_mode'))}",
        "",
        f"Markets: {_stringify(scope.get('markets'))}",
        "",
        f"Timeframe: {_stringify(scope.get('timeframe'))}",
        "",
        f"Notes: {_stringify(scope.get('notes'))}",
        "",
        "## Methodology",
        "",
        f"Design summary: {_stringify(methodology.get('design_summary'))}",
        "",
        "### Qualitative",
        "",
        f"Interviews completed: {_stringify(methodology.get('qualitative', {}).get('interviews_completed'))}",
        "",
        f"Evidence sources: {_stringify(methodology.get('qualitative', {}).get('evidence_sources'))}",
        "",
        f"Notes: {_stringify(methodology.get('qualitative', {}).get('notes'))}",
        "",
        "### Quantitative",
        "",
        f"Respondents total: {_stringify(methodology.get('quantitative', {}).get('respondents_total'))}",
        "",
        f"Weighting applied: {_stringify(methodology.get('quantitative', {}).get('weighting_applied'))}",
        "",
        f"Instrument: {_stringify(methodology.get('quantitative', {}).get('instrument'))}",
        "",
        f"Notes: {_stringify(methodology.get('quantitative', {}).get('notes'))}",
        "",
        "## Sample",
        "",
        *_bullet_lines(sample.get("segments")),
        "",
        f"Notes: {_stringify(sample.get('notes'))}",
        "",
        "## Evidence Summary",
        "",
        "### Qualitative",
        "",
        *_bullet_lines(evidence_summary.get("qualitative", {}).get("themes")),
        "",
        *_bullet_lines(evidence_summary.get("qualitative", {}).get("quote_refs")),
        "",
        f"Notes: {_stringify(evidence_summary.get('qualitative', {}).get('notes'))}",
        "",
        "### Quantitative",
        "",
        *_bullet_lines(evidence_summary.get("quantitative", {}).get("metrics")),
        "",
        *_bullet_lines(evidence_summary.get("quantitative", {}).get("table_refs")),
        "",
        f"Notes: {_stringify(evidence_summary.get('quantitative', {}).get('notes'))}",
        "",
        "## Findings",
        "",
        *_bullet_lines(report.get("findings")),
        "",
        "## Insights",
        "",
        *_bullet_lines(report.get("insights")),
        "",
        "## Recommendations",
        "",
        *_bullet_lines(report.get("recommendations")),
        "",
        "## Limitations",
        "",
        *_bullet_lines(report.get("limitations")),
        "",
        "## Appendix",
        "",
        *_bullet_lines(report.get("appendix", {}).get("source_artifacts")),
        "",
        f"Notes: {_stringify(report.get('appendix', {}).get('notes'))}",
        "",
        "## Report Notes",
        "",
        _stringify(report.get("notes")),
        "",
    ]
    return "\n".join(lines)


def render_summary_markdown(summary_document: dict) -> str:
    summary = summary_document["summary"]
    scope = summary.get("scope", {})
    lines = [
        f"# {summary.get('title', 'Summary')}",
        "",
        "## Scope",
        "",
        f"Objective: {_stringify(scope.get('objective'))}",
        "",
        f"Audience: {_stringify(scope.get('audience'))}",
        "",
        f"Evidence base: {_stringify(scope.get('evidence_base'))}",
        "",
        f"Notes: {_stringify(scope.get('notes'))}",
        "",
        "## Key Findings",
        "",
        *_bullet_lines(summary.get("key_findings")),
        "",
        "## Limitations",
        "",
        *_bullet_lines(summary.get("limitations")),
        "",
        "## Next Steps",
        "",
        *_bullet_lines(summary.get("next_steps")),
        "",
        "## Summary Notes",
        "",
        _stringify(summary.get("notes")),
        "",
    ]
    return "\n".join(lines)


def render_data_summary_markdown(data_summary_document: dict) -> str:
    data_summary = data_summary_document["data_summary"]
    sample = data_summary.get("sample", {})
    lines = [
        f"# {data_summary.get('title', 'Data Summary')}",
        "",
        "## Sample",
        "",
        f"Total respondents: {_stringify(sample.get('total_respondents'))}",
        "",
        f"Qualified respondents: {_stringify(sample.get('qualified_respondents'))}",
        "",
        f"Markets: {_stringify(sample.get('markets'))}",
        "",
        f"Weighting applied: {_stringify(sample.get('weighting_applied'))}",
        "",
        f"Notes: {_stringify(sample.get('notes'))}",
        "",
        "## Topline Metrics",
        "",
        *_bullet_lines(data_summary.get("topline_metrics")),
        "",
        "## Cuts",
        "",
        *_bullet_lines(data_summary.get("cuts")),
        "",
        "## Caveats",
        "",
        *_bullet_lines(data_summary.get("caveats")),
        "",
        "## Data Summary Notes",
        "",
        _stringify(data_summary.get("notes")),
        "",
    ]
    return "\n".join(lines)


def replace_placeholders(path: Path, replacements: dict[str, str]) -> None:
    text = path.read_text(encoding="utf-8")
    for placeholder, value in replacements.items():
        text = text.replace(placeholder, value)
    path.write_text(text, encoding="utf-8")


def iter_text_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() in {".yaml", ".md", ".csv"}:
            yield path


def initialize_study(repo_root: Path, slug: str, title: str | None = None) -> Path:
    if not slug_is_valid(slug):
        raise RepoValidationError(
            "Study slug must be lowercase, hyphenated, and must not contain standalone year-style date tokens."
        )

    target = repo_root / "studies" / slug
    if target.exists():
        raise RepoValidationError(f"Study already exists: {target}")

    shutil.copytree(repo_root / "templates" / "study", target)

    replacements = {
        "{{STUDY_SLUG}}": slug,
        "{{STUDY_TITLE}}": title or title_from_slug(slug),
        "{{CREATED_ON}}": date.today().isoformat(),
    }
    for path in iter_text_files(target):
        replace_placeholders(path, replacements)

    return target


def _validate_top_level(repo_root: Path, errors: list[str]) -> None:
    for name in TOP_LEVEL_DIRS:
        if not (repo_root / name).exists():
            errors.append(f"Missing top-level path: {name}")


def _validate_yaml_file(path: Path, expected_key: str, errors: list[str]) -> None:
    try:
        document = load_yaml_file(path)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"Failed to parse YAML: {path.relative_to(path.parents[1])}: {exc}")
        return

    if not isinstance(document, dict):
        errors.append(f"YAML document must be a mapping: {path}")
        return

    if expected_key not in document:
        errors.append(f"Expected top-level key '{expected_key}' in {path}")


def _check_for_name_drift(study_root: Path, warnings: list[str]) -> None:
    for path in study_root.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix == ".yml":
            warnings.append(f"Prefer .yaml over .yml: {path}")
        if "_" in path.name and path.suffix in {".yaml", ".md"}:
            warnings.append(f"Check canonical naming for file: {path}")


def validate_repo(repo_root: Path) -> ValidationResult:
    errors: list[str] = []
    warnings: list[str] = []

    _validate_top_level(repo_root, errors)

    studies_dir = repo_root / "studies"
    if not studies_dir.exists():
        errors.append("Missing studies directory.")
        return ValidationResult(errors=errors, warnings=warnings)

    for study_root in sorted(path for path in studies_dir.iterdir() if path.is_dir()):
        if not slug_is_valid(study_root.name):
            errors.append(f"Invalid study slug: {study_root.name}")

        for subdir in STUDY_SUBDIRS:
            if not (study_root / subdir).exists():
                errors.append(f"Missing study subdirectory: {study_root / subdir}")

        for rel_path, expected_key in REQUIRED_STUDY_FILES.items():
            target = study_root / rel_path
            if not target.exists():
                errors.append(f"Missing required study file: {target}")
                continue
            if expected_key and target.suffix == ".yaml":
                _validate_yaml_file(target, expected_key, errors)

        _check_for_name_drift(study_root, warnings)

    return ValidationResult(errors=errors, warnings=warnings)


def export_study_yaml_to_json(repo_root: Path, slug: str, output_dir: Path | None = None) -> list[Path]:
    study_root = repo_root / "studies" / slug
    if not study_root.exists():
        raise RepoValidationError(f"Study does not exist: {study_root}")

    destination = output_dir or (study_root / "outputs" / "exports")
    destination.mkdir(parents=True, exist_ok=True)

    exported: list[Path] = []
    for path in sorted(study_root.rglob("*.yaml")):
        data = load_yaml_file(path)
        relative = path.relative_to(study_root).with_suffix(".json")
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(data, indent=2, ensure_ascii=True) + os.linesep, encoding="utf-8")
        exported.append(target)

    return exported


def render_study_report(repo_root: Path, slug: str) -> Path:
    study_root = repo_root / "studies" / slug
    if not study_root.exists():
        raise RepoValidationError(f"Study does not exist: {study_root}")

    report_yaml = study_root / "outputs" / "report.yaml"
    report_md = study_root / "outputs" / "report.md"
    if not report_yaml.exists():
        raise RepoValidationError(f"Missing report source: {report_yaml}")

    document = load_yaml_file(report_yaml)
    if not isinstance(document, dict) or "report" not in document:
        raise RepoValidationError(f"Invalid report source: {report_yaml}")

    report_md.write_text(render_report_markdown(document) + os.linesep, encoding="utf-8")
    return report_md


def _render_yaml_to_markdown(study_root: Path, source_name: str, target_name: str, expected_key: str, renderer) -> Path:
    source = study_root / "outputs" / source_name
    target = study_root / "outputs" / target_name
    if not source.exists():
        raise RepoValidationError(f"Missing report source: {source}")

    document = load_yaml_file(source)
    if not isinstance(document, dict) or expected_key not in document:
        raise RepoValidationError(f"Invalid report source: {source}")

    target.write_text(renderer(document) + os.linesep, encoding="utf-8")
    return target


def render_study_summary(repo_root: Path, slug: str) -> Path:
    study_root = repo_root / "studies" / slug
    if not study_root.exists():
        raise RepoValidationError(f"Study does not exist: {study_root}")
    return _render_yaml_to_markdown(study_root, "summary.yaml", "summary.md", "summary", render_summary_markdown)


def render_study_data_summary(repo_root: Path, slug: str) -> Path:
    study_root = repo_root / "studies" / slug
    if not study_root.exists():
        raise RepoValidationError(f"Study does not exist: {study_root}")
    return _render_yaml_to_markdown(study_root, "data-summary.yaml", "data-summary.md", "data_summary", render_data_summary_markdown)


def render_study_report_bundle(repo_root: Path, slug: str) -> list[Path]:
    return [
        render_study_report(repo_root, slug),
        render_study_summary(repo_root, slug),
        render_study_data_summary(repo_root, slug),
    ]
