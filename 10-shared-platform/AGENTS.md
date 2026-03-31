---
title: "AGENTS.md"
path: "10-shared-platform/AGENTS.md"
---
# AGENTS.md

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This file governs repositories classified under `10-shared-platform`.

Use it to keep classification, naming, and local repo expectations consistent for shared platform repos in this category.

## Scope

This file applies to everything under `10-shared-platform/` unless a more specific nested `AGENTS.md` overrides or extends local behavior.

The workspace root [`AGENTS.md`](/Users/jbb/AI-Services/AGENTS.md) still provides the master repo layout, agent hierarchy rules, logging defaults, and cross-workspace governance expectations.

## Category definition

Reusable shared libraries, SDKs, runtimes, utilities, observability, auth, and cross-cutting platform code.

## Classification cues

A repo belongs here when most of these are true:

- the repo name starts with `lib-` or `sdk-`
- the code is intended for reuse across multiple repos or services
- there is no single customer-facing product boundary

## When not to use this category

- single customer-facing product repos
- one-off scripts with no reuse value
- project-specific code that only one service uses

## Naming guidance

- prefer stable prefixes that reflect the repo's primary job
- use `lib-` for shared implementation libraries
- use `sdk-` for consumer-facing integration packages

## Category-level repo guidance

Typical repos in this category should favor:

- `service/` only when the repo exposes a true shared runtime boundary
- `schemas/` and `examples/` when public contracts or payloads matter
- `tests/` and `scripts/` because reuse without verification quickly drifts

Avoid mixing one-off customer workflows into a shared platform repo.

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
