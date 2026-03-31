---
title: "Repository Structure"
path: "docs/repository-structure.md"
---
# Repository Structure

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

Each study should live under `studies/<study-slug>/` and include:

- `study.yaml`
- `design/`
- `fieldwork/`
- `analysis/`
- `outputs/`
- `logs/`

Use canonical file names from `AGENTS.md`. Avoid near-duplicates and ad hoc notes when a structured file exists.

## Dual-Mode Study Artefacts

The base template now scaffolds both qualitative and quantitative assets.

Qualitative examples:

- `design/interview-guide.md`
- `analysis/quotes.yaml`
- `analysis/coded-themes.yaml`

Quantitative examples:

- `design/survey-instrument.md`
- `fieldwork/respondent-data.csv`
- `analysis/codebook.yaml`
- `analysis/statistical-summary.yaml`
- `analysis/cross-tabs.yaml`

Grounding examples:

- `analysis/secondary-source-register.yaml`
- `analysis/secondary-source-extracts.yaml`
- `analysis/grounding-map.yaml`

Use only the artefacts relevant to the study, but keep the structure intact so future agents do not have to invent it.

## Structured Reports

Reports should now use:

- `outputs/report.yaml` as the canonical structured report
- `outputs/summary.yaml` as the canonical structured summary
- `outputs/data-summary.yaml` as the canonical structured quantitative summary
- `outputs/report.md`, `outputs/summary.md`, and `outputs/data-summary.md` as rendered human-readable versions

This keeps reporting consistent across studies and makes export or automation easier.
