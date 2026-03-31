---
title: "AGENTS.md"
path: "80-infrastructure/AGENTS.md"
---
# AGENTS.md

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This file governs repositories classified under `80-infrastructure`.

Use it to keep classification, naming, and local repo expectations consistent for infrastructure and operations repos in this category.

## Scope

This file applies to everything under `80-infrastructure/` unless a more specific nested `AGENTS.md` overrides or extends local behavior.

The workspace root [`AGENTS.md`](/Users/jbb/AI-Services/AGENTS.md) still provides the master repo layout, agent hierarchy rules, logging defaults, and cross-workspace governance expectations.

## Category definition

Cloud, Kubernetes, CI/CD, monitoring, secrets or config management, environment bootstrap, and platform operations.

## Classification cues

A repo belongs here when most of these are true:

- the primary job is deployment, environment management, CI/CD, or operations
- the repo name starts with `infra-`
- the repo owns platform or runtime environment concerns rather than business-domain logic

## When not to use this category

- business-domain service repos
- shared application libraries
- long-lived documentation or standards repos that are not infra-specific

## Naming guidance

- prefer stable prefixes that reflect the repo's primary job
- use `infra-` for infrastructure and platform-operations repos

## Category-level repo guidance

Typical repos in this category should favor:

- `config/`, `scripts/`, and `docs/` for environment and operating procedures
- `examples/` for reference configs only when they are safe to commit
- `runs/` only when the repo intentionally emits governed runtime artefacts

Be especially strict about `.env`, secrets, credentials, and environment-specific files.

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
