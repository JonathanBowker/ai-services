---
title: "Research Services"
path: "20-research-services/README.md"
---
# Research Services

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose
Research APIs, research agents, evidence gathering services, and research pipeline repos.

## Typical repository examples
- `svc-research-agent`
- `svc-research-api`
- `wf-research-pipelines`
- `eval-research`

## What belongs here
- Repositories whose **primary job** matches this category.
- Repositories with naming prefixes that naturally align to this bucket.
- Repositories that share ownership, evaluation style, and lifecycle expectations typical of this category.

## What does not belong here
- Generic NLP repos with no research workflow
- Shared platform code
- Pure documentation/spec repos

## Classification rules
- Put a repo here if its README, deploy target, and most important runtime code match this category.
- Keep supporting assets inside the repo if they support the main job.
- Split a repo only when there is a real boundary such as deployment, ownership, lifecycle, or release cadence.

## Move signals
- Primary purpose is research, retrieval, evidence gathering, or research delivery
- Repo name starts with svc-, wf-, or eval-
- The repo likely serves analysts, research workflows, or evidence-backed outputs

## Recommended prefixes
- `svc-`
- `wf-`
- `eval-`

## Suggested topics / metadata
- `domain:research`
- `category:20-research-services`
- `lifecycle:production|incubation|experimental|archived`
- `agentic:yes|no`
- `runtime:python|node|none|mixed`

## Notes for Codex
Use this category when suggesting where a repository should live. When uncertain, compare the repo's primary job against adjacent categories and prefer the closest stable fit.
