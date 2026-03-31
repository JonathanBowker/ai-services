---
title: "Standards and Specs"
path: "00-standards-and-specs/README.md"
---
# Standards and Specs

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose
Standards, schemas, conventions, templates, governance docs, and reference specifications.

## Typical repository examples
- `spec-prompt-dsl`
- `spec-agent-contracts`
- `spec-data-schemas`
- `template-agent-service`

## What belongs here
- Repositories whose **primary job** matches this category.
- Repositories with naming prefixes that naturally align to this bucket.
- Repositories that share ownership, evaluation style, and lifecycle expectations typical of this category.

## What does not belong here
- Production services
- Runtime orchestration code
- Dataset-heavy repos unless the dataset itself is a standard reference set

## Classification rules
- Put a repo here if its README, deploy target, and most important runtime code match this category.
- Keep supporting assets inside the repo if they support the main job.
- Split a repo only when there is a real boundary such as deployment, ownership, lifecycle, or release cadence.

## Move signals
- Repo name starts with spec- or template-
- Primary output is documentation, schema, convention, contract, or starter template
- No independent deployment target

## Recommended prefixes
- `spec-`
- `template-`

## Suggested topics / metadata
- `domain:standards`
- `category:00-standards-and-specs`
- `lifecycle:production|incubation|experimental|archived`
- `agentic:yes|no`
- `runtime:python|node|none|mixed`

## Notes for Codex
Use this category when suggesting where a repository should live. When uncertain, compare the repo's primary job against adjacent categories and prefer the closest stable fit.
