---
title: "Labs and Prototypes"
path: "90-labs-prototypes/README.md"
---
# Labs and Prototypes

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose
Experiments, prototypes, proofs of concept, R&D spikes, and short-lived exploratory repos.

## Typical repository examples
- `exp-rag-lab`
- `exp-ui-lab`
- `exp-agent-prototypes`

## What belongs here
- Repositories whose **primary job** matches this category.
- Repositories with naming prefixes that naturally align to this bucket.
- Repositories that share ownership, evaluation style, and lifecycle expectations typical of this category.

## What does not belong here
- Stable production services
- Official shared libraries
- Finalized standards/specification repos

## Classification rules
- Put a repo here if its README, deploy target, and most important runtime code match this category.
- Keep supporting assets inside the repo if they support the main job.
- Split a repo only when there is a real boundary such as deployment, ownership, lifecycle, or release cadence.

## Move signals
- The repo is exploratory, experimental, or pre-product
- Repo name starts with exp- or proto-
- The team expects learning, iteration, or disposal rather than long-term stability

## Recommended prefixes
- `exp-`
- `proto-`

## Suggested topics / metadata
- `domain:labs`
- `category:90-labs-prototypes`
- `lifecycle:production|incubation|experimental|archived`
- `agentic:yes|no`
- `runtime:python|node|none|mixed`

## Notes for Codex
Use this category when suggesting where a repository should live. When uncertain, compare the repo's primary job against adjacent categories and prefer the closest stable fit.
