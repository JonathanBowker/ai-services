---
title: "Data, Model, and Evals"
path: "70-data-model-and-evals/README.md"
---
# Data, Model, and Evals

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose
Datasets, annotations, prompts, configs, benchmarks, and evaluation assets that support services and workflows.

## Typical repository examples
- `data-evals`
- `data-gold-annotations`
- `model-prompts`
- `model-configs`
- `model-benchmarks`

## What belongs here
- Repositories whose **primary job** matches this category.
- Repositories with naming prefixes that naturally align to this bucket.
- Repositories that share ownership, evaluation style, and lifecycle expectations typical of this category.

## What does not belong here
- User-facing production services
- Infrastructure and deployment repos
- Shared runtime libraries

## Classification rules
- Put a repo here if its README, deploy target, and most important runtime code match this category.
- Keep supporting assets inside the repo if they support the main job.
- Split a repo only when there is a real boundary such as deployment, ownership, lifecycle, or release cadence.

## Move signals
- Primary contents are datasets, prompts, configs, annotations, or benchmark assets
- Repo name starts with data-, model-, or eval-
- The repo is consumed by services rather than acting as the service itself

## Recommended prefixes
- `data-`
- `model-`
- `eval-`

## Suggested topics / metadata
- `domain:data`
- `category:70-data-model-and-evals`
- `lifecycle:production|incubation|experimental|archived`
- `agentic:yes|no`
- `runtime:python|node|none|mixed`

## Notes for Codex
Use this category when suggesting where a repository should live. When uncertain, compare the repo's primary job against adjacent categories and prefer the closest stable fit.
