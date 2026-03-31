---
title: "NLP Services"
path: "30-nlp-services/README.md"
---
# NLP Services

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose
Text processing, parsing, extraction, normalization, classification, ingestion, and NLP evaluation repos.

## Typical repository examples
- `svc-nlp-processing`
- `svc-document-parser`
- `svc-entity-extraction`
- `wf-ingestion-pipeline`
- `eval-nlp`

## What belongs here
- Repositories whose **primary job** matches this category.
- Repositories with naming prefixes that naturally align to this bucket.
- Repositories that share ownership, evaluation style, and lifecycle expectations typical of this category.

## What does not belong here
- Computer vision repos whose main input is images
- Research planning repos
- Shared generic libraries better placed under shared-platform

## Classification rules
- Put a repo here if its README, deploy target, and most important runtime code match this category.
- Keep supporting assets inside the repo if they support the main job.
- Split a repo only when there is a real boundary such as deployment, ownership, lifecycle, or release cadence.

## Move signals
- Primary inputs and outputs are text or document text
- Main runtime code performs parsing, extraction, classification, or normalization
- Repo name starts with svc-, wf-, or eval-

## Recommended prefixes
- `svc-`
- `wf-`
- `eval-`

## Suggested topics / metadata
- `domain:nlp`
- `category:30-nlp-services`
- `lifecycle:production|incubation|experimental|archived`
- `agentic:yes|no`
- `runtime:python|node|none|mixed`

## Notes for Codex
Use this category when suggesting where a repository should live. When uncertain, compare the repo's primary job against adjacent categories and prefer the closest stable fit.
