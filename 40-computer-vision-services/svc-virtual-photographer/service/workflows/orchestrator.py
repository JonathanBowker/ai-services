"""Virtual shoot orchestrator for svc-virtual-photographer.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Execute the first working virtual photographer flow from brief to batch export.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from service.adapters.openai_images import generate_images
from service.core.packager import build_batch_export, build_markdown_package
from service.core.prompt_builder import build_prompt_package
from service.core.shot_designer import build_shot_plan
from service.core.storyboard import build_storyboard
from service.logging.setup import build_run_logger
from service.models.brief import load_brief
from service.state.io import ensure_dir, write_json, write_markdown


class VirtualPhotographerOrchestrator:
    """Execute the virtual photographer workflow."""

    def __init__(self, repo_root: Path, artifact_root: Path | None = None) -> None:
        self.repo_root = repo_root
        self.artifact_root = artifact_root or repo_root
        self.defaults = json.loads((repo_root / "config" / "defaults.json").read_text(encoding="utf-8"))

    def run(self, brief_path: Path, run_id: str, generate_images_enabled: bool = False) -> dict[str, str]:
        checkpoint_dir = ensure_dir(self.artifact_root / "runs" / "checkpoints" / run_id)
        log_dir = ensure_dir(self.artifact_root / "runs" / "logs" / run_id)
        output_dir = ensure_dir(self.artifact_root / "runs" / "outputs" / run_id)
        manifests_dir = ensure_dir(self.artifact_root / "runs" / "manifests")
        image_dir = ensure_dir(output_dir / "images")
        batch_export_dir = ensure_dir(output_dir / "batch_exports")
        logger, log_path = build_run_logger(f"virtual_photographer.{run_id}", log_dir)

        brief = load_brief(brief_path)
        logger.info("Loaded brief '%s'", brief_path)
        storyboard = build_storyboard(brief)
        write_json(checkpoint_dir / "storyboard.json", storyboard)

        shot_plan = build_shot_plan(brief, storyboard)
        write_json(checkpoint_dir / "shot_plan.json", shot_plan)
        logger.info("Built %s shots", len(shot_plan))

        prompt_package = build_prompt_package(brief, shot_plan)
        write_json(checkpoint_dir / "prompt_package.json", prompt_package)

        model = os.getenv("OPENAI_IMAGE_MODEL", "gpt-image-1.5")
        results = generate_images(
            prompts=prompt_package,
            output_dir=image_dir,
            model=model,
            generate_images_enabled=generate_images_enabled,
        )
        for result, shot in zip(results, shot_plan):
            result["storyboard_panel"] = shot["storyboard_panel"]
            result["shot_name"] = shot["shot_name"]

        batch_export = build_batch_export(
            brief=brief,
            prompts=prompt_package,
            results=results,
            run_id=run_id,
            prompt_version=str(self.defaults["default_prompt_version"]),
        )
        batch_export_path = write_json(batch_export_dir / "batch_001_metadata.json", batch_export)

        markdown = build_markdown_package(brief, storyboard, prompt_package, results)
        markdown_path = write_markdown(output_dir / "shoot_package.md", markdown)

        manifest = {
            "run_id": run_id,
            "brief_path": str(brief_path.relative_to(self.repo_root)),
            "generate_images_enabled": generate_images_enabled,
            "model": model,
            "artifacts": {
                "log_path": str(log_path.relative_to(self.artifact_root)),
                "checkpoint_dir": str(checkpoint_dir.relative_to(self.artifact_root)),
                "batch_export": str(batch_export_path.relative_to(self.artifact_root)),
                "shoot_package": str(markdown_path.relative_to(self.artifact_root)),
            },
            "prompt_contracts": [
                "service/prompts/orchestrator.md",
                "service/prompts/storyboard_artist.md",
                "service/prompts/shot_designer.md",
                "service/prompts/prompt_builder.md",
                "service/prompts/image_director.md",
            ],
        }
        manifest_path = write_json(manifests_dir / f"run-{run_id}.json", manifest)
        logger.info("Run completed: %s", manifest_path)
        return {
            "run_id": run_id,
            "manifest_path": str(manifest_path),
            "batch_export_path": str(batch_export_path),
            "shoot_package_path": str(markdown_path),
            "log_path": str(log_path),
        }
