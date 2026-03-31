---
title: "Infrastructure"
path: "80-infrastructure/README.md"
---
# Infrastructure

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose
Cloud, Kubernetes, CI/CD, monitoring, secrets/config, environment bootstrap, and platform operations.

## Typical repository examples
- `infra-cloud`
- `infra-kubernetes`
- `infra-ci-cd`
- `infra-monitoring`

## What belongs here
- Repositories whose **primary job** matches this category.
- Repositories with naming prefixes that naturally align to this bucket.
- Repositories that share ownership, evaluation style, and lifecycle expectations typical of this category.

## What does not belong here
- Business-domain service repos
- Shared application libraries
- Long-lived documentation/specs that are not infra-specific

## Classification rules
- Put a repo here if its README, deploy target, and most important runtime code match this category.
- Keep supporting assets inside the repo if they support the main job.
- Split a repo only when there is a real boundary such as deployment, ownership, lifecycle, or release cadence.

## Move signals
- Primary job is deployment, environment management, CI/CD, or operations
- Repo name starts with infra-
- The repo owns platform or runtime environment concerns rather than business-domain logic

## Recommended prefixes
- `infra-`

## Suggested topics / metadata
- `domain:infra`
- `category:80-infrastructure`
- `lifecycle:production|incubation|experimental|archived`
- `agentic:yes|no`
- `runtime:python|node|none|mixed`

## Notes for Codex
Use this category when suggesting where a repository should live. When uncertain, compare the repo's primary job against adjacent categories and prefer the closest stable fit.
