---
title: "Source Grounding Workflow"
path: "docs/source-grounding-workflow.md"
---
# Source Grounding Workflow

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

Use this workflow when a study should be grounded in credible external research such as ACFE,
ACCA, public datasets, industry reports, or official benchmarks.

The goal is not to turn secondary research into fake primary evidence. The goal is to:

- document what external sources say
- constrain synthetic modeling and design decisions
- separate source claims from interpretation
- track which study artefacts are grounded versus inferred

## Files

Use these study files:

- `analysis/secondary-source-register.yaml`
- `analysis/secondary-source-extracts.yaml`
- `analysis/grounding-map.yaml`

## Operating Rules

1. Register the source before using it.
2. Record what the source actually covers, including method and sample where available.
3. Extract claims in your own words unless a short compliant quote is necessary.
4. Do not overextend a macro report into a company-specific truth claim.
5. Mark whether each study artefact is grounded, partially grounded, inferred, or unsupported.
6. Use direct fieldwork when a decision depends on company-specific demand, pricing, or purchase behavior.

## Step By Step

1. Add the source to `analysis/secondary-source-register.yaml`.
2. Extract the useful claims into `analysis/secondary-source-extracts.yaml`.
3. Map each important study assumption or artefact in `analysis/grounding-map.yaml`.
4. Revise archetypes, digividuals, instruments, and outputs based on what is actually supported.
5. Keep unsupported assumptions explicit instead of hiding them inside polished language.

## Example Use

For an ACFE or ACCA report:

- register the report and its publication date
- record the methodology and audience
- extract claims about fraud patterns, professional behaviors, governance risks, or skill gaps
- map which of your study segments, messages, or assumptions those claims can support
- leave any company-specific conversion or product assumptions as `inferred` until tested directly

## Grounding Statuses

Suggested values for `grounding_status`:

- `grounded`
- `partially-grounded`
- `inferred`
- `unsupported`

## Confidence Values

Suggested values for `confidence`:

- `high`
- `medium`
- `low`

## What This Workflow Does Not Do

- It does not create primary evidence.
- It does not justify fabricated quotes or respondent claims.
- It does not replace direct interviews, surveys, or behavioral data when those are needed.
