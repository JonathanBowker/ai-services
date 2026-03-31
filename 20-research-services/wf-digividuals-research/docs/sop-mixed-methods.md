---
title: "Mixed-Methods SOP"
path: "docs/sop-mixed-methods.md"
---
# Mixed-Methods SOP

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

Use this SOP for studies that combine interviews and survey data.

## Steps

1. Create the study scaffold.
   Run `python3 scripts/init-study.py <study-slug> --title "Study Title"`.

2. Complete `study.yaml`.
   Set the study title, market, locale, status, and study-level notes.

3. Complete `design/research-plan.yaml`.
   Define the audience, qual and quant scope, research goal, and methodological notes.

4. Complete `design/segmentation-analysis.yaml`.
   Define the segment logic before writing archetypes.

5. Complete `design/archetypes.yaml`.
   Define the target segments and expected coverage.

6. Complete `design/digividual-profiles.yaml`.
   Keep these synthetic and clearly bounded.

7. Complete `design/recruitment-criteria.yaml`.
   Define inclusion criteria, exclusion criteria, and quotas.

8. Complete `design/screener.md`.
   Write the interview recruitment screener.

9. Complete `design/interview-guide.md`.
   Write the interview guide.

10. Complete `design/survey-instrument.md`.
    Write the questionnaire and measurement notes.

11. Run `python3 scripts/validate-repo.py`.
    Confirm the study structure is intact before fieldwork begins.

12. Update `fieldwork/outreach-log.csv`.
    Track recruitment and contact outcomes.

13. Update `fieldwork/interview-schedule.csv`.
    Track scheduled interviews.

14. Store raw qualitative fieldwork evidence under `fieldwork/`.
    Use subfolders such as `transcripts/`, `notes/`, `recordings/`, and `screenshots/` as needed.

15. Update `fieldwork/respondent-data.csv`.
    Store respondent-level survey data or the canonical extracted version of it.

16. Complete `analysis/quotes.yaml`.
    Extract verbatim qualitative evidence.

17. Complete `analysis/coded-themes.yaml`.
    Code patterns from interview evidence.

18. Complete `analysis/extracted-profiles.yaml`.
    Capture participant-level qualitative extraction.

19. Complete `analysis/codebook.yaml`.
    Define variable names, labels, and coding assumptions for the survey.

20. Complete `analysis/statistical-summary.yaml`.
    Record sample details and topline metrics.

21. Complete `analysis/cross-tabs.yaml`.
    Record subgroup and segment cuts.

22. Complete `analysis/segment-comparisons.yaml`.
    Compare segments using both evidence streams without collapsing them into one source type.

23. Complete `analysis/insights.yaml`.
    Write supported synthesis with evidence refs across qual and quant where appropriate.

24. Complete `outputs/summary.yaml`.
    Draft the concise narrative summary.

25. Complete `outputs/data-summary.yaml`.
    Draft the quantitative topline source.

26. Complete `outputs/report.yaml`.
    Draft the full mixed-methods report.

27. Run `python3 scripts/render-report-bundle.py <study-slug>`.
    Generate `report.md`, `summary.md`, and `data-summary.md`.

28. Review the rendered Markdown outputs.

29. Run `python3 scripts/validate-repo.py`.

30. Run `python3 scripts/export-yaml-to-json.py <study-slug>` if export is needed.

## Rules

- Do not invent transcripts, quotes, respondents, or metrics.
- Keep qualitative evidence, quantitative evidence, analysis, and synthesis distinct.
- Do not treat digividuals or archetypes as participants or respondents.
- Use `notes` fields for ambiguity, reconstruction, and sample caveats.
