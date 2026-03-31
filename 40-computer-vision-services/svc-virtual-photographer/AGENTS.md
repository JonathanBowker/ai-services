---
title: "AGENTS.md"
path: "AGENTS.md"
---
# AGENTS.md

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This file is the repo-wide operating contract for `svc-virtual-photographer`.

Use it to keep the virtual-shoot workflow, role boundaries, prompt contracts, and output packaging consistent across contributors.

## Scope

This root file applies to the entire repository unless a more specific nested `AGENTS.md` overrides it.

The workspace root [`AGENTS.md`](/Users/jbb/AI-Services/AGENTS.md) still provides the master repo layout, logging defaults, model-configuration defaults, and compliance-manifest rules.

## Workflow role

This repository implements a virtual photographer service that turns a creative brief into a storyboarded shot list, prompt package, and optionally generated images.

It should contain:

- shoot-brief validation
- deterministic or model-backed specialist roles
- OpenAI image prompt packaging
- batch export JSON shaped for downstream image metadata workflows
- explicit checkpoints, logs, and manifests

It should not become:

- a generic prompt dump
- a general-purpose image metadata repo
- an ungoverned scratchpad for one-off prompt experiments

## Core roles

- `Orchestrator` manages run state and handoffs.
- `Storyboard Artist` turns the brief into scene panels.
- `Shot Designer` translates panels into concrete shots.
- `Prompt Builder` assembles OpenAI-ready prompts.
- `Image Director` optionally calls image generation and packages assets.

## Repo layout

Preferred structure:

```text
/AGENTS.md
/README.md
/compliance.latest.json
/.env.example
/.gitignore
/requirements.txt
/.agents/
  /skills/
/docs/
/examples/
/config/
/schemas/
/scripts/
/service/
/runs/
  /checkpoints/
  /logs/
  /manifests/
  /outputs/
/tests/
```

## Output contract

The canonical generated record shape should stay close to the PixLex batch export used in [`svc-image-metadata-builder`](/Users/jbb/AI-Services/40-computer-vision-services/svc-image-metadata-builder).

Each generated shot record should include:

- image identity and batch fields
- title and description fields
- keyword fields
- creative metadata such as lighting, distance, lens look, composition, and subject
- dimensions and orientation
- generation metadata such as model, prompt version, and timestamps

## Model configuration defaults

Keep model selection context-specific and configurable:

- `OPENAI_IMAGE_MODEL` with `gpt-image-1.5` as the default repo setting
- `OPENAI_IMAGE_SIZE`
- `OPENAI_IMAGE_QUALITY`

Repo default sizing should use shot-based maximum dimensions:

- portrait or tighter editorial shots use `1024x1536`
- wide or environmental shots use `1536x1024`
- `OPENAI_IMAGE_SIZE` may still be set to an explicit supported value when a repo run needs one fixed size

CLI flags may override config later, but repo defaults should stay documented in `.env.example`.

## Compliance manifest defaults

Keep:

- `compliance.latest.json` at repo root
- `runs/manifests/compliance.latest.json` as canonical latest
- timestamped snapshots under `runs/manifests/`

Update them after meaningful governance or verification passes.

## Final rule

Keep the repo portable, auditable, and explicitly staged. A contributor should be able to understand the brief contract, role boundaries, run flow, and output structure without reading every implementation file.
