---
title: "AGENTS.md"
path: "70-data-model-and-evals/AGENTS.md"
---
# AGENTS.md

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This file governs repositories classified under `70-data-model-and-evals`.

Use it to keep classification, naming, and local repo expectations consistent for data, model, and evaluation repos in this category.

## Scope

This file applies to everything under `70-data-model-and-evals/` unless a more specific nested `AGENTS.md` overrides or extends local behavior.

The workspace root [`AGENTS.md`](/Users/jbb/AI-Services/AGENTS.md) still provides the master repo layout, agent hierarchy rules, logging defaults, and cross-workspace governance expectations.

## Category definition

Datasets, annotations, prompts, configs, benchmarks, and evaluation assets that support services and workflows.

## Classification cues

A repo belongs here when most of these are true:

- the primary contents are datasets, prompts, configs, annotations, or benchmark assets
- the repo name starts with `data-`, `model-`, or `eval-`
- the repo is consumed by services rather than acting as the service itself

## When not to use this category

- user-facing production services
- infrastructure and deployment repos
- shared runtime libraries

## Naming guidance

- prefer stable prefixes that reflect the repo's primary job
- use `data-` for dataset and annotation repos
- use `model-` for prompts, configs, and reusable model assets
- use `eval-` for benchmark and evaluation repos

## Category-level repo guidance

Typical repos in this category should favor:

- `schemas/` for dataset, prompt, or evaluation contracts
- `examples/` for safe fixtures and sample payloads
- `scripts/` for validators, converters, and benchmark runners
- `data/` when the repo intentionally versions governed assets

Avoid mixing a runnable service boundary into this category unless the repo's primary job is still the asset or eval layer.

## How Codex should help organize repos here

When reviewing a repo for this category:

1. Read the repo name, top-level README, deployment or runtime boundary, and main source tree.
2. Confirm the repo's primary job.
3. Check whether the prefix and metadata match the category.
4. If the repo appears misplaced, recommend the target category and the reason.
5. If a rename helps, propose one prefix-based name.
6. Preserve history and stability; do not recommend unnecessary churn.

## Skills and local instructions

- use repo-level `AGENTS.md` for durable instructions that should apply every time
- use deeper nested `AGENTS.md` files only when a subdirectory needs more specific rules
- put reusable skills under `.agents/skills/`
- use script-backed skills when repeatable operational workflows need code, references, or assets

## Suggested output format for organization requests

Return:

1. `Recommended category`
2. `Why`
3. `Suggested name`
4. `Suggested metadata`
5. `Move recommendation`
