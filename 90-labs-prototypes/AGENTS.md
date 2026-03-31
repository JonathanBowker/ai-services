---
title: "AGENTS.md"
path: "90-labs-prototypes/AGENTS.md"
---
# AGENTS.md

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This file governs repositories classified under `90-labs-prototypes`.

Use it to keep classification, naming, and local repo expectations consistent for experiments, proofs of concept, and exploratory repos in this category.

## Scope

This file applies to everything under `90-labs-prototypes/` unless a more specific nested `AGENTS.md` overrides or extends local behavior.

The workspace root [`AGENTS.md`](/Users/jbb/AI-Services/AGENTS.md) still provides the master repo layout, agent hierarchy rules, logging defaults, and cross-workspace governance expectations.

## Category definition

Experiments, prototypes, proofs of concept, R&D spikes, and short-lived exploratory repos.

## Classification cues

A repo belongs here when most of these are true:

- the repo is exploratory, experimental, or pre-product
- the repo name starts with `exp-` or `proto-`
- the team expects learning, iteration, or disposal rather than long-term stability

## When not to use this category

- stable production services
- official shared libraries
- finalized standards or specification repos

## Naming guidance

- prefer stable prefixes that reflect the repo's primary job
- use `exp-` for experiments
- use `proto-` for prototypes and proofs of concept

## Category-level repo guidance

Typical repos in this category may be lighter weight, but should still:

- document their purpose and current status clearly
- keep examples, scripts, and outputs distinguishable
- use `runs/` if they emit checkpoints, logs, or generated artefacts
- graduate out of this category once a stable service, platform, or standards boundary appears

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
