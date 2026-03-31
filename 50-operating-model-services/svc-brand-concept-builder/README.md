---
title: "Brand Concept Builder"
path: "README.md"
---
# Brand Concept Builder

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

`svc-brand-concept-builder` is a standalone operating-model service for building brand concepts and structured brand outputs through an orchestrated multi-agent workflow.

Its primary job is to take an incoming brief, interrogate it, coordinate specialist brand work, and produce aligned strategic, creative, and documentation-ready outputs.

## Why this repo lives in `50-operating-model-services`

This repository belongs in `50-operating-model-services` because its primary job is to generate and structure brand operating-model outputs such as concept frameworks, positioning logic, messaging territories, and packaged deliverables.

It may use multiple agents internally, but the service boundary is the brand-domain operating model, not a generic agent runtime platform.

## Service model

The system is designed around four roles:

- **Orchestrator** for brief interrogation, task routing, synthesis, and checkpoint decisions
- **Strategist** for audience, positioning, market logic, and messaging rationale
- **Creative Director** for concept routes, expression, tone, and narrative development
- **Documenter** for packaging approved work into usable outputs

The goal is to support parallel thinking with structured checkpoints rather than siloed handoffs.

## Core workflow

The working model is:

1. interrogate the brief
2. classify the task mode
3. launch strategic and/or creative work
4. compare outputs at alignment checkpoints
5. refine until the concept is coherent
6. hand mature work to documentation and publishing

The Orchestrator is not a passive router. It is expected to behave like a working lead that can track state, reconcile tensions, and decide when work is ready to publish.

## Service layout

```text
svc-brand-concept-builder/
  AGENTS.md
  README.md
  compliance.latest.json
  .env.example
  .gitignore
  requirements.txt
  .agents/skills/
  docs/
    README.md
    implementation-flow.md
  examples/
    briefs/
      sample_brand_brief.json
  config/
    defaults.json
  schemas/
    brief.schema.json
  scripts/
    run_brand_concept_builder.py
  service/
    core/
    logging/
    models/
    prompts/
    state/
    workflows/
  runs/
    checkpoints/
    logs/
    manifests/
    outputs/
  tests/
```

## Current status

This repository now has a first working deterministic implementation as well as the governed service scaffold.

Implemented elements now in place:

- brief schema under `schemas/`
- JSON and YAML brief support through the shared brief loader
- deterministic orchestrator under `service/workflows/`
- role prompt contracts under `service/prompts/`
- sample brief input under `examples/briefs/`
- explicit checkpoints, logs, manifests, and packaged outputs
- repo contract tests plus end-to-end workflow tests

Next implementation steps are to improve sophistication rather than to create the basic runtime from scratch:

- replace or augment deterministic role logic with model-backed role execution
- add richer schemas for task state and packaged outputs
- introduce multiple packaging formats such as deck and worksheet variants
- add evaluation fixtures for concept quality and coherence

## Verification

Run the bundled sample workflow:

```bash
python3 scripts/run_brand_concept_builder.py --brief examples/briefs/sample_brand_brief.json --run-id sample-brand-concept
python3 scripts/run_brand_concept_builder.py --brief examples/briefs/mdh_brand_brief.yaml --run-id mdh-brand-concept
```

Current verification covers both repo contracts and the working sample path:

```bash
python3 -m unittest discover -s tests -v
```

The sample run writes:

- checkpoints to `runs/checkpoints/<run-id>/`
- logs to `runs/logs/<run-id>/pipeline.log`
- a run manifest to `runs/manifests/run-<run-id>.json`
- packaged outputs to `runs/outputs/<run-id>/`

## Compliance manifests

The current governance status is tracked in:

- `compliance.latest.json` for instant root-level inspection
- `runs/manifests/compliance.latest.json` for the canonical latest record
- `runs/manifests/compliance-YYYY-MM-DDTHH-MM-SSZ.json` for timestamped history snapshots

## Initial success criteria

A first working version is successful if it can:

1. receive a brand concept brief
2. classify the work correctly
3. create and maintain a structured task list
4. delegate to the right specialist roles
5. reconcile strategy and creative outputs
6. determine when concept maturity is sufficient
7. pass approved material to the documentation layer for packaging

## Suggested metadata

- `layer:svc`
- `domain:operating-models`
- `category:50-operating-model-services`
- `agentic:yes`
- `runtime:python|mixed`
- `lifecycle:incubation`
