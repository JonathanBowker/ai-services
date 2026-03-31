---
title: "Operating Model Services"
path: "50-operating-model-services/README.md"
---
# Operating Model Services

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose
Services and workflows for generating, structuring, or evaluating operating models, governance models, and related business logic.

## Typical repository examples
- `svc-operating-models`
- `svc-operating-model-agent`
- `wf-operating-model-generation`
- `eval-operating-models`

## What belongs here
- Repositories whose **primary job** matches this category.
- Repositories with naming prefixes that naturally align to this bucket.
- Repositories that share ownership, evaluation style, and lifecycle expectations typical of this category.

## What does not belong here
- Low-level shared platform repos
- General research or NLP repos with no operating-model purpose
- Temporary experiments that are not yet productized

## Classification rules
- Put a repo here if its README, deploy target, and most important runtime code match this category.
- Keep supporting assets inside the repo if they support the main job.
- Split a repo only when there is a real boundary such as deployment, ownership, lifecycle, or release cadence.

## Move signals
- Primary purpose is to generate, structure, evaluate, or deliver operating models
- Repo name starts with svc-, wf-, or eval-
- The repo contains business-logic-heavy workflows aligned to operating-model outputs

## Recommended prefixes
- `svc-`
- `wf-`
- `eval-`

## Suggested topics / metadata
- `domain:operating-models`
- `category:50-operating-model-services`
- `lifecycle:production|incubation|experimental|archived`
- `agentic:yes|no`
- `runtime:python|node|none|mixed`

## Notes for Codex
Use this category when suggesting where a repository should live. When uncertain, compare the repo's primary job against adjacent categories and prefer the closest stable fit.
