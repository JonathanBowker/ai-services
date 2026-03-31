---
title: "Implementation Flow"
path: "docs/implementation-flow.md"
---
# Implementation Flow

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

Describe the first working flow for `svc-brand-concept-builder`.

## Sample run

Use one of the bundled sample briefs:

```bash
python3 scripts/run_brand_concept_builder.py --brief examples/briefs/sample_brand_brief.json --run-id sample-brand-concept
python3 scripts/run_brand_concept_builder.py --brief examples/briefs/mdh_brand_brief.yaml --run-id mdh-brand-concept
```

## Output flow

The runner writes:

- checkpoints to `runs/checkpoints/<run-id>/`
- logs to `runs/logs/<run-id>/pipeline.log`
- the run manifest to `runs/manifests/run-<run-id>.json`
- the packaged output to `runs/outputs/<run-id>/concept_package.json`
- the packaged markdown to `runs/outputs/<run-id>/concept_package.md`

## Role contracts

The prompt contracts for each named role live in:

- `service/prompts/orchestrator.md`
- `service/prompts/strategist.md`
- `service/prompts/creative_director.md`
- `service/prompts/documenter.md`
