"""Run repo-scoped compliance checks and refresh compliance manifest artifacts.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Execute one or more compliance verification commands for a workspace repo and
    write the root mirror, canonical latest manifest, and timestamped snapshot.

Inputs:
    Repo-relative path, optional repo name, optional install command, required
    verification command, optional smoke command, and descriptive metadata.

Outputs:
    `compliance.latest.json` in the repo root, `runs/manifests/compliance.latest.json`,
    and a timestamped `runs/manifests/compliance-YYYY-MM-DDTHH-MM-SSZ.json`.

Side effects:
    Runs subprocess commands, creates manifest directories if needed, and writes
    JSON compliance records into the target repo.

Expected runtime context:
    Execute from the workspace root in local development or GitHub Actions.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


WORKSPACE_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class CommandCheck:
    """A named shell command to execute as part of compliance verification."""

    name: str
    command: str


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments for repo compliance execution."""
    parser = argparse.ArgumentParser(description="Run repo compliance checks and refresh compliance manifests.")
    parser.add_argument("--repo-path", required=True, help="Repo-relative path, e.g. 60-agent-services/svc-name")
    parser.add_argument("--repo-name", help="Optional repo name override; defaults to repo directory name")
    parser.add_argument("--performer", default="github-actions", help="Performer label recorded in the manifest")
    parser.add_argument(
        "--scope-status",
        default="scheduled-compliance",
        help="Short scope label such as scaffold-first or scheduled-compliance",
    )
    parser.add_argument(
        "--verification-command",
        required=True,
        help="Primary verification command, usually the repo test suite",
    )
    parser.add_argument(
        "--smoke-command",
        action="append",
        default=[],
        help="Optional additional smoke command; may be provided multiple times",
    )
    parser.add_argument(
        "--required-path",
        action="append",
        default=[],
        help="Additional repo-relative paths that must exist for compliance",
    )
    parser.add_argument(
        "--note",
        action="append",
        default=[],
        help="Optional note included in the manifest; may be provided multiple times",
    )
    return parser.parse_args()


def utc_now() -> datetime:
    """Return the current UTC timestamp without microseconds."""
    return datetime.now(timezone.utc).replace(microsecond=0)


def iso_z(timestamp: datetime) -> str:
    """Render a UTC timestamp as ISO 8601 with a Z suffix."""
    return timestamp.isoformat().replace("+00:00", "Z")


def filename_z(timestamp: datetime) -> str:
    """Render a UTC timestamp for compliance snapshot filenames."""
    return iso_z(timestamp).replace(":", "-")


def ensure_front_matter(path: Path) -> bool:
    """Check that a Markdown document starts with YAML front matter and includes title/path."""
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return False
    lines: list[str] = []
    for line in text.splitlines()[1:]:
        if line.strip() == "---":
            break
        lines.append(line)
    keys = {line.split(":", 1)[0].strip() for line in lines if ":" in line}
    return "title" in keys and "path" in keys


def run_shell(command: str, *, cwd: Path) -> tuple[int, str]:
    """Execute a shell command and return its exit code plus combined output."""
    completed = subprocess.run(
        command,
        cwd=str(cwd),
        shell=True,
        text=True,
        capture_output=True,
    )
    output = completed.stdout
    if completed.stderr:
        output = f"{output}\n{completed.stderr}" if output else completed.stderr
    return completed.returncode, output


def write_json(path: Path, payload: dict[str, Any]) -> None:
    """Write stable JSON content."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def default_required_paths(repo_root: Path) -> list[Path]:
    """Return the baseline required paths for runnable repos in this workspace."""
    required = [
        repo_root / "README.md",
        repo_root / "AGENTS.md",
        repo_root / "docs",
        repo_root / ".gitignore",
        repo_root / "runs" / "manifests",
        repo_root / "tests",
    ]
    if (repo_root / "requirements.txt").exists() or (repo_root / "pyproject.toml").exists():
        if (repo_root / "requirements.txt").exists():
            required.append(repo_root / "requirements.txt")
        else:
            required.append(repo_root / "pyproject.toml")
    return required


def build_path_check(repo_root: Path, extra_paths: list[str]) -> tuple[str, list[str], bool]:
    """Validate core repo paths and any extra required paths."""
    required = default_required_paths(repo_root)
    required.extend(repo_root / relative for relative in extra_paths)
    missing = [str(path.relative_to(repo_root)) for path in required if not path.exists()]
    return "repo_structure_and_required_paths", missing, not missing


def build_doc_check(repo_root: Path) -> tuple[str, list[str], bool]:
    """Validate root durable Markdown front matter for README, AGENTS, and docs index when present."""
    doc_paths = [
        repo_root / "README.md",
        repo_root / "AGENTS.md",
    ]
    docs_index = repo_root / "docs" / "index.md"
    if docs_index.exists():
        doc_paths.append(docs_index)
    failures = [str(path.relative_to(repo_root)) for path in doc_paths if not ensure_front_matter(path)]
    return "documentation_front_matter", failures, not failures


def append_command_check(
    checks: list[dict[str, Any]],
    *,
    cwd: Path,
    name: str,
    command: str,
) -> bool:
    """Run a command, append its result, and return success status."""
    exit_code, output = run_shell(command, cwd=cwd)
    status = "passed" if exit_code == 0 else "failed"
    checks.append(
        {
            "name": name,
            "status": status,
            "evidence": [command],
            "details": {
                "exit_code": exit_code,
                "output_preview": output[-4000:] if output else "",
            },
        }
    )
    return exit_code == 0


def main() -> int:
    """Run compliance checks for a repo and write the manifest files."""
    args = parse_args()
    repo_root = (WORKSPACE_ROOT / args.repo_path).resolve()
    if not repo_root.exists():
        print(f"repo path does not exist: {repo_root}", file=sys.stderr)
        return 2

    repo_name = args.repo_name or repo_root.name
    timestamp = utc_now()
    checked_at = iso_z(timestamp)
    snapshot_name = f"compliance-{filename_z(timestamp)}.json"

    checks: list[dict[str, Any]] = []
    overall_ok = True

    path_check_name, missing_paths, path_ok = build_path_check(repo_root, args.required_path)
    checks.append(
        {
            "name": path_check_name,
            "status": "passed" if path_ok else "failed",
            "evidence": [str(repo_root)],
            "details": {"missing_paths": missing_paths},
        }
    )
    overall_ok = overall_ok and path_ok

    doc_check_name, doc_failures, doc_ok = build_doc_check(repo_root)
    checks.append(
        {
            "name": doc_check_name,
            "status": "passed" if doc_ok else "failed",
            "evidence": ["README.md", "AGENTS.md", "docs/index.md"],
            "details": {"invalid_markdown_files": doc_failures},
        }
    )
    overall_ok = overall_ok and doc_ok

    overall_ok = append_command_check(
        checks,
        cwd=WORKSPACE_ROOT,
        name="automated_verification_suite",
        command=args.verification_command,
    ) and overall_ok

    for index, smoke_command in enumerate(args.smoke_command, start=1):
        overall_ok = append_command_check(
            checks,
            cwd=WORKSPACE_ROOT,
            name=f"operator_smoke_run_{index}",
            command=smoke_command,
        ) and overall_ok

    root_manifest = repo_root / "compliance.latest.json"
    canonical_manifest = repo_root / "runs" / "manifests" / "compliance.latest.json"
    snapshot_manifest = repo_root / "runs" / "manifests" / snapshot_name

    manifest = {
        "repo_name": repo_name,
        "checked_at": checked_at,
        "performer": args.performer,
        "scope_status": args.scope_status,
        "overall_status": "compliant" if overall_ok else "non_compliant",
        "checks_performed": checks,
        "exceptions_or_known_gaps": [],
        "notes": args.note,
        "evidence_paths": [
            str(root_manifest.relative_to(repo_root)),
            str(canonical_manifest.relative_to(repo_root)),
            str(snapshot_manifest.relative_to(repo_root)),
        ],
    }

    write_json(root_manifest, manifest)
    write_json(canonical_manifest, manifest)
    write_json(snapshot_manifest, manifest)

    print(f"wrote compliance manifests for {repo_name}")
    print(f"root mirror: {root_manifest}")
    print(f"canonical latest: {canonical_manifest}")
    print(f"snapshot: {snapshot_manifest}")
    return 0 if overall_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
