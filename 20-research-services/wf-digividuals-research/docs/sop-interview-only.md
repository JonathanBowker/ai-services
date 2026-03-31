---
title: "Interview-Only SOP"
path: "docs/sop-interview-only.md"
---
# Interview-Only SOP

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

Use this SOP for studies that rely only on qualitative interview fieldwork.

## Steps

1. Create the study scaffold.
   Run `python3 scripts/init-study.py <study-slug> --title "Study Title"`.

2. Complete `study.yaml`.
   Set the study title, market, locale, status, and study-level notes.

3. Complete `design/research-plan.yaml`.
   Define the audience, interview count, research goal, and methodological notes.

4. Complete `design/segmentation-analysis.yaml`.
   Define the segment logic before writing archetypes.

5. Complete `design/archetypes.yaml`.
   Define the interview target segments and required interview counts.

6. Complete `design/digividual-profiles.yaml`.
   Keep these synthetic and note uncertainty explicitly.

7. Complete `design/recruitment-criteria.yaml`.
   Define inclusion criteria, exclusion criteria, and quotas.

8. Complete `design/screener.md`.
   Write the recruitment screener.

9. Complete `design/interview-guide.md`.
   Write the interview flow and topic guide.

10. Run `python3 scripts/validate-repo.py`.
    Confirm the study structure is intact before fieldwork begins.

11. Update `fieldwork/outreach-log.csv`.
    Track outreach and recruitment status.

12. Update `fieldwork/interview-schedule.csv`.
    Track confirmed interview slots.

13. Store raw fieldwork evidence under `fieldwork/`.
    Use subfolders such as `transcripts/`, `notes/`, `recordings/`, and `screenshots/` as needed.

14. Complete `analysis/quotes.yaml`.
    Extract verbatim evidence from transcripts or notes.

15. Complete `analysis/coded-themes.yaml`.
    Code recurring patterns, behaviors, and attitudes.

16. Complete `analysis/extracted-profiles.yaml`.
    Capture participant-level structured extraction from actual evidence.

17. Complete `analysis/segment-comparisons.yaml`.
    Compare the target segments using actual interview evidence.

18. Complete `analysis/insights.yaml`.
    Write supported synthesis linked back to evidence refs.

19. Complete `outputs/summary.yaml`.
    Draft the concise narrative summary.

20. Complete `outputs/report.yaml`.
    Draft the full structured report.

21. Leave `outputs/data-summary.yaml` with explicit notes if no quantitative data exists.
    Do not invent quantitative results.

22. Run `python3 scripts/render-report-bundle.py <study-slug>`.
    Generate `report.md`, `summary.md`, and `data-summary.md`.

23. Review the rendered Markdown outputs.

24. Run `python3 scripts/validate-repo.py`.

25. Run `python3 scripts/export-yaml-to-json.py <study-slug>` if export is needed.

## Rules

- Do not fabricate transcripts, quotes, dates, or participant evidence.
- Keep archetypes and digividuals separate from actual participants.
- Use `notes` fields wherever interpretation is uncertain or reconstructed.
- Preserve raw fieldwork artefacts without overwriting them.
