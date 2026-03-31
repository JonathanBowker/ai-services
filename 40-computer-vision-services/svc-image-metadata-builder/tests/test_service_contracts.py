from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
import importlib.util
import types
from pathlib import Path
from unittest import mock


REPO_ROOT = Path(__file__).resolve().parents[1]
import sys
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from service.runtime import BATCHES_DIR, DATASETS_DIR, OUTPUT_BATCHES_DIR, OUTPUT_JSON_DIR, SHOOT_JSONS_DIR, ensure_runtime_dirs

PYTHON = "python3"


class ServiceContractTests(unittest.TestCase):
    def test_analysis_model_defaults_to_repo_env_var(self) -> None:
        script_path = REPO_ROOT / "scripts" / "04.analyse_image_with_llm.py"
        spec = importlib.util.spec_from_file_location("analyse_image_with_llm", script_path)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        module = importlib.util.module_from_spec(spec)
        assert spec is not None and spec.loader is not None
        with mock.patch.dict(
            sys.modules,
            {
                "requests": types.SimpleNamespace(),
                "openai": types.SimpleNamespace(OpenAI=object),
            },
        ):
            spec.loader.exec_module(module)

        original = os.environ.get("OPENAI_IMAGE_ANALYSIS_MODEL")
        os.environ["OPENAI_IMAGE_ANALYSIS_MODEL"] = "gpt-test-analysis"
        try:
            self.assertEqual("gpt-test-analysis", module.resolve_analysis_model(None))
            self.assertEqual("gpt-cli-override", module.resolve_analysis_model("gpt-cli-override"))
        finally:
            if original is None:
                os.environ.pop("OPENAI_IMAGE_ANALYSIS_MODEL", None)
            else:
                os.environ["OPENAI_IMAGE_ANALYSIS_MODEL"] = original

    def test_tag_model_defaults_to_repo_env_var(self) -> None:
        script_path = REPO_ROOT / "scripts" / "06.batch_tag_with_gpt.py"
        spec = importlib.util.spec_from_file_location("batch_tag_with_gpt", script_path)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        module = importlib.util.module_from_spec(spec)
        assert spec is not None and spec.loader is not None
        with mock.patch.dict(
            sys.modules,
            {
                "openai": types.SimpleNamespace(OpenAI=object),
                "PIL": types.SimpleNamespace(Image=types.SimpleNamespace(Resampling=types.SimpleNamespace(LANCZOS=1))),
            },
        ):
            spec.loader.exec_module(module)

        original = os.environ.get("OPENAI_IMAGE_TAG_MODEL")
        os.environ["OPENAI_IMAGE_TAG_MODEL"] = "gpt-test-tag"
        try:
            self.assertEqual("gpt-test-tag", module.resolve_tag_model(None))
            self.assertEqual("gpt-cli-override", module.resolve_tag_model("gpt-cli-override"))
        finally:
            if original is None:
                os.environ.pop("OPENAI_IMAGE_TAG_MODEL", None)
            else:
                os.environ["OPENAI_IMAGE_TAG_MODEL"] = original

    def test_governed_runtime_dirs_exist(self) -> None:
        ensure_runtime_dirs()
        self.assertTrue((REPO_ROOT / BATCHES_DIR).exists())
        self.assertTrue((REPO_ROOT / OUTPUT_JSON_DIR).exists())
        self.assertTrue((REPO_ROOT / OUTPUT_BATCHES_DIR).exists())
        self.assertTrue((REPO_ROOT / DATASETS_DIR).exists())
        self.assertTrue((REPO_ROOT / SHOOT_JSONS_DIR).exists())

    def test_batch_export_writes_datasets_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_root = Path(temp_dir)
            input_json = temp_root / "batch_102_metadata.json"
            output_json = temp_root / "datasets" / "datasets_knowledge_base.json"
            output_csv = temp_root / "datasets" / "datasets_knowledge_base.csv"
            input_json.write_text(
                json.dumps(
                    [
                        {
                            "image_id": "MON0102",
                            "artist": "Walt Disney Company",
                            "title_final": "Castle at dusk",
                            "image_description_final": "A castle image at dusk.",
                            "keywords_final": [
                                "castle",
                                "disneyland",
                                "evening",
                                "travel",
                                "landmark",
                                "vacation",
                                "tourism",
                                "lights",
                                "architecture",
                                "sky",
                            ],
                            "source_url": "https://example.com/image.jpg",
                            "ip_protection": "© Disney",
                            "shoot_number": "102",
                            "orientation": "Landscape",
                            "gpt_model": "gpt-5",
                            "gpt_timestamp": "2026-03-27T00:00:00Z",
                            "gpt_prompt_version": "pixlex_gpt_tags_v2",
                            "gpt_lighting": "evening light",
                            "gpt_camera_distance": "wide shot",
                            "gpt_lens_look": "standard perspective",
                            "gpt_composition": "centered subject",
                            "gpt_primary_subject": "castle",
                        }
                    ]
                ),
                encoding="utf-8",
            )

            subprocess.run(
                [
                    PYTHON,
                    str(REPO_ROOT / "scripts" / "07.export_batch_to_knowledge_base.py"),
                    "--batch",
                    "102",
                    "--input-json",
                    str(input_json),
                    "--output-json",
                    str(output_json),
                    "--output-csv",
                    str(output_csv),
                ],
                check=True,
                cwd=REPO_ROOT,
            )

            self.assertTrue(output_json.exists())
            self.assertTrue(output_csv.exists())

    def test_csv_to_json_by_shoot_cli(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_root = Path(temp_dir)
            csv_path = temp_root / "datasets_knowledge_base.csv"
            output_dir = temp_root / "shoot_jsons"
            csv_path.write_text(
                "\n".join(
                    [
                        "dataset_id,artist,file_name,image_title,image_description,image_keywords,image_url,ip_protection,orientation,linked_shoot",
                        "1,Disney,MON0001.jpg,Title One,Description One,\"castle,lights\",https://example.com/1.jpg,© Disney,Landscape,1",
                        "2,Disney,MON0002.jpg,Title Two,Description Two,\"street,travel\",https://example.com/2.jpg,© Disney,Portrait,1",
                    ]
                ),
                encoding="utf-8",
            )

            subprocess.run(
                [
                    PYTHON,
                    str(REPO_ROOT / "scripts" / "03.batch_transform_csv_to_json.py"),
                    "--csv-path",
                    str(csv_path),
                    "--output-dir",
                    str(output_dir),
                ],
                check=True,
                cwd=REPO_ROOT,
            )

            shoot_file = output_dir / "shoot_0001.json"
            self.assertTrue(shoot_file.exists())
            payload = json.loads(shoot_file.read_text(encoding="utf-8"))
            self.assertEqual(2, len(payload))
            self.assertEqual(1, payload[0]["linked_shoot"])

    def test_csv_to_json_can_write_debug_log_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_root = Path(temp_dir)
            csv_path = temp_root / "datasets_knowledge_base.csv"
            output_dir = temp_root / "shoot_jsons"
            log_dir = temp_root / "logs"
            csv_path.write_text(
                "\n".join(
                    [
                        "dataset_id,artist,file_name,image_title,image_description,image_keywords,image_url,ip_protection,orientation,linked_shoot",
                        "1,Disney,MON0001.jpg,Title One,Description One,\"castle,lights\",https://example.com/1.jpg,© Disney,Landscape,1",
                    ]
                ),
                encoding="utf-8",
            )

            env = os.environ.copy()
            env["LOG_TO_FILE"] = "1"
            env["LOG_LEVEL"] = "DEBUG"
            env["IMAGE_METADATA_BUILDER_LOG_DIR"] = str(log_dir)

            subprocess.run(
                [
                    PYTHON,
                    str(REPO_ROOT / "scripts" / "03.batch_transform_csv_to_json.py"),
                    "--csv-path",
                    str(csv_path),
                    "--output-dir",
                    str(output_dir),
                ],
                check=True,
                cwd=REPO_ROOT,
                env=env,
            )

            self.assertTrue((log_dir / "03_batch_transform_csv_to_json.log").exists())


if __name__ == "__main__":
    unittest.main()
