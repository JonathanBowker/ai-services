---
title: "AGENTS.md"
path: "40-computer-vision-services/AGENTS.md"
---
# AGENTS.md

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This file governs repositories classified under `40-computer-vision-services`.

Use it to keep classification, naming, and local repo expectations consistent for vision-first services and workflows in this category.

## Scope

This file applies to everything under `40-computer-vision-services/` unless a more specific nested `AGENTS.md` overrides or extends local behavior.

The workspace root [`AGENTS.md`](/Users/jbb/AI-Services/AGENTS.md) still provides the master repo layout, agent hierarchy rules, logging defaults, and cross-workspace governance expectations.

## Category definition

OCR, layout analysis, image processing, embeddings, object detection, and other vision-first services and workflows.

## Classification cues

A repo belongs here when most of these are true:

- the primary inputs are images, scanned documents, or visual layouts
- the repo performs OCR, layout detection, image transforms, or vision embeddings
- the repo name starts with `svc-`, `wf-`, or `eval-`

## When not to use this category

- primarily text-first NLP repos
- generic shared ML utilities
- specs and benchmark definitions better placed elsewhere

## Naming guidance

- prefer stable prefixes that reflect the repo's primary job
- use `svc-` for deployed vision services
- use `wf-` for governed vision workflows
- use `eval-` for vision evaluation harnesses

## Category-level repo guidance

Typical repos in this category should favor:

- `service/` for OCR, metadata extraction, image understanding, or analysis logic
- `schemas/` for structured image metadata, manifests, and evaluation contracts
- `examples/` for safe sample inputs and expected outputs
- `runs/` when workflows emit checkpoints, logs, or packaged outputs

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
