---
title: "Working With Codex"
path: "docs/working-with-codex.md"
---
# Working With Codex

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

Use Codex in this repository as a research operations partner, not only as a coding tool.

Codex can help:

- create a new study in the correct canonical structure
- generate and refine research design artefacts
- keep design, evidence, analysis, and outputs separate
- update structured YAML and Markdown files consistently
- run validation, rendering, and export scripts
- maintain continuity across a research programme

## How Codex Works In This Repo

Codex reads the repository instructions, templates, scripts, and existing study artefacts before making changes. It should work within the study-centric structure under `studies/<study-slug>/` and follow the canonical file names defined for this repository.

This means Codex should not behave like a general chat assistant that invents its own structure. It should use the repo as an operating system: create work in the right place, preserve the distinction between design and evidence, and leave behind validated artefacts that another human or agent can pick up without guessing.

## Recommended Human Workflow

1. Ask Codex to create a new study.
2. Review the proposed study slug, title, and scope.
3. Follow Codex's instructions to complete or refine the design files.
4. Use Codex to update fieldwork, analysis, and outputs as evidence becomes available.
5. Ask Codex to run the relevant validation and rendering scripts before considering the work complete.

## Good Prompts For Humans

- "Create a new study for UK first-time landlords exploring tax confidence."
- "Refine the segmentation analysis for this study and keep archetypes separate."
- "Draft digividual profiles from the existing design files and mark uncertainty clearly."
- "Analyse the transcripts in `fieldwork/transcripts/` and update quotes, coded themes, and insights without changing the raw files."
- "Render the report bundle and validate the repo."

## Core Instruction For Humans

For a new piece of work, ask Codex to create a new study, then follow Codex's instructions.

Use Codex as the operating capacity for the research programme: not just to write code, but to structure work, maintain consistency, and move studies from design through evidence, analysis, and outputs.

## Guardrails

- Do not ask Codex to invent participant evidence, quotes, or transcripts.
- Do not ask Codex to collapse archetypes, digividuals, and participants into the same thing.
- Do not bypass the canonical study structure with ad hoc files when a template already exists.
- Do ask Codex to note uncertainty explicitly where content is inferred, partial, or reconstructed.
