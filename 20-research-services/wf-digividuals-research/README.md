---
title: "Digividuals Research"
path: "README.md"
---
# Digividuals Research

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

`wf-digividuals-research` is a governed research workflow repository for designing, running, analysing, and packaging study-centric market research.

Its primary job is to provide a repeatable operating model for research studies, with clear separation between design, fieldwork evidence, analysis, and outputs.

It provides:

- a canonical folder model for studies
- reusable YAML and Markdown templates
- starter schemas for key artefacts
- scripts to initialize studies, validate structure, and export YAML to JSON
- structured report sources for `report`, `summary`, and `data-summary`
- documentation for mixed-method, interview-only, survey-only, and source-grounded workflows

## Why this repo lives in `20-research-services`

This repository belongs in `20-research-services` because its primary job is to support evidence-backed research workflows and research delivery.

It uses the `wf-` prefix because this is a workflow-oriented repo rather than a deployable API or a generic shared library.

## Research modes

The repository supports:

- qualitative research, including interview planning, transcript-based analysis, quotes, themes, and insights
- quantitative research, including survey design, respondent datasets, codebooks, cross-tabs, and statistical summaries
- mixed-method studies that combine qualitative and quantitative artefacts
- secondary source grounding workflows for evidence-backed synthesis

## Workflow layout

```text
wf-digividuals-research/
  AGENTS.md
  README.md
  compliance.latest.json
  .gitignore
  .env.example
  requirements.txt
  .agents/
    skills/
  docs/
    README.md
  examples/
    README.md
  config/
  schemas/
  templates/
  prompts/
  libraries/
  studies/
  scripts/
  runs/
    checkpoints/
    logs/
    manifests/
    outputs/
  tests/
  archive/
```

This repo stays workflow-centric, so `templates/`, `libraries/`, and `studies/` remain first-class rather than being forced into a service-style layout. The stricter alignment pass adds the shared root-skeleton areas that help consistency across the workspace without breaking the study model.

## Current capabilities

The repository currently includes:

- reusable study templates under `templates/`
- validation and rendering utilities under `scripts/`
- starter schemas under `schemas/`
- supporting methodology and SOP documents under `docs/`
- a sample study under `studies/us-travel-company-entering-paris/`
- repo-level tests under `tests/`
- repo compliance manifests under `runs/manifests/`

## Key docs

- [Working With Codex](docs/working-with-codex.md)
- [Repository Structure](docs/repository-structure.md)
- [Methodology](docs/methodology.md)
- [Use Cases And Case Studies](docs/use-cases-and-case-studies.md)
- [Experience First Case Studies](docs/experience-first-case-studies.md)
- [Source Grounding Workflow](docs/source-grounding-workflow.md)
- [Interview-Only SOP](docs/sop-interview-only.md)
- [Survey-Only SOP](docs/sop-survey-only.md)
- [Mixed-Methods SOP](docs/sop-mixed-methods.md)

## Typical commands

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 scripts/init-study.py urban-gen-z-savers --title "Urban Gen Z Savers"
python3 scripts/validate-repo.py
python3 scripts/export-yaml-to-json.py urban-gen-z-savers
python3 scripts/render-report.py urban-gen-z-savers
python3 scripts/render-report-bundle.py urban-gen-z-savers
python3 -m unittest discover -s tests -v
```

If runtime configuration is introduced later, copy `.env.example` to `.env` and add local values there. Do not commit `.env` or `.venv/`.

## Compliance manifests

The current repo compliance state is tracked in:

- `compliance.latest.json` for instant root-level inspection
- `runs/manifests/compliance.latest.json` for the canonical latest record
- `runs/manifests/compliance-YYYY-MM-DDTHH-MM-SSZ.json` for timestamped history snapshots

## Suggested metadata

- `layer:wf`
- `domain:research`
- `category:20-research-services`
- `agentic:yes`
- `runtime:python`
- `lifecycle:incubation`
