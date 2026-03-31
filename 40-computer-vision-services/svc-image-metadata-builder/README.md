---
title: "Image Metadata Builder"
path: "README.md"
---
# Image Metadata Builder

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

`svc-image-metadata-builder` is a computer-vision service repository for extracting, normalizing, enriching, and exporting image metadata from batch-organized image sets.

Its primary job is to turn raw image batches into structured metadata outputs for auditing, licensing workflows, downstream ingestion, and optional AI-assisted tagging.

## Why this repo lives in `40-computer-vision-services`

This repository belongs in `40-computer-vision-services` because its primary inputs are images and image batches, and its runtime behavior is vision-first:

- image metadata extraction via ExifTool
- image-batch normalization and export
- optional image analysis with OpenAI vision models
- batch-level grouped outputs for downstream vision and asset pipelines

Although the repo currently exposes script entrypoints instead of an API server, its main job is still a vision service boundary rather than a shared library or a generic data repo.

## Service layout

```text
svc-image-metadata-builder/
  AGENTS.md
  README.md
  compliance.latest.json
  .env.example
  .gitignore
  requirements.txt
  config/
  data/
    inputs/
      batches/
  docs/
    README.md
  schemas/
  service/
    __init__.py
    runtime.py
  tools/
  runs/
    checkpoints/
    logs/
    manifests/
    outputs/
      batch_exports/
      datasets/
      grouped_exports/
      image_csv/
      image_json/
      shoot_jsons/
  scripts/
  tests/
```

The service now uses a stricter governed runtime model with source inputs under
`data/` and generated artifacts under `runs/outputs/`.

The repo root also keeps a mirrored [`compliance.latest.json`](/Users/jbb/AI-Services/40-computer-vision-services/svc-image-metadata-builder/compliance.latest.json)
for instant inspection, while the canonical compliance history lives under
`runs/manifests/`.

## Pipeline overview

The service currently supports this flow:

1. place source images under `data/inputs/batches/`
2. run `scripts/01.batch_extract_full_metadata.py` to generate per-image JSON under `runs/outputs/image_json/`
3. run `scripts/02.batch_transform_metadata.py` to build per-batch JSON and CSV exports in `runs/outputs/batch_exports/`
4. optionally run `scripts/02.big_batch.py` to produce grouped batch-range outputs in `runs/outputs/grouped_exports/`
5. optionally flatten per-image JSON into CSV with `scripts/json-2-csv.py`
6. optionally export batch records into `runs/outputs/datasets/` with `scripts/07.export_batch_to_knowledge_base.py`
7. optionally convert flat dataset CSV rows into per-shoot JSON with `scripts/03.batch_transform_csv_to_json.py`
8. optionally enrich metadata with GPT image tagging using `scripts/06.batch_tag_with_gpt.py`

## Current scripts

- `scripts/01.batch_extract_full_metadata.py`
- `scripts/02.batch_transform_metadata.py`
- `scripts/02.big_batch.py`
- `scripts/03.batch_transform_csv_to_json.py`
- `scripts/04.analyse_image_with_llm.py`
- `scripts/05.download_urls_to_batch.py`
- `scripts/06.batch_tag_with_gpt.py`
- `scripts/07.export_batch_to_knowledge_base.py`
- `scripts/json-2-csv.py`
- `scripts/process_files.sh`

## Governed runtime directories

- `config/` for service-level configuration defaults and local config templates
- `data/` for governed source inputs and local runtime data placement
- `docs/` for supplementary human-readable operational and reference material
- `schemas/` for future validation contracts covering inputs and outputs
- `service/` for shared runtime helpers and future reusable service logic
- `runs/` for logs, manifests, checkpoints, and governed generated run outputs
- `data/inputs/batches/` for source image inputs
- `runs/outputs/datasets/` for generated knowledge-base CSV and JSON artifacts
- `runs/outputs/image_json/` for generated per-image metadata artifacts
- `runs/outputs/image_csv/` for flattened CSV exports
- `runs/outputs/batch_exports/` for generated per-batch exports
- `runs/outputs/grouped_exports/` for generated grouped exports
- `runs/outputs/shoot_jsons/` for generated per-shoot JSON artifacts
- `tests/` for service contract checks

## Requirements

- Python 3
- ExifTool on `PATH` or bundled under `tools/` for full extraction, with a Pillow/file-metadata fallback when ExifTool is unavailable
- optional OpenAI API access for GPT-assisted image analysis or tagging

Install Python dependencies with:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
```

If you want GPT-assisted steps, copy `.env.example` to `.env` and set `OPENAI_API_KEY`.

Context-specific model defaults can also be configured in `.env`:

```bash
OPENAI_IMAGE_TAG_MODEL=gpt-5
OPENAI_IMAGE_ANALYSIS_MODEL=gpt-4o
```

Resolution order is:
1. explicit CLI `--model` where the script supports it
2. repo-specific env var
3. documented code fallback

Optional debug logging can be enabled without code changes:

```bash
LOG_TO_FILE=1 LOG_LEVEL=DEBUG python3 scripts/03.batch_transform_csv_to_json.py
```

By default, file logs are written to `runs/logs/`. You can override that
location with `IMAGE_METADATA_BUILDER_LOG_DIR`.

## Typical commands

From the repo root:

```bash
python3 scripts/01.batch_extract_full_metadata.py
python3 scripts/02.batch_transform_metadata.py
python3 scripts/02.big_batch.py
```

For one batch:

```bash
python3 scripts/01.batch_extract_full_metadata.py --batch 102
python3 scripts/02.batch_transform_metadata.py --batch 102 --no-combined
```

For GPT tagging:

```bash
python3 scripts/06.batch_tag_with_gpt.py --batch 102 --model gpt-5 --workers 2
python3 scripts/02.batch_transform_metadata.py --batch 102 --no-combined
```

Without a CLI override, `scripts/06.batch_tag_with_gpt.py` uses
`OPENAI_IMAGE_TAG_MODEL` and falls back to `gpt-5`.

`scripts/04.analyse_image_with_llm.py` uses `OPENAI_IMAGE_ANALYSIS_MODEL`
and falls back to `gpt-4o`.

For knowledge-base export and per-shoot JSON:

```bash
python3 scripts/07.export_batch_to_knowledge_base.py --batch 102
python3 scripts/03.batch_transform_csv_to_json.py --csv-path runs/outputs/datasets/datasets_knowledge_base.csv
```

## Current status

This repository is a governed service rebuild of an existing PixLex script bundle.

The next sensible improvements would be:

- define schemas for key output files
- add a single orchestrator CLI for common workflows
- continue migrating script internals into reusable `service/` modules
- optionally validate the richer ExifTool-specific extraction path on a machine where ExifTool is installed

## Suggested metadata

- `layer:svc`
- `domain:vision`
- `category:40-computer-vision-services`
- `agentic:yes`
- `runtime:python`
- `lifecycle:incubation`
