---
title: "Survey-Only SOP"
path: "docs/sop-survey-only.md"
---
# Survey-Only SOP

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

Use this SOP for studies that rely only on quantitative survey fieldwork.

## Steps

1. Create the study scaffold.
   Run `python3 scripts/init-study.py <study-slug> --title "Study Title"`.

2. Complete `study.yaml`.
   Set the study title, market, locale, status, and study-level notes.

3. Complete `design/research-plan.yaml`.
   Define the audience, sample target, research goal, and methodological notes.

4. Complete `design/segmentation-analysis.yaml`.
   Define the segment logic before writing archetypes.

5. Complete `design/archetypes.yaml`.
   Define the segment targets and expected respondent allocation where relevant.

6. Complete `design/digividual-profiles.yaml`.
   Keep these synthetic and clearly marked as design constructs.

7. Complete `design/recruitment-criteria.yaml`.
   Define inclusion criteria, exclusion criteria, and quotas.

8. Complete `design/survey-instrument.md`.
   Write the questionnaire, routing notes, and measurement logic.

9. Run `python3 scripts/validate-repo.py`.
   Confirm the study structure is intact before fieldwork begins.

10. Update `fieldwork/respondent-data.csv`.
    Store respondent-level survey data or the canonical extracted version of it.

11. Optionally update `fieldwork/outreach-log.csv` if recruitment is manually managed.

12. Complete `analysis/codebook.yaml`.
    Define variable names, labels, and coding assumptions.

13. Complete `analysis/statistical-summary.yaml`.
    Record topline metrics and sample notes.

14. Complete `analysis/cross-tabs.yaml`.
    Record structured cuts by segment or variable.

15. Complete `analysis/segment-comparisons.yaml`.
    Compare segments using quantitative evidence.

16. Complete `analysis/insights.yaml`.
    Write supported synthesis linked to the quantitative evidence base.

17. Leave `analysis/quotes.yaml`, `analysis/coded-themes.yaml`, and `analysis/extracted-profiles.yaml` with explicit notes if no qualitative evidence exists.
    Do not invent interview evidence.

18. Complete `outputs/data-summary.yaml`.
    Draft the quantitative topline source.

19. Complete `outputs/summary.yaml`.
    Draft the concise narrative summary.

20. Complete `outputs/report.yaml`.
    Draft the full structured report.

21. Run `python3 scripts/render-report-bundle.py <study-slug>`.
    Generate `report.md`, `summary.md`, and `data-summary.md`.

22. Review the rendered Markdown outputs.

23. Run `python3 scripts/validate-repo.py`.

24. Run `python3 scripts/export-yaml-to-json.py <study-slug>` if export is needed.

## Rules

- Do not invent respondents, metrics, or subgroup results.
- Keep design constructs separate from actual respondent evidence.
- Record weighting, sample caveats, and instability in `notes`.
- Preserve the respondent-level dataset without destructive rewriting.
