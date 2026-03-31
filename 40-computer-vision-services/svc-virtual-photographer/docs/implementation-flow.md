---
title: "Implementation Flow"
path: "docs/implementation-flow.md"
---
# Implementation Flow

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

Describe the first working run path for `svc-virtual-photographer`.

## Flow

1. load a JSON or YAML shoot brief
2. build storyboard panels
3. build a shot plan
4. build prompt payloads
5. optionally generate OpenAI images
6. package outputs as a PixLex-like batch export JSON

## Key outputs

- `runs/checkpoints/<run-id>/storyboard.json`
- `runs/checkpoints/<run-id>/shot_plan.json`
- `runs/checkpoints/<run-id>/prompt_package.json`
- `runs/outputs/<run-id>/batch_exports/batch_001_metadata.json`
- `runs/outputs/<run-id>/shoot_package.md`
- `runs/manifests/run-<run-id>.json`

