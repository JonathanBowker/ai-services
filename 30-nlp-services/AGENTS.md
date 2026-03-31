---
title: "AGENTS.md"
path: "30-nlp-services/AGENTS.md"
---
# AGENTS.md

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This file governs repositories classified under `30-nlp-services`.

Use it to keep classification, naming, and local repo expectations consistent for NLP-service and text-processing repos in this category.

## Scope

This file applies to everything under `30-nlp-services/` unless a more specific nested `AGENTS.md` overrides or extends local behavior.

The workspace root [`AGENTS.md`](/Users/jbb/AI-Services/AGENTS.md) still provides the master repo layout, agent hierarchy rules, logging defaults, and cross-workspace governance expectations.

## Category definition

Text processing, parsing, extraction, normalization, classification, ingestion, and NLP evaluation repos.

## Classification cues

A repo belongs here when most of these are true:

- the primary inputs and outputs are text or document text
- the main runtime code performs parsing, extraction, classification, or normalization
- the repo name starts with `svc-`, `wf-`, or `eval-`

## When not to use this category

- computer-vision repos whose main input is images
- research-planning repos
- shared generic libraries better placed under shared-platform

## Naming guidance

- prefer stable prefixes that reflect the repo's primary job
- use `svc-` for deployed NLP services
- use `wf-` for governed text-processing workflows
- use `eval-` for NLP evaluation harnesses

## Category-level repo guidance

Typical repos in this category should favor:

- `service/` for implemented extraction, parsing, or classification logic
- `schemas/` for text payload, manifest, and evaluation contracts
- `examples/` for canonical inputs and outputs
- `runs/` when workflows generate staged outputs, logs, or checkpoints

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
