---
title: "Research Methodology Notes"
path: "docs/methodology.md"
---
# Research Methodology Notes

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Layer Boundaries

Keep these layers separate in every study:

1. Design
2. Fieldwork evidence
3. Analysis
4. Outputs

Design artefacts such as archetypes and digividuals are working constructs. They are not primary evidence.

## Evidence Handling

- Preserve raw transcripts under `fieldwork/transcripts/`.
- Preserve screenshots, recordings, and notes under `fieldwork/`.
- Preserve respondent-level quantitative evidence under `fieldwork/respondent-data.csv`.
- Never overwrite raw evidence during analysis.
- Keep external reports and benchmarks distinct from primary fieldwork evidence.

## Grounded Research Discipline

- Use `analysis/secondary-source-register.yaml` to document external sources before using them.
- Use `analysis/secondary-source-extracts.yaml` to capture grounded claims from those sources.
- Use `analysis/grounding-map.yaml` to track which assumptions and artefacts are grounded, inferred, or unsupported.
- Do not treat ACFE, ACCA, or other external reports as direct evidence of your own users or customers.
- Use secondary sources to constrain hypotheses and design decisions, not to fabricate primary evidence.

## Quant And Qual Discipline

- Use `design/interview-guide.md` and `design/screener.md` for qualitative design.
- Use `design/survey-instrument.md` for quantitative instrument design.
- Use `analysis/coded-themes.yaml` and `analysis/quotes.yaml` for qualitative analysis.
- Use `analysis/codebook.yaml`, `analysis/statistical-summary.yaml`, and `analysis/cross-tabs.yaml` for quantitative analysis.
- Do not turn survey summaries into individual-level evidence they do not contain.
- Do not treat synthetic digividuals as survey respondents or interview participants.

## Synthesis Discipline

- Use `quotes.yaml` for verbatim evidence.
- Use `coded-themes.yaml` for analytical coding.
- Use `statistical-summary.yaml` for descriptive quantitative outputs.
- Use `cross-tabs.yaml` for structured segment or variable comparisons from quantitative evidence.
- Use `insights.yaml` for supported synthesis.
- Note uncertainty explicitly in `notes` fields.
