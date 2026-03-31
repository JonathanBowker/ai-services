---
title: "AGENTS.md"
path: "50-operating-model-services/AGENTS.md"
---
# AGENTS.md

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This file governs repositories classified under `50-operating-model-services`.

Use it to keep classification, naming, and local repo expectations consistent for operating-model services and workflows in this category.

## Scope

This file applies to everything under `50-operating-model-services/` unless a more specific nested `AGENTS.md` overrides or extends local behavior.

The workspace root [`AGENTS.md`](/Users/jbb/AI-Services/AGENTS.md) still provides the master repo layout, agent hierarchy rules, logging defaults, and cross-workspace governance expectations.

## Category definition

Services and workflows for generating, structuring, or evaluating operating models, governance models, and related business logic.

## Classification cues

A repo belongs here when most of these are true:

- the primary purpose is to generate, structure, evaluate, or deliver operating-model outputs
- the repo name starts with `svc-`, `wf-`, or `eval-`
- the repo contains business-logic-heavy workflows aligned to operating-model outcomes

## When not to use this category

- low-level shared platform repos
- general research or NLP repos with no operating-model purpose
- temporary experiments that are not yet productized

## Naming guidance

- prefer stable prefixes that reflect the repo's primary job
- use `svc-` for deployed operating-model services
- use `wf-` for governed operating-model workflows
- use `eval-` for operating-model evaluation repos

## Category-level repo guidance

Typical repos in this category should favor:

- `service/` for implemented operating-model logic and agent orchestration
- `schemas/` for state, deliverable, and governance contracts
- `examples/` for sample briefs, outputs, and evaluation fixtures
- `runs/` when workflows generate checkpoints, manifests, logs, or packaged outputs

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
