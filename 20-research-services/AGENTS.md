---
title: "AGENTS.md"
path: "20-research-services/AGENTS.md"
---
# AGENTS.md

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This file governs repositories classified under `20-research-services`.

Use it to keep classification, naming, and local repo expectations consistent for research-service and research-workflow repos in this category.

## Scope

This file applies to everything under `20-research-services/` unless a more specific nested `AGENTS.md` overrides or extends local behavior.

The workspace root [`AGENTS.md`](/Users/jbb/AI-Services/AGENTS.md) still provides the master repo layout, agent hierarchy rules, logging defaults, and cross-workspace governance expectations.

## Category definition

Research APIs, research agents, evidence-gathering services, and research workflow repos.

## Classification cues

A repo belongs here when most of these are true:

- the primary purpose is research, retrieval, evidence gathering, or research delivery
- the repo name starts with `svc-`, `wf-`, or `eval-`
- the repo serves analysts, research workflows, or evidence-backed outputs

## When not to use this category

- generic NLP repos with no research workflow boundary
- shared platform code
- pure documentation or standards repos

## Naming guidance

- prefer stable prefixes that reflect the repo's primary job
- use `svc-` for deployed research services
- use `wf-` for governed research workflows and pipelines
- use `eval-` for research evaluation harnesses

## Category-level repo guidance

Typical repos in this category should favor:

- `docs/`, `examples/`, and `schemas/` for methodology and evidence contracts
- `service/` for runnable research services
- study or project-specific substructures only when clearly documented
- `runs/` when workflows emit logs, checkpoints, or generated outputs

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
