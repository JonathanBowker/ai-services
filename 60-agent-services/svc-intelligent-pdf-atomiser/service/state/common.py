"""Shared filesystem, schema, logging, and manifest helpers for the service."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import logging
import re
import shutil
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class PipelineError(RuntimeError):
    """Raised when the workflow cannot proceed safely."""


LOGGER_NAME = "svc_intelligent_pdf_parser"


def now_iso() -> str:
    """Return the current UTC time in manifest-friendly ISO 8601 form."""
    return dt.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def ensure_dir(path: Path) -> Path:
    """Create a directory path if needed and return it."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def read_json(path: Path) -> Any:
    """Read and parse a UTF-8 JSON file."""
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: Any) -> Path:
    """Write JSON to disk with stable formatting."""
    ensure_dir(path.parent)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def write_text(path: Path, payload: str) -> Path:
    """Write a UTF-8 text payload to disk."""
    ensure_dir(path.parent)
    path.write_text(payload, encoding="utf-8")
    return path


def markdown_with_frontmatter(metadata: dict[str, Any], body: str) -> str:
    """Render Markdown content with a simple YAML frontmatter header."""
    lines = ["---"]
    for key, value in metadata.items():
        if isinstance(value, bool):
            rendered = "true" if value else "false"
        elif isinstance(value, (int, float)):
            rendered = str(value)
        elif isinstance(value, list):
            rendered = "[" + ", ".join(json.dumps(item, ensure_ascii=False) for item in value) + "]"
        else:
            rendered = json.dumps(str(value), ensure_ascii=False)
        lines.append(f"{key}: {rendered}")
    lines.extend(["---", "", body.strip(), ""])
    return "\n".join(lines)


def copy_file(source: Path, destination: Path) -> Path:
    """Copy one file while preserving metadata."""
    ensure_dir(destination.parent)
    shutil.copy2(source, destination)
    return destination


def copy_tree(source: Path, destination: Path) -> Path:
    """Replace a destination directory tree with a copied source tree."""
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(source, destination)
    return destination


def slugify(value: str, fallback: str = "item") -> str:
    """Convert free-form text into a lowercase hyphenated identifier."""
    cleaned = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return cleaned or fallback


def short_file_hash(path: Path) -> str:
    """Return a short stable hash of a file's bytes."""
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return digest[:10]


@dataclass(frozen=True)
class PipelineContext:
    """Resolved filesystem context for one workflow job."""
    repo_root: Path
    service_root: Path
    runtime_root: Path
    schema_root: Path
    config_root: Path
    input_pdf: Path
    job_id: str

    @property
    def document_id(self) -> str:
        return f"{slugify(self.input_pdf.stem, 'document')}-{short_file_hash(self.input_pdf)}"

    @property
    def job_dir(self) -> Path:
        return self.runtime_root / "checkpoints" / self.job_id

    @property
    def output_dir(self) -> Path:
        return self.runtime_root / "outputs" / self.job_id

    @property
    def log_dir(self) -> Path:
        return self.runtime_root / "logs" / self.job_id

    @property
    def log_path(self) -> Path:
        return self.log_dir / "pipeline.log"

    @property
    def normalised_input_pdf(self) -> Path:
        return self.workspace_path("normalised", "input.pdf")

    def active_input_pdf(self) -> Path:
        """Return the normalized PDF if stage 0 has created one, else the source input."""
        return self.normalised_input_pdf if self.normalised_input_pdf.exists() else self.input_pdf

    def workspace_path(self, *parts: str) -> Path:
        return self.job_dir.joinpath(*parts)

    def output_path(self, *parts: str) -> Path:
        return self.output_dir.joinpath(*parts)

    def manifest_path(self, stage_number: int) -> Path:
        return self.workspace_path(f"stage_{stage_number}_manifest.json")

    def ensure_roots(self) -> None:
        ensure_dir(self.job_dir)
        ensure_dir(self.output_dir)
        ensure_dir(self.log_dir)


def build_context(repo_root: Path, input_pdf: Path, job_id: str | None = None) -> PipelineContext:
    """Build a validated workflow context for an input PDF."""
    resolved_repo = repo_root.resolve()
    resolved_input = input_pdf.resolve()
    if not resolved_input.exists():
        raise PipelineError(f"Input PDF not found: {resolved_input}")

    ctx = PipelineContext(
        repo_root=resolved_repo,
        service_root=resolved_repo / "service",
        runtime_root=resolved_repo / "runs",
        schema_root=resolved_repo / "schemas",
        config_root=resolved_repo / "config",
        input_pdf=resolved_input,
        job_id=job_id or f"{slugify(resolved_input.stem, 'job')}-{dt.datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
    )
    ctx.ensure_roots()
    return ctx


def get_logger() -> logging.Logger:
    """Return the shared workflow logger."""
    return logging.getLogger(LOGGER_NAME)


def configure_logging(ctx: PipelineContext, verbose: bool = False, debug: bool = False) -> logging.Logger:
    """Configure per-job file logging plus optional console logging."""
    logger = get_logger()
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    logging.getLogger("pypdf").setLevel(logging.ERROR)

    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()

    ensure_dir(ctx.log_path.parent)
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")

    file_handler = logging.FileHandler(ctx.log_path, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG if debug else logging.INFO if verbose else logging.WARNING)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    logger.debug("Logging configured", extra={})
    logger.info("Log file: %s", ctx.log_path)
    return logger


def relative_to(base: Path, target: Path) -> str:
    """Return a stable relative path string for manifests and outputs."""
    return str(target.resolve().relative_to(base.resolve()))


def validate_simple_schema(payload: Any, schema: dict[str, Any], location: str = "$") -> None:
    """Validate a payload against the subset of JSON Schema used in this repo."""
    schema_type = schema.get("type")
    if schema_type == "object":
        if not isinstance(payload, dict):
            raise PipelineError(f"{location} must be an object")
        for key in schema.get("required", []):
            if key not in payload:
                raise PipelineError(f"{location}.{key} is required")
        properties = schema.get("properties", {})
        for key, value in payload.items():
            property_schema = properties.get(key)
            if property_schema:
                validate_simple_schema(value, property_schema, f"{location}.{key}")
        return

    if schema_type == "array":
        if not isinstance(payload, list):
            raise PipelineError(f"{location} must be an array")
        item_schema = schema.get("items")
        if item_schema:
            for index, item in enumerate(payload):
                validate_simple_schema(item, item_schema, f"{location}[{index}]")
        return

    if schema_type == "string" and not isinstance(payload, str):
        raise PipelineError(f"{location} must be a string")
    if schema_type == "integer" and not isinstance(payload, int):
        raise PipelineError(f"{location} must be an integer")
    if schema_type == "number" and not isinstance(payload, (int, float)):
        raise PipelineError(f"{location} must be a number")
    if schema_type == "boolean" and not isinstance(payload, bool):
        raise PipelineError(f"{location} must be a boolean")


def write_validated_json(path: Path, payload: Any, schema_root: Path, schema_name: str) -> Path:
    """Validate a JSON payload against a schema file and then write it."""
    schema = read_json(schema_root / schema_name)
    validate_simple_schema(payload, schema)
    return write_json(path, payload)


def load_config(ctx: PipelineContext, name: str) -> dict[str, Any]:
    """Load a named JSON config file from the workflow config directory."""
    return read_json(ctx.config_root / f"{name}.json")


def stage_manifest(
    ctx: PipelineContext,
    stage_number: int,
    stage_name: str,
    status: str,
    output_files: list[str] | None = None,
    warnings: list[str] | None = None,
    errors: list[str] | None = None,
    metrics: dict[str, Any] | None = None,
    data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build an in-memory stage manifest payload."""
    manifest = {
        "stage_number": stage_number,
        "stage_name": stage_name,
        "status": status,
        "job_id": ctx.job_id,
        "document_id": ctx.document_id,
        "input_pdf": str(ctx.input_pdf),
        "finished_at": now_iso(),
        "output_files": output_files or [],
        "warnings": warnings or [],
        "errors": errors or [],
        "metrics": metrics or {},
        "data": data or {},
    }
    validate_simple_schema(manifest, read_json(ctx.schema_root / "stage_manifest.schema.json"))
    return manifest


def write_stage_manifest(
    ctx: PipelineContext,
    stage_number: int,
    stage_name: str,
    status: str,
    output_files: list[str] | None = None,
    warnings: list[str] | None = None,
    errors: list[str] | None = None,
    metrics: dict[str, Any] | None = None,
    data: dict[str, Any] | None = None,
) -> Path:
    """Persist a validated stage manifest for a workflow stage."""
    manifest = stage_manifest(
        ctx=ctx,
        stage_number=stage_number,
        stage_name=stage_name,
        status=status,
        output_files=output_files,
        warnings=warnings,
        errors=errors,
        metrics=metrics,
        data=data,
    )
    return write_json(ctx.manifest_path(stage_number), manifest)


def read_stage_manifest(ctx: PipelineContext, stage_number: int) -> dict[str, Any]:
    """Load a previously written stage manifest."""
    path = ctx.manifest_path(stage_number)
    if not path.exists():
        raise PipelineError(f"Missing required manifest: {path}")
    manifest = read_json(path)
    validate_simple_schema(manifest, read_json(ctx.schema_root / "stage_manifest.schema.json"))
    return manifest


def require_successful_stage(ctx: PipelineContext, stage_number: int) -> dict[str, Any]:
    """Load a stage manifest and assert it completed successfully."""
    manifest = read_stage_manifest(ctx, stage_number)
    if manifest["status"] != "success":
        raise PipelineError(f"Stage {stage_number} is not successful for job {ctx.job_id}")
    return manifest


def collect_stage_manifests(ctx: PipelineContext, up_to: int = 10) -> list[dict[str, Any]]:
    """Collect all existing stage manifests up to a stage number."""
    manifests: list[dict[str, Any]] = []
    for stage_number in range(1, up_to + 1):
        path = ctx.manifest_path(stage_number)
        if path.exists():
            manifests.append(read_json(path))
    return manifests


def bundle_zip(source_dir: Path, zip_path: Path) -> Path:
    """Create a zip archive from a directory tree."""
    ensure_dir(zip_path.parent)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as handle:
        for path in sorted(source_dir.rglob("*")):
            if path.is_file():
                handle.write(path, arcname=str(path.relative_to(source_dir)))
    return zip_path
