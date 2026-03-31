---
title: "Business Integrity Contextual Risk Assessment System"
path: "README.md"
---
# Business Integrity Contextual Risk Assessment System

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

`svc-contextual-risk-assessor` is an agent-service repository for running end-to-end Business Integrity contextual risk assessments for impact investments and development finance transactions.

The service is designed to answer three questions for a target company or portfolio company:

1. What is the integrity risk context?
2. How well is the company managing those risks?
3. What should be done about the gaps?

## Why this repo lives in `60-agent-services`

This repository belongs in `60-agent-services` because its primary job is staged agent orchestration with explicit handoffs, resumable state, OSINT-enriched analysis, calibrated outputs, and a human review checkpoint.

## Current status

This repo is currently `scaffold-first`.

The workflow contract is defined in [AGENTS.md](/Users/jbb/AI-Services/60-agent-services/svc-contextual-risk-assessor/AGENTS.md), and the repository now includes an initial runnable scaffold. Earlier draft docs described a conceptual pipeline; the current repo now contains the first checked-in `scripts/`, `service/`, and `runs/` layout that future stage implementations should extend.

Current expectations:

- the repo now includes a runnable intake bootstrap CLI at `scripts/run_assessment.py`
- runtime artifacts live under `runs/`, not under ad hoc `projects/` folders
- model and provider configuration uses repo-specific `CRA_*` variables
- the full stage pipeline is still not implemented, so this repo should not yet be treated as production-ready

## What the service does

The workflow processes uploaded diligence materials, enriches them with open-source research, calibrates the risk landscape, and produces two output packages:

- an investor-facing package
- a portfolio-company-facing package

Core characteristics:

- right-fit calibration so companies are assessed against a scale-appropriate baseline
- evidence-backed narrative outputs grounded in uploaded material and OSINT
- automatic rework of downstream stages when the right-fit tier shifts materially
- one human checkpoint at the end of the pipeline rather than manual approval gates at every stage

## Workflow summary

The governed workflow has ten stage roles:

| Stage | Role | Primary output |
|---|---|---|
| `0A` | Upload and validation | `manifest.json` |
| `0B` | Normalize to English markdown | normalized markdown set |
| `0C` | Document categorization | `categorisation_matrix.json` |
| `0D` | Indexed persistence of working set | run workspace |
| `1` | Initial right-fit assessment | `right_fit_profile.md` |
| `2` | Document extraction | `extraction_summary.md` |
| `3` | OSINT plan, self-check, and execution | `osint_summary.md` |
| `4` | Gross risk calibration and tier review | `gross_risk_calibration.md` |
| `5` | Contextual risk narrative drafting | two narrative files |
| `6` | Gap analysis, risk register, and action plan | six output files |

Non-negotiable workflow rules:

- minimum required source inputs are one CIP and one BIQ
- downstream analysis is performed in English
- high-impact ambiguity pauses the workflow for user input
- minor ambiguity is logged and allowed to proceed
- the final gap analysis must always cover the nine mandatory control categories defined in `AGENTS.md`

## Repo tree

Checked-in structure:

```text
svc-contextual-risk-assessor/
  AGENTS.md
  README.md
  compliance.latest.json
  .gitignore
  .env.example
  requirements.txt

  docs/
  examples/
  tests/

  .agents/
    skills/

  config/
  schemas/
  scripts/

  service/
    api/
    agents/
    workflows/
    prompts/
    core/
    models/
    state/
    adapters/
    logging/

  data/
    inputs/
    fixtures/
    curated/
    scratch/

  runs/
    checkpoints/
    logs/
    manifests/
    outputs/
```

This scaffold is intentionally light. Some directories are placeholders today, but new implementation work should build within this structure rather than reintroducing top-level `agents/`, `prompts/`, `templates/`, or `projects/` folders as the primary layout.

## Runtime artifacts

Each assessment run should have a stable `assessment_id`.

Preferred runtime layout:

```text
runs/
  checkpoints/
    <assessment_id>/
      intake/
      normalized/
      categorized/
      extracted/
      osint/
      calibration/
  logs/
    <assessment_id>/
      pipeline.log
  manifests/
    <assessment_id>.json
    compliance.latest.json
    compliance-YYYY-MM-DDTHH-MM-SSZ.json
  outputs/
    <assessment_id>/
      contextual_risk_narrative_investor.md
      contextual_risk_narrative_portfolio.md
      gap_analysis_matrix_investor.md
      gap_analysis_matrix_portfolio.md
      risk_register_investor.md
      risk_register_portfolio.md
      action_plan_investor.md
      action_plan_portfolio.md
```

Operational expectations:

- stage working files go in `runs/checkpoints/<assessment_id>/`
- persistent logs go in `runs/logs/<assessment_id>/pipeline.log`
- human-facing outputs go in `runs/outputs/<assessment_id>/`
- run and compliance manifests go in `runs/manifests/`

## Configuration

Environment configuration should be explicit and repo-specific. The default variable names are shown in [.env.example](/Users/jbb/AI-Services/60-agent-services/svc-contextual-risk-assessor/.env.example).

Recommended configuration groups:

- provider credentials such as `OPENAI_API_KEY`
- stage-specific model selection such as `CRA_MODEL_AGENT_1`, `CRA_MODEL_AGENT_3`, and `CRA_MODEL_AGENT_5`
- runtime and storage settings such as `CRA_STORAGE_ROOT`
- research-provider settings such as `CRA_RESEARCH_PROVIDER`
- logging controls such as `CRA_LOG_LEVEL` and `CRA_LOG_TO_FILE`
- workflow behavior flags such as `CRA_TIER_SHIFT_AUTO_RERUN`

Preferred resolution order:

1. explicit CLI override when supported
2. committed config file
3. environment variable
4. documented code fallback

## Running the service

The repo now includes an initial CLI that creates the governed run workspace for a new assessment and can execute Stage `0A` document intake.

Install dependencies:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Load local configuration:

```bash
cp .env.example .env
```

Initialize a new assessment with document intake:

```bash
.venv/bin/python scripts/run_assessment.py \
  --assessment-id biomas-brazil \
  --company-name "Biomas Brazil" \
  --input-dir /path/to/source-docs \
  --verbose
```

Current behavior of the CLI:

- loads repo-local `.env` values when available
- creates the governed `runs/checkpoints/`, `runs/logs/`, `runs/manifests/`, and `runs/outputs/` paths for the assessment
- validates supported Stage `0A` source files from the supplied input directory
- copies accepted files into `runs/checkpoints/<assessment_id>/intake/`
- writes `runs/checkpoints/<assessment_id>/intake/manifest.json`
- writes a run manifest and stage status file
- writes a starter `assumptions_log.md`
- prepares the workspace for a future Stage `0B` normalization implementation

Currently supported intake file types:

- `.pdf`
- `.docx`
- `.doc`
- `.xlsx`
- `.xls`
- `.csv`
- `.txt`
- `.md`

The end-to-end stage pipeline is still pending. Older draft commands that referenced root-level `agents/` or `projects/` folders should be treated as superseded.

## Output package

The service should eventually produce these eight human-facing deliverables per assessment:

- `contextual_risk_narrative_investor.md`
- `contextual_risk_narrative_portfolio.md`
- `gap_analysis_matrix_investor.md`
- `gap_analysis_matrix_portfolio.md`
- `risk_register_investor.md`
- `risk_register_portfolio.md`
- `action_plan_investor.md`
- `action_plan_portfolio.md`

The investor package should be formal and evidence-heavy. The portfolio package should be practical, constructive, and calibrated to the final right-fit tier.

## Verification

The repo now includes a minimal automated verification suite for the checked-in scaffold.

Current verification command:

```bash
python3 -m unittest discover -s tests -v
```

Current checked-in coverage:

- bootstrap workspace creation
- Stage `0A` intake validation and copy behavior
- run manifest and intake manifest contract checks

Future verification should add:

- tier-shift rerun coverage
- ambiguity-handling coverage
- schema validation for structured outputs

## Compliance manifest

The repo preserves its latest governance and verification record at:

- [compliance.latest.json](/Users/jbb/AI-Services/60-agent-services/svc-contextual-risk-assessor/compliance.latest.json)
- [runs/manifests/compliance.latest.json](/Users/jbb/AI-Services/60-agent-services/svc-contextual-risk-assessor/runs/manifests/compliance.latest.json)

Timestamped compliance snapshots are stored under `runs/manifests/`.

## Suggested metadata

- `layer:svc`
- `category:60-agent-services`
- `domain:business-integrity`
- `agentic:yes`
- `runtime:python`
- `status:scaffold-first`
