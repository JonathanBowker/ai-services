---
title: "AGENTS.md"
path: "00-standards-and-specs/AGENTS.md"
---
# AGENTS.md

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This file governs repositories classified under `00-standards-and-specs`.

Use it to keep classification, naming, and local repo expectations consistent for standards, schema, and template repos in this category.

## Scope

This file applies to everything under `00-standards-and-specs/` unless a more specific nested `AGENTS.md` overrides or extends local behavior.

The workspace root [`AGENTS.md`](/Users/jbb/AI-Services/AGENTS.md) still provides the master repo layout, agent hierarchy rules, logging defaults, and cross-workspace governance expectations.

## Category definition

Standards, schemas, conventions, templates, governance docs, and reference specifications.

## Classification cues

A repo belongs here when most of these are true:

- the repo name starts with `spec-` or `template-`
- the primary output is a schema, convention, template, contract, or governance artefact
- there is no independent deployed service boundary

## When not to use this category

- production services
- runtime orchestration code
- dataset-heavy repos unless the dataset itself is the standard reference asset

## Naming guidance

- prefer stable prefixes that reflect the repo's primary job
- use `spec-` for standards, schemas, and contracts
- use `template-` for starter repositories and governed boilerplates

## Category-level repo guidance

Typical repos in this category should favor:

- `docs/` for narrative specifications and governance material
- `schemas/` for machine-readable contracts
- `examples/` for canonical examples and sample payloads
- `scripts/` only when validation, packaging, or generation helpers are genuinely needed

Avoid introducing `service/` or `runs/` unless the repo truly contains runnable tooling that needs them.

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
