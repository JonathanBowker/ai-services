---
title: "Computer Vision Services"
path: "40-computer-vision-services/README.md"
---
# Computer Vision Services

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose
OCR, layout analysis, image processing, embeddings, object detection, and other vision-first services and workflows.

## Typical repository examples
- `svc-image-processing`
- `svc-computer-vision`
- `svc-ocr-and-layout`
- `wf-image-ingestion`
- `eval-vision`

## What belongs here
- Repositories whose **primary job** matches this category.
- Repositories with naming prefixes that naturally align to this bucket.
- Repositories that share ownership, evaluation style, and lifecycle expectations typical of this category.

## What does not belong here
- Primarily text-first NLP repos
- Generic shared ML utilities
- Specs and benchmark definitions better placed elsewhere

## Classification rules
- Put a repo here if its README, deploy target, and most important runtime code match this category.
- Keep supporting assets inside the repo if they support the main job.
- Split a repo only when there is a real boundary such as deployment, ownership, lifecycle, or release cadence.

## Move signals
- Primary inputs are images, scanned documents, or visual layouts
- The repo performs OCR, layout detection, image transforms, or vision embeddings
- Repo name starts with svc-, wf-, or eval-

## Recommended prefixes
- `svc-`
- `wf-`
- `eval-`

## Suggested topics / metadata
- `domain:vision`
- `category:40-computer-vision-services`
- `lifecycle:production|incubation|experimental|archived`
- `agentic:yes|no`
- `runtime:python|node|none|mixed`

## Notes for Codex
Use this category when suggesting where a repository should live. When uncertain, compare the repo's primary job against adjacent categories and prefer the closest stable fit.
