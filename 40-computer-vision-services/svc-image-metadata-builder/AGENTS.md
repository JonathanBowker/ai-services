---
title: "AGENTS.md"
path: "AGENTS.md"
---
# AGENTS.md

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This file is the repo-wide operating contract for `svc-image-metadata-builder`.

Use it to keep image-processing workflows, runtime paths, and metadata outputs consistent across contributors. It defines:

- the service boundary
- the governed repo structure and runtime directories
- the script responsibilities
- the rules for input and output handling
- the minimum quality checks before work is considered done

## Scope

This root file applies to the entire repository unless a more specific nested `AGENTS.md` overrides or extends local behavior.

The workspace root [`AGENTS.md`](/Users/jbb/AI-Services/AGENTS.md) still provides the master repo layout, agent hierarchy rules, logging defaults, and cross-workspace governance expectations.

## Service role

This repository is a vision-first metadata service for image batches.

It should contain:

- shared runtime helpers under `service/`
- scripts for metadata extraction and transformation
- governed config, schema, and run-state directories
- governed input data placement under `data/`
- optional AI-assisted image enrichment steps
- environment configuration for local execution
- stable runtime directories for inputs and generated outputs

It should not become:

- a generic photo archive
- a dumping ground for raw datasets in version control
- a shared utilities repo detached from the PixLex service boundary
- a mixed research or operating-model repo

## Core principles

1. Treat `data/inputs/batches/` as input data, not as committed source code.
2. Treat `runs/outputs/` as generated runtime output unless a file is explicitly curated.
3. Keep the canonical service scaffold present even when some folders are lightly used.
4. Keep script behavior deterministic where practical.
5. Prefer additive improvements over silent behavioral rewrites.
6. Keep runtime paths documented and stable.
7. Do not commit secrets, local `.env`, virtual environments, or generated logs.
8. Validate script syntax after meaningful changes.

## Repo layout

Preferred structure:

```text
/AGENTS.md
/README.md
/compliance.latest.json
/.env.example
/.gitignore
/requirements.txt
/config/
/data/
  /inputs/
    /batches/
/docs/
  /README.md
/schemas/
/service/
/tools/
/runs/
  /checkpoints/
  /logs/
  /manifests/
  /outputs/
    /batch_exports/
    /datasets/
    /grouped_exports/
    /image_csv/
    /image_json/
    /shoot_jsons/
/scripts/
/tests/
```

Meaning:

- `config/` = governed service configuration defaults and templates
- `data/` = governed source-input placement for local runtime data
- `compliance.latest.json` = root-level mirror of the latest compliance state for instant inspection
- `docs/` = supplementary human-readable reference and operational guidance
- `schemas/` = future validation contracts for inputs and generated outputs
- `service/` = reusable Python runtime helpers and future shared business logic
- `tools/` = bundled third-party utilities or local helper binaries needed by the repo
- `runs/` = checkpoints, logs, manifests, and other governed run-state artifacts
- `data/inputs/batches/` = source images grouped by batch
- `runs/outputs/datasets/` = generated knowledge-base CSV and JSON artifacts
- `runs/outputs/image_json/` = per-image extracted metadata
- `runs/outputs/image_csv/` = flattened CSV exports
- `runs/outputs/batch_exports/` = per-batch structured exports
- `runs/outputs/grouped_exports/` = merged grouped exports
- `runs/outputs/shoot_jsons/` = per-shoot grouped JSON outputs
- `scripts/` = service entrypoints and helpers

## Runtime rules

When working in this repo:

- run scripts from the repo root unless the script explicitly documents another expectation
- preserve the governed `data/` and `runs/outputs/` paths because the scripts use them as default CLI paths
- keep shared reusable code in `service/` rather than adding more logic-only top-level scripts
- keep new scripts under `scripts/`
- do not check in large raw image datasets or generated metadata outputs by default
- prefer ExifTool when available for richer extraction, but keep the documented fallback behavior usable when ExifTool is absent

## Environment rules

- use a repo-local `.venv/` for Python execution
- keep `.env.example` checked in
- never commit `.env`
- if a new environment variable is required, document it in both `README.md` and `.env.example`
- keep model-selection variables context-specific to this repo, for example `OPENAI_IMAGE_TAG_MODEL` and `OPENAI_IMAGE_ANALYSIS_MODEL`
- resolve model selection in this order: explicit CLI override where supported, then repo-specific env var, then documented code fallback
- use `LOG_LEVEL`, `LOG_TO_FILE`, and optional `IMAGE_METADATA_BUILDER_LOG_DIR` for debug logging instead of hard-coding log paths

## Script responsibilities

- `01.batch_extract_full_metadata.py` extracts ExifTool metadata into per-image JSON
- `02.batch_transform_metadata.py` normalizes per-image JSON into batch exports
- `02.big_batch.py` groups multiple batch exports into larger range files
- `03.batch_transform_csv_to_json.py` reads governed dataset CSV input from `runs/outputs/datasets/` by default
- `04.analyse_image_with_llm.py` performs optional single-image LLM analysis
- `05.download_urls_to_batch.py` downloads source images into governed batch input directories
- `06.batch_tag_with_gpt.py` enriches image metadata with GPT-generated fields
- `07.export_batch_to_knowledge_base.py` exports batch data for downstream knowledge-base use
- `json-2-csv.py` flattens per-image JSON into a CSV
- `process_files.sh` applies file-permission helpers to generated outputs

## Logging and checkpoints

- default file logs should go to `runs/logs/`
- runtime manifests or resumability state should go under `runs/manifests/` and `runs/checkpoints/`
- enable file logging through environment variables rather than code edits where practical
- document any new log or checkpoint artifact in `README.md`
- keep the latest repo compliance record at `runs/manifests/compliance.latest.json`
- keep a mirrored copy at the repo root as `compliance.latest.json` for instant inspection
- keep timestamped compliance history snapshots under `runs/manifests/` alongside the latest manifest

## Output and quality rules

Before finalizing meaningful changes, check that:

- scripts still reference the intended runtime directories
- required environment variables are documented
- no raw data or secret files were accidentally added
- generated logs are ignored by `.gitignore`
- Python scripts still compile
- README commands still match the actual script paths
- tests still pass after changing script contracts or default paths

## Final rule

Keep this repo practical, vision-first, and easy to run from a fresh clone.
