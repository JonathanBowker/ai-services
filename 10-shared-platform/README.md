---
title: "Shared Platform"
path: "10-shared-platform/README.md"
---
# Shared Platform

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose
Reusable shared libraries, SDKs, runtimes, utilities, observability, auth, and cross-cutting platform code.

## Typical repository examples
- `lib-core-utils`
- `lib-agent-runtime`
- `lib-workflow-engine`
- `lib-skill-registry`
- `lib-observability`

## What belongs here
- Repositories whose **primary job** matches this category.
- Repositories with naming prefixes that naturally align to this bucket.
- Repositories that share ownership, evaluation style, and lifecycle expectations typical of this category.

## What does not belong here
- Single customer-facing product repos
- One-off scripts with no reuse value
- Project-specific code that only one service uses

## Classification rules
- Put a repo here if its README, deploy target, and most important runtime code match this category.
- Keep supporting assets inside the repo if they support the main job.
- Split a repo only when there is a real boundary such as deployment, ownership, lifecycle, or release cadence.

## Move signals
- Repo name starts with lib- or sdk-
- Code is intended for reuse across multiple repos or services
- No single customer-facing product boundary

## Recommended prefixes
- `lib-`
- `sdk-`

## Suggested topics / metadata
- `domain:shared`
- `category:10-shared-platform`
- `lifecycle:production|incubation|experimental|archived`
- `agentic:yes|no`
- `runtime:python|node|none|mixed`

## Notes for Codex
Use this category when suggesting where a repository should live. When uncertain, compare the repo's primary job against adjacent categories and prefer the closest stable fit.
