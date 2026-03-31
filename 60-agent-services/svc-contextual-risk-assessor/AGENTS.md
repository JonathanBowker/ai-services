---
title: "AGENTS.md"
path: "AGENTS.md"
---
# AGENTS.md

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This file is the repo-wide operating contract for `svc-contextual-risk-assessor`.

The repo's primary job is to run an end-to-end Business Integrity contextual risk assessment workflow for an investment target or portfolio company. It belongs in `60-agent-services` because its core boundary is agent orchestration, staged analysis, checkpointed state, and packaged assessment outputs.

Use this file to keep future implementation, documentation, prompts, schemas, and runtime artifacts aligned with one clear service contract.

## Scope

This file applies to the entire repository unless a more specific nested `AGENTS.md` overrides a subdirectory.

The workspace root [AGENTS.md](/Users/jbb/AI-Services/AGENTS.md) and category-level [60-agent-services/AGENTS.md](/Users/jbb/AI-Services/60-agent-services/AGENTS.md) still apply. This repo-local file narrows behavior for the contextual risk assessor specifically.

## Current status

As of 2026-03-31 this repository is scaffold-first. The existing docs describe the intended workflow, and the repo now includes an initial checked-in implementation scaffold under `scripts/`, `service/`, and `runs/`.

Until the full stage pipeline is built out:

- treat this file as the canonical repo contract
- keep new implementation aligned to the structure below
- avoid introducing ad hoc top-level folders that compete with `service/`, `scripts/`, `data/`, or `runs/`
- treat earlier references to root-level `agents/`, `prompts/`, `templates/`, and `projects/` as conceptual draft structure, not the preferred final layout

## Repo structure

Preferred repository shape:

```text
svc-contextual-risk-assessor/
  AGENTS.md
  README.md
  .gitignore
  .env.example
  pyproject.toml | requirements.txt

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

Repo-specific rules:

- committed application logic belongs under `service/`, not in top-level runtime folders
- operator entrypoints belong under `scripts/`
- durable prompt contracts belong under `service/prompts/`
- provider integrations belong under `service/adapters/`
- typed workflow and artifact models belong under `service/models/` and `schemas/`
- generated assessment artifacts belong under `runs/`, not in committed source directories
- raw user-supplied inputs may live under `data/inputs/` only when the repo intentionally manages local sample inputs; per-run uploaded files should normally be copied into run-scoped working locations under `runs/checkpoints/`

## Runtime directory contract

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
    compliance.latest.json
    compliance-YYYY-MM-DDTHH-MM-SSZ.json
    <assessment_id>.json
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

Rules:

- keep stage working files in `runs/checkpoints/<assessment_id>/`
- keep persistent logs in `runs/logs/<assessment_id>/`
- keep packaged human-facing deliverables in `runs/outputs/<assessment_id>/`
- keep run manifests and compliance summaries in `runs/manifests/`
- if compatibility requires a legacy `projects/` path, document it as an alias or migration layer; do not make it the default for new code

## Workflow contract

The service performs one governed workflow from upload to review package. The workflow is stage-based and each stage must declare its inputs, outputs, and rerun behavior explicitly.

### Stage summary

| Stage | Role | Primary outputs |
|---|---|---|
| `0A` | Upload and validate files | `manifest.json`, validation report |
| `0B` | Normalize source material to English markdown | normalized markdown files, normalization log |
| `0C` | Categorize documents at document level | `categorisation_matrix.json` |
| `0D` | Persist indexed working set | run-scoped document workspace |
| `1` | Assess initial right-fit tier | `right_fit_profile.md` |
| `2` | Extract company-specific risk parameters | `extraction_summary.md` |
| `3` | Plan, self-assess, and execute OSINT | `osint_summary.md` |
| `4` | Calibrate gross risk and review tier | `gross_risk_calibration.md` |
| `5` | Draft contextual risk narratives | investor and portfolio narratives |
| `6` | Produce gap analysis, risk register, and action plan | six output package files |

### Non-negotiable domain rules

- the workflow must answer three questions:
  - what is the integrity risk context
  - how well is the company managing those risks
  - what should be done about the gaps
- the minimum required source documents are one CIP and one BIQ
- all downstream analysis is in English
- translation happens during normalization, before later stages consume the content
- every material claim in downstream narrative outputs must trace back to a source document or an OSINT source
- every run produces two audience variants:
  - investor-facing
  - portfolio-company-facing

## Ambiguity and escalation rules

All stages must follow one ambiguity policy.

High-impact ambiguity:

- pause the workflow and surface the issue for user input before proceeding
- log the blocked field, why it matters, and which downstream stages are affected

Minor ambiguity:

- make the narrowest reasonable assumption
- log the assumption, rationale, and stage owner
- continue without creating an unnecessary human gate

High-impact ambiguities include anything likely to change:

- the right-fit tier
- the gross risk calibration
- whether a mandatory control category is materially in scope

Examples include missing headcount, unclear operating geography, or uncertain intermediary usage where those facts would alter the control expectation baseline.

## Right-fit calibration rules

The right-fit tier is a durable repo concept and should not be weakened in implementation.

Required tier model:

- `Tier A`: early-stage companies with limited scale and no mature compliance function
- `Tier B`: growth companies with more formalized controls and broader operating complexity
- `Tier C`: enterprise-scale companies with mature governance and a dedicated compliance capability

Implementation rules:

- Agent 1 sets the initial tier from CIP and BIQ evidence
- Agent 4 may revise the tier upward when the calibrated risk context materially exceeds the initial operating profile
- if the tier shifts, the workflow must re-run the relevant downstream stages with the revised tier lens before finalizing outputs
- the reason for a shift must be written to persistent state and surfaced at human review

## Mandatory controls baseline

Agent 6 must always assess these nine categories, even if no supporting document was uploaded:

1. Anti-Bribery and Corruption
2. Fraud prevention
3. Conflicts of Interest
4. Anti-Money Laundering
5. Whistleblower or Speak-Up
6. Third-Party Due Diligence
7. Fair Competition or Antitrust
8. Trade Controls or Sanctions
9. Gifts and Hospitality

Rules:

- missing documentation does not remove a category from scope
- if no artifact exists for a mandatory category, default the category to a limited-control finding and record it as a gap
- control expectations must be calibrated to the final right-fit tier, not to an abstract multinational best-practice standard

## State, checkpoints, and reruns

This workflow is expected to be resumable.

Defaults:

- each stage writes its output before handing off to the next stage
- each stage should expose a stable checkpoint artifact or manifest
- reruns should reuse successful prior artifacts when inputs have not changed
- if a tier shift or human override invalidates downstream reasoning, re-run only the impacted stages and archive superseded artifacts predictably
- use explicit versioning such as `_v1`, `_v2`, or manifest-linked revisions rather than silent overwrite when auditability matters

Minimum persisted artifacts per run:

- intake manifest
- assumptions log
- stage status or checkpoint manifest
- final output package
- run summary manifest with timestamps, models used, and rerun history

## Logging rules

Logging must support both debugging and auditability.

Defaults:

- write file logs to `runs/logs/<assessment_id>/pipeline.log`
- keep console logging quiet by default and make verbosity configurable
- support environment-driven controls such as `LOG_LEVEL`, `LOG_TO_FILE`, or repo-specific equivalents
- log stage starts, stage finishes, retries, pauses, tier shifts, and final status
- do not rely on ad hoc print statements as the primary debugging path
- ignore transient logs and run artifacts in version control unless intentionally curated

## Model and provider configuration

This repo uses external model providers and open-source research sources, so configuration must stay explicit and swappable.

Rules:

- do not hard-code one model as the only supported runtime option
- prefer this resolution order:
  - explicit CLI override when supported
  - repo config file
  - environment variable
  - documented code fallback
- use repo-specific environment variable names instead of reusing unrelated names from other services
- separate model settings by responsibility when different stages have different needs
- keep web search or research provider configuration explicit and documented
- document all required variables in `.env.example` and `README.md`

Recommended naming pattern:

- `CRA_MODEL_AGENT_1`
- `CRA_MODEL_AGENT_3`
- `CRA_MODEL_AGENT_5`
- `CRA_RESEARCH_PROVIDER`
- `CRA_STORAGE_ROOT`
- `CRA_LOG_LEVEL`

## Service code boundaries

When implementation is added, keep responsibilities legible:

- `service/agents/` holds stage-agent role logic
- `service/workflows/` holds the end-to-end orchestration graph or pipeline controller
- `service/prompts/` holds durable prompt contracts and prompt fragments
- `service/core/` holds domain logic that should not depend on a specific orchestration framework
- `service/models/` holds typed domain models, artifact contracts, and state objects
- `service/state/` holds checkpointing, manifest writing, resumability, and run-state helpers
- `service/adapters/` holds model-provider, search-provider, storage, and document-processing integrations
- `service/logging/` holds structured logging setup and shared logging helpers
- `service/api/` is optional and should exist only if the repo exposes an HTTP, CLI, or worker boundary beyond helper scripts

## Documentation rules

Durable docs in this repo must be understandable to both humans and agents.

Defaults:

- every Markdown file should include YAML front matter with at least `title` and `path`
- keep the `path` value aligned to the repo-relative location
- include the Advanced Analytica copyright notice in owned files
- keep `README.md` aligned with the actual repo tree and runtime contract
- if the repo tree changes materially, update the documented tree in the same change
- if workflow stages, output filenames, or runtime paths change, update `README.md`, this file, and any examples together

## Script and entrypoint rules

Every Python or shell entrypoint must include a file-level docstring or header comment describing:

- purpose
- inputs
- outputs
- side effects
- expected working directory or runtime context
- required environment variables

If a script participates in a stage handoff, its header should say which artifacts it reads and writes.

## Verification minimums

Do not treat this repo as production-ready without a minimum verification story.

Expected verification once implementation exists:

- a smoke run that exercises the main path from intake through final package generation
- contract tests for key stage artifacts and manifests
- schema validation for structured JSON outputs
- tests covering tier-shift rerun behavior
- tests or fixtures covering missing-policy and ambiguity-handling behavior

If tests are still absent, `README.md` must say so plainly.

## Compliance manifest

For runnable versions of this repo, maintain:

- canonical latest compliance manifest at `runs/manifests/compliance.latest.json`
- root mirror at `compliance.latest.json`
- timestamped snapshots at `runs/manifests/compliance-YYYY-MM-DDTHH-MM-SSZ.json`

Each meaningful compliance pass should record:

- repo name
- checked timestamp
- performer
- overall status
- checks performed
- known gaps or exceptions
- evidence such as commands, logs, or artifact paths

Do not mark the repo fully compliant when critical workflow paths remain unverified.

## Change management

Treat changes to stage boundaries and artifact paths as governance changes, not incidental edits.

When changing:

- workflow stages
- output filenames
- runtime directories
- model configuration variables
- required inputs
- review checkpoint behavior

update the relevant docs, examples, schemas, tests, and manifests in the same change.

## Suggested repo metadata

- `layer:svc`
- `category:60-agent-services`
- `domain:business-integrity`
- `agentic:yes`
- `runtime:python`
- `status:scaffold-first`
