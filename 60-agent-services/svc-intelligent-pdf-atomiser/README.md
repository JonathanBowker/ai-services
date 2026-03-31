---
title: "Intelligent PDF Atomiser"
path: "README.md"
---
# Intelligent PDF Atomiser

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

`svc-intelligent-pdf-atomiser` is an agent-service repository for turning PDFs into structured, verifiable outputs.

Its primary job is to orchestrate a staged pipeline that:

- normalizes supported inputs into a canonical PDF
- inspects PDF structure
- renders page screenshots
- extracts text and images
- classifies the document
- enriches image metadata
- reconstructs markdown
- verifies reconstruction quality
- packages outputs for downstream delivery
- extracts domain-aware entities for supported document types

## Why this repo lives in `60-agent-services`

This repository belongs in `60-agent-services` because its primary job is agentic orchestration with explicit stage contracts, resumability, manifests, and verification.

## Repo tree

```text
svc-intelligent-pdf-atomiser/
  AGENTS.md
  README.md
  compliance.latest.json
  .gitignore
  .env.example
  requirements.txt
  .agents/
    skills/
  config/
  docs/
  examples/
  schemas/
  scripts/
    run_pdf_workflow.py
  service/
    AGENTS.md
    agents/
    workflows/
    state/
    core/
    adapters/
    logging/
  tests/
    fixtures/
  runs/
    checkpoints/
    logs/
    manifests/
    outputs/
```

## Directory roles

- `service/` contains committed service code. Stage agents live in `service/agents/`, orchestration lives in `service/workflows/`, state helpers live in `service/state/`, PDF utilities live in `service/core/`, and provider integrations live in `service/adapters/`.
- `config/` contains committed runtime defaults such as OpenAI, CDN, packaging, and domain-entity settings.
- `schemas/` contains JSON schemas used to validate manifests and structured outputs.
- `scripts/` contains operator entrypoints. The main CLI is `scripts/run_pdf_workflow.py`.
- `runs/checkpoints/` contains per-job working artifacts and stage manifests.
- `runs/logs/` contains per-job pipeline logs.
- `runs/outputs/` contains packaged delivery outputs such as bundles and zips.
- `tests/` contains smoke tests, stage tests, helper tests, and fixtures.

## Current behavior

The repository now includes a runnable end-to-end implementation with 12 explicit stages:

1. normalize input
2. ingest and profile PDF structure
3. render screenshots
4. extract text and image hints
5. categorize document type
6. enrich image metadata
7. assign stable image names
8. reconstruct markdown
9. verify reconstruction quality
10. rewrite image URLs for CDN use when configured
11. package delivery outputs
12. extract smart entities and brand graph artifacts when applicable

Current runtime behavior:

- writes stage manifests into `runs/checkpoints/{job_id}/`
- writes pipeline logs into `runs/logs/{job_id}/pipeline.log`
- writes packaged outputs into `runs/outputs/{job_id}/`
- uses deterministic heuristic extraction by default
- uses OpenAI-backed extraction, categorization, and entity extraction when configured
- supports resume and stage-range execution

## Run it

From the repo root:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/run_pdf_workflow.py --input examples/2024-Report-to-the-Nations.pdf --job-id smoke-test
```

To enable OpenAI-backed stages:

```bash
cp .env.example .env
```

Then set:

```bash
OPENAI_API_KEY=your_key_here
```

Useful flags:

- `--resume` skips stages that already completed successfully
- `--start-stage N` resumes from a specific stage
- `--end-stage N` stops after a specific stage
- `--verbose` emits info-level console logs
- `--debug` emits debug-level console logs

## Logging and runtime state

The standard runtime locations are:

- checkpoints: `runs/checkpoints/{job_id}/`
- logs: `runs/logs/{job_id}/pipeline.log`
- outputs: `runs/outputs/{job_id}/`

The CLI always writes a persistent log file, and `--verbose` or `--debug` increases console visibility without changing the file log.

## Tests

Run the current verification suite with:

```bash
python3 -m unittest discover -s tests -v
```

The current suite covers:

- end-to-end workflow smoke behavior
- stage-level contracts
- late-stage packaging and entity extraction behavior
- shared helper behavior in `service/state/common.py`
- PDF utility behavior in `service/core/pdf_tools.py`

## Compliance Manifest

The repo's latest governance and verification record should be kept at:

- [compliance.latest.json](/Users/jbb/AI-Services/60-agent-services/svc-intelligent-pdf-atomiser/compliance.latest.json)
- [runs/manifests/compliance.latest.json](/Users/jbb/AI-Services/60-agent-services/svc-intelligent-pdf-atomiser/runs/manifests/compliance.latest.json)

Timestamped compliance snapshots should be stored under `runs/manifests/`.

## Suggested metadata

- `layer:svc`
- `domain:agents`
- `category:60-agent-services`
- `agentic:yes`
- `runtime:python`
- `lifecycle:incubation`
