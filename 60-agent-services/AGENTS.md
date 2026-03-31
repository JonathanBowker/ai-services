---
title: "AGENTS.md"
path: "60-agent-services/AGENTS.md"
---
# AGENTS.md

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This file governs repositories classified under `60-agent-services`.

Use it to keep classification, naming, and local repo expectations consistent for agent-runtime, orchestration, and multi-agent service repos in this category.

## Scope

This file applies to everything under `60-agent-services/` unless a more specific nested `AGENTS.md` overrides or extends local behavior.

The workspace root [`AGENTS.md`](/Users/jbb/AI-Services/AGENTS.md) still provides the master repo layout, agent hierarchy rules, logging defaults, and cross-workspace governance expectations.

## Category definition

Agent orchestration, gateways, memory, evaluation, delivery workflows, and multi-agent runtime services.

## Classification cues

A repo belongs here when most of these are true:

- the primary purpose is to run, route, coordinate, or evaluate agents
- the repo name starts with `svc-`, `wf-`, or `eval-`
- the repo has a runtime or workflow boundary for agent behavior

## When not to use this category

- shared generic libraries better placed in shared-platform
- pure prompt or standards repos
- single-task scripts without service or workflow boundaries

## Naming guidance

- prefer stable prefixes that reflect the repo's primary job
- use `svc-` for deployed agent services
- use `wf-` for governed multi-stage agent workflows
- use `eval-` for agent evaluation repos

## Category-level repo guidance

Typical repos in this category should favor:

- `service/agents/`, `service/workflows/`, and `service/state/` for implemented agent systems
- `.agents/skills/` for reusable Codex skills and repeatable workflows
- `schemas/` for manifests, state, and output contracts
- `runs/` for checkpoints, logs, manifests, and generated outputs
- `examples/agent-topologies/` only when stable role topologies need concrete examples

Document stable role boundaries in local `AGENTS.md` files rather than creating placeholder folders for every possible runtime sub-agent.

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
