---
title: "Virtual Photographer"
path: "README.md"
---
# Virtual Photographer

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

`svc-virtual-photographer` is a computer-vision-adjacent creative generation service for turning a shoot brief into a coordinated suite of image-generation prompts and optionally generated shoot assets.

Its primary job is to orchestrate a virtual shoot using named specialist roles:

- `Orchestrator`
- `Storyboard Artist`
- `Shot Designer`
- `Prompt Builder`
- `Image Director`

The service is designed to mirror the downstream asset record shape used in [`svc-image-metadata-builder`](/Users/jbb/AI-Services/40-computer-vision-services/svc-image-metadata-builder), so generated shoots can be packaged into a familiar batch export contract.

## Why this repo lives in `40-computer-vision-services`

This repository belongs in `40-computer-vision-services` because its primary job is visual asset planning and image generation. The subagent workflow is important, but the system boundary is a vision-first creative shoot pipeline rather than a generic agent runtime.

## Workflow model

The first implementation works in five stages:

1. ingest and validate a JSON or YAML shoot brief
2. build a storyboard from the brief
3. convert storyboard panels into a shot plan
4. build OpenAI image prompts for each shot
5. optionally generate images and package the batch export

## Service layout

```text
svc-virtual-photographer/
  AGENTS.md
  README.md
  compliance.latest.json
  .env.example
  .gitignore
  requirements.txt
  .agents/
    skills/
  docs/
    README.md
    implementation-flow.md
  examples/
    briefs/
      sample_editorial_shoot.yaml
  config/
    defaults.json
  schemas/
    shoot-brief.schema.json
  scripts/
    run_virtual_photographer.py
  service/
    adapters/
    core/
    logging/
    models/
    prompts/
    state/
    workflows/
  runs/
    checkpoints/
    logs/
    manifests/
    outputs/
  tests/
```

## Current capabilities

The current implementation includes:

- a validated shoot brief contract
- deterministic storyboard, shot-plan, and prompt-building roles
- an optional OpenAI image generation adapter
- batch export packaging shaped to mirror the PixLex metadata JSON structure
- a sample editorial shoot brief
- repo tests and compliance manifests

## Typical commands

Dry run the planning pipeline without paying for image generation:

```bash
python3 scripts/run_virtual_photographer.py --brief examples/briefs/sample_editorial_shoot.yaml --run-id sample-virtual-shoot
```

Generate images with OpenAI when credentials are present:

```bash
python3 scripts/run_virtual_photographer.py --brief examples/briefs/sample_editorial_shoot.yaml --run-id sample-virtual-shoot --generate-images
```

Default model configuration:

- `OPENAI_IMAGE_MODEL=gpt-image-1.5`
- `OPENAI_IMAGE_SIZE=auto_per_shot`
- `OPENAI_IMAGE_QUALITY=high`

Per-shot size behavior:

- portrait and tighter editorial shots default to `1024x1536`
- wide or environmental shots default to `1536x1024`
- `OPENAI_IMAGE_SIZE` can still be set to a fixed explicit size when you want to override the automatic shot-based sizing

Run tests:

```bash
python3 -m unittest discover -s tests -v
```

## Compliance manifests

The current governance state is tracked in:

- `compliance.latest.json`
- `runs/manifests/compliance.latest.json`
- `runs/manifests/compliance-YYYY-MM-DDTHH-MM-SSZ.json`

## Suggested metadata

- `layer:svc`
- `domain:vision`
- `category:40-computer-vision-services`
- `agentic:yes`
- `runtime:python`
- `lifecycle:incubation`
