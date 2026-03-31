"""Tests for the digividuals research repo contract and helper scripts.

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655.
All rights reserved.

Purpose:
    Verify the main repo helper functions and a small slice of governance state.

Inputs:
    Bundled templates and temporary study directories.

Outputs:
    Standard unittest results.

Side effects:
    Creates temporary directories and copied template content during tests.

Runtime assumptions:
    Python 3 and access to the repo scripts directory.
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from research_repo import export_study_yaml_to_json, initialize_study, render_study_report, render_study_report_bundle, slug_is_valid, validate_repo  # noqa: E402


class ResearchRepoTests(unittest.TestCase):
    def test_slug_validation(self) -> None:
        self.assertTrue(slug_is_valid("urban-gen-z-savers"))
        self.assertFalse(slug_is_valid("Study_One"))
        self.assertFalse(slug_is_valid("study-2026"))

    def test_initialize_and_validate_study(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_root = Path(temp_dir)
            for name in ("docs", "config", "schemas", "templates", "prompts", "libraries", "studies", "scripts", "tests", "archive"):
                (temp_root / name).mkdir(parents=True, exist_ok=True)

            source_template = repo_root / "templates" / "study"
            target_template = temp_root / "templates" / "study"
            import shutil

            shutil.copytree(source_template, target_template)

            initialize_study(temp_root, "urban-gen-z-savers", "Urban Gen Z Savers")
            result = validate_repo(temp_root)

            self.assertTrue(result.ok, msg=result.errors)
            self.assertTrue((temp_root / "studies" / "urban-gen-z-savers" / "design" / "survey-instrument.md").exists())
            self.assertTrue((temp_root / "studies" / "urban-gen-z-savers" / "fieldwork" / "respondent-data.csv").exists())
            self.assertTrue((temp_root / "studies" / "urban-gen-z-savers" / "analysis" / "statistical-summary.yaml").exists())
            self.assertTrue((temp_root / "studies" / "urban-gen-z-savers" / "analysis" / "cross-tabs.yaml").exists())
            self.assertTrue((temp_root / "studies" / "urban-gen-z-savers" / "analysis" / "secondary-source-register.yaml").exists())
            self.assertTrue((temp_root / "studies" / "urban-gen-z-savers" / "analysis" / "secondary-source-extracts.yaml").exists())
            self.assertTrue((temp_root / "studies" / "urban-gen-z-savers" / "analysis" / "grounding-map.yaml").exists())
            self.assertTrue((temp_root / "studies" / "urban-gen-z-savers" / "outputs" / "report.yaml").exists())
            self.assertTrue((temp_root / "studies" / "urban-gen-z-savers" / "outputs" / "summary.yaml").exists())
            self.assertTrue((temp_root / "studies" / "urban-gen-z-savers" / "outputs" / "data-summary.yaml").exists())

    def test_export_yaml_to_json(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_root = Path(temp_dir)
            for name in ("docs", "config", "schemas", "templates", "prompts", "libraries", "studies", "scripts", "tests", "archive"):
                (temp_root / name).mkdir(parents=True, exist_ok=True)

            source_template = repo_root / "templates" / "study"
            target_template = temp_root / "templates" / "study"
            import shutil

            shutil.copytree(source_template, target_template)

            initialize_study(temp_root, "medical-night-shift-workers", "Medical Night Shift Workers")
            exported = export_study_yaml_to_json(temp_root, "medical-night-shift-workers")

            self.assertTrue(exported)
            self.assertTrue(any(path.name == "study.json" for path in exported))

    def test_render_report(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_root = Path(temp_dir)
            for name in ("docs", "config", "schemas", "templates", "prompts", "libraries", "studies", "scripts", "tests", "archive"):
                (temp_root / name).mkdir(parents=True, exist_ok=True)

            source_template = repo_root / "templates" / "study"
            target_template = temp_root / "templates" / "study"
            import shutil

            shutil.copytree(source_template, target_template)

            initialize_study(temp_root, "parents-bedtime-books", "Parents Bedtime Books")
            rendered = render_study_report(temp_root, "parents-bedtime-books")

            self.assertTrue(rendered.exists())
            text = rendered.read_text(encoding="utf-8")
            self.assertIn("# Parents Bedtime Books Report", text)
            self.assertIn("## Findings", text)

    def test_render_report_bundle(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_root = Path(temp_dir)
            for name in ("docs", "config", "schemas", "templates", "prompts", "libraries", "studies", "scripts", "tests", "archive"):
                (temp_root / name).mkdir(parents=True, exist_ok=True)

            source_template = repo_root / "templates" / "study"
            target_template = temp_root / "templates" / "study"
            import shutil

            shutil.copytree(source_template, target_template)

            initialize_study(temp_root, "urban-gen-z-savers", "Urban Gen Z Savers")
            rendered = render_study_report_bundle(temp_root, "urban-gen-z-savers")

            self.assertEqual(3, len(rendered))
            self.assertTrue(any(path.name == "report.md" for path in rendered))
            self.assertTrue(any(path.name == "summary.md" for path in rendered))
            self.assertTrue(any(path.name == "data-summary.md" for path in rendered))
            summary_text = (temp_root / "studies" / "urban-gen-z-savers" / "outputs" / "summary.md").read_text(encoding="utf-8")
            data_summary_text = (temp_root / "studies" / "urban-gen-z-savers" / "outputs" / "data-summary.md").read_text(encoding="utf-8")
            self.assertIn("# Urban Gen Z Savers Summary", summary_text)
            self.assertIn("# Urban Gen Z Savers Data Summary", data_summary_text)

    def test_compliance_mirror_matches_canonical_latest(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        root_mirror = json.loads((repo_root / "compliance.latest.json").read_text(encoding="utf-8"))
        canonical_latest = json.loads(
            (repo_root / "runs" / "manifests" / "compliance.latest.json").read_text(encoding="utf-8")
        )

        self.assertEqual(root_mirror, canonical_latest)
        self.assertEqual(root_mirror["repo_name"], "wf-digividuals-research")
        self.assertEqual(root_mirror["overall_status"], "compliant")
        self.assertIn("checks_performed", root_mirror)

    def test_stricter_root_alignment_paths_exist(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        expected_paths = [
            repo_root / ".agents" / "skills",
            repo_root / "examples" / "README.md",
            repo_root / "runs" / "checkpoints",
            repo_root / "runs" / "logs",
            repo_root / "runs" / "manifests",
            repo_root / "runs" / "outputs",
        ]
        missing = [str(path.relative_to(repo_root)) for path in expected_paths if not path.exists()]
        self.assertEqual([], missing, msg=f"Missing stricter-alignment paths: {missing}")


if __name__ == "__main__":
    unittest.main()
