---
title: "Agent Services"
path: "60-agent-services/README.md"
---
# Agent Services

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose
Agent orchestration, gateways, memory, evaluation, delivery workflows, and multi-agent runtime services.

## Typical repository examples
- `svc-agent-orchestrator`
- `svc-agent-gateway`
- `svc-agent-memory`
- `svc-agent-evals`
- `wf-agent-delivery`

## What belongs here
- Repositories whose **primary job** matches this category.
- Repositories with naming prefixes that naturally align to this bucket.
- Repositories that share ownership, evaluation style, and lifecycle expectations typical of this category.

## What does not belong here
- Shared generic libraries better placed in shared-platform
- Pure prompt/spec repos
- Single task scripts without service or workflow boundaries

## Classification rules
- Put a repo here if its README, deploy target, and most important runtime code match this category.
- Keep supporting assets inside the repo if they support the main job.
- Split a repo only when there is a real boundary such as deployment, ownership, lifecycle, or release cadence.

## Move signals
- Primary purpose is to run, route, coordinate, or evaluate agents
- Repo name starts with svc-, wf-, or eval-
- The repo has a runtime or workflow boundary for agent behavior

## Recommended prefixes
- `svc-`
- `wf-`
- `eval-`

## Suggested topics / metadata
- `domain:agents`
- `category:60-agent-services`
- `lifecycle:production|incubation|experimental|archived`
- `agentic:yes|no`
- `runtime:python|node|none|mixed`

## Notes for Codex
Use this category when suggesting where a repository should live. When uncertain, compare the repo's primary job against adjacent categories and prefer the closest stable fit.
