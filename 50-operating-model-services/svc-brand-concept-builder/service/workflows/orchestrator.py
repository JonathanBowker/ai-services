"""Simple brand concept orchestrator for svc-brand-concept-builder.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Execute the first working end-to-end brand concept workflow from brief input
    to packaged output.

Inputs:
    A JSON brief path, repo root, optional artifact root, and run identifier.

Outputs:
    Checkpoint JSON, a run manifest, a markdown concept package, and a file log.

Side effects:
    Writes artifacts beneath `runs/checkpoints/`, `runs/logs/`, `runs/manifests/`,
    and `runs/outputs/`.

Runtime assumptions:
    Python 3 standard library only. The repo contains config and schema files.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from service.core.creative import build_concept_routes, select_route
from service.core.documenter import build_concept_package
from service.core.strategist import build_strategic_frame
from service.logging.setup import build_run_logger
from service.models.brief import BrandBrief, load_brief
from service.state.io import ensure_dir, write_json, write_markdown


class BrandConceptOrchestrator:
    """Run a deterministic concept-building flow with explicit artifacts."""

    def __init__(self, repo_root: Path, artifact_root: Optional[Path] = None) -> None:
        self.repo_root = repo_root
        self.artifact_root = artifact_root or repo_root
        self.defaults = self._load_defaults()

    def _load_defaults(self) -> dict[str, object]:
        config_path = self.repo_root / "config" / "defaults.json"
        return json.loads(config_path.read_text(encoding="utf-8"))

    def _classify_mode(self, brief: BrandBrief) -> str:
        deliverables = " ".join(brief.deliverables).lower()
        if "concept" in deliverables and "message" in deliverables:
            return "mixed_concept"
        if "concept" in deliverables or "launch" in deliverables:
            return "creative_led"
        if "position" in deliverables or "messaging" in deliverables:
            return "strategy_led"
        return "documentation"

    def _build_task_list(self) -> list[dict[str, object]]:
        return [
            {
                "task_id": "task_001",
                "title": "Interrogate the brief",
                "description": "Validate the input brief and log assumptions.",
                "owner": "orchestrator",
                "status": "done",
                "depends_on": [],
                "priority": "high",
                "checkpoint": "brief_understood",
                "output_expected": "brief_state",
                "notes": [],
            },
            {
                "task_id": "task_002",
                "title": "Build strategic frame",
                "description": "Generate positioning, tension, and messaging pillars.",
                "owner": "strategist",
                "status": "done",
                "depends_on": ["task_001"],
                "priority": "high",
                "checkpoint": "strategic_frame_established",
                "output_expected": "strategic_frame",
                "notes": [],
            },
            {
                "task_id": "task_003",
                "title": "Generate concept routes",
                "description": "Create and compare concept territories.",
                "owner": "creative_director",
                "status": "done",
                "depends_on": ["task_002"],
                "priority": "high",
                "checkpoint": "concept_refined",
                "output_expected": "concept_routes",
                "notes": [],
            },
            {
                "task_id": "task_004",
                "title": "Package the concept",
                "description": "Compile the selected route into a presentable artifact.",
                "owner": "documenter",
                "status": "done",
                "depends_on": ["task_002", "task_003"],
                "priority": "medium",
                "checkpoint": "ready_to_publish",
                "output_expected": "concept_package",
                "notes": [],
            },
        ]

    def run(self, brief_path: Path, run_id: str) -> dict[str, str]:
        """Execute the end-to-end workflow and return key artifact paths."""

        checkpoint_dir = ensure_dir(self.artifact_root / "runs" / "checkpoints" / run_id)
        log_dir = ensure_dir(self.artifact_root / "runs" / "logs" / run_id)
        output_dir = ensure_dir(self.artifact_root / "runs" / "outputs" / run_id)
        manifests_dir = ensure_dir(self.artifact_root / "runs" / "manifests")

        logger, log_path = build_run_logger(f"brand_concept_builder.{run_id}", log_dir)
        logger.info("Starting run '%s' from brief '%s'", run_id, brief_path)

        brief = load_brief(brief_path)
        current_mode = self._classify_mode(brief)
        task_list = self._build_task_list()

        brief_state = {
            "objective": brief.objective,
            "audience": brief.audience,
            "context": brief.problem_statement,
            "deliverables": brief.deliverables,
            "constraints": brief.constraints,
            "assumptions": brief.assumptions,
            "unanswered_questions": [],
        }
        workflow_state = {
            "current_mode": current_mode,
            "current_checkpoint": "brief_understood",
            "task_list": task_list,
            "next_action": "build_strategic_frame",
            "blockers": [],
            "output_requested": brief.deliverables,
        }
        write_json(checkpoint_dir / "01_brief_understood.json", brief_state)

        strategic_frame = build_strategic_frame(brief)
        workflow_state["current_checkpoint"] = "strategic_frame_established"
        workflow_state["next_action"] = "generate_concept_routes"
        write_json(
            checkpoint_dir / "02_strategic_frame_established.json",
            {
                "brief_state": brief_state,
                "strategic_frame": strategic_frame,
                "workflow_state": workflow_state,
            },
        )
        logger.info("Strategic frame established.")

        concept_routes = build_concept_routes(
            brief, strategic_frame, int(self.defaults.get("route_count", 3))
        )
        selected_route = select_route(brief, concept_routes)
        workflow_state["current_checkpoint"] = "concept_refined"
        workflow_state["next_action"] = "package_selected_route"
        concept_state = {
            "strategic_frame": strategic_frame["strategic_platform"],
            "concept_routes": concept_routes,
            "selected_route": selected_route,
            "rationale": selected_route["why_it_works"],
            "tone_direction": brief.desired_tone,
            "status": "ready_for_packaging",
            "maturity_score": 0.8,
        }
        write_json(
            checkpoint_dir / "03_concept_refined.json",
            {"concept_state": concept_state, "workflow_state": workflow_state},
        )
        logger.info("Concept routes generated and selected route chosen.")

        workflow_state["current_checkpoint"] = "ready_to_publish"
        workflow_state["next_action"] = "complete"
        package = build_concept_package(
            brief=brief,
            strategic_frame=strategic_frame,
            concept_routes=concept_routes,
            selected_route=selected_route,
            workflow_state=workflow_state,
        )

        package_json_path = write_json(output_dir / "concept_package.json", package)
        package_md_path = write_markdown(output_dir / "concept_package.md", package["markdown"])

        prompt_contracts = [
            "service/prompts/orchestrator.md",
            "service/prompts/strategist.md",
            "service/prompts/creative_director.md",
            "service/prompts/documenter.md",
        ]
        run_manifest = {
            "run_id": run_id,
            "brief_path": str(brief_path.relative_to(self.repo_root)),
            "current_mode": current_mode,
            "checkpoints": [
                "brief_understood",
                "strategic_frame_established",
                "concept_refined",
                "ready_to_publish",
            ],
            "prompt_contracts": prompt_contracts,
            "artifacts": {
                "log_path": str(log_path.relative_to(self.artifact_root)),
                "checkpoint_dir": str(checkpoint_dir.relative_to(self.artifact_root)),
                "package_json": str(package_json_path.relative_to(self.artifact_root)),
                "package_markdown": str(package_md_path.relative_to(self.artifact_root)),
            },
        }
        manifest_path = write_json(manifests_dir / f"run-{run_id}.json", run_manifest)
        logger.info("Run complete. Manifest written to %s", manifest_path)

        return {
            "run_id": run_id,
            "log_path": str(log_path),
            "checkpoint_dir": str(checkpoint_dir),
            "package_json": str(package_json_path),
            "package_markdown": str(package_md_path),
            "manifest_path": str(manifest_path),
        }
