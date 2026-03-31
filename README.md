---
title: "AI Services Taxonomy"
path: "README.md"
---
# Dev Repos Taxonomy

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

This package contains a portable taxonomy for organizing GitHub repositories by their **primary job**.

Use these folders as **logical categories**, not as a claim that GitHub natively supports folders of repositories. In practice, represent these categories using:

- repository naming conventions
- repository topics
- custom properties
- saved views
- an organization README or directory repository

## Top-level categories

- `00-standards-and-specs`
- `10-shared-platform`
- `20-research-services`
- `30-nlp-services`
- `40-computer-vision-services`
- `50-operating-model-services`
- `60-agent-services`
- `70-data-model-and-evals`
- `80-infrastructure`
- `90-labs-prototypes`

## Naming convention

Use a prefix-based naming scheme:

- `spec-` = standards, schemas, conventions
- `template-` = starter repos
- `lib-` = shared libraries
- `sdk-` = client packages
- `svc-` = deployable services
- `wf-` = workflows and pipelines
- `data-` = datasets and annotations
- `model-` = prompts, configs, benchmarks
- `eval-` = evaluation harnesses and assets
- `infra-` = infrastructure and operations
- `exp-` = experiments and labs
- `proto-` = prototypes

## Classification rule

Classify each repository by its **primary job**, not by everything it happens to contain.

A service repo may include docs, prompts, tests, or scripts. That does not make it a spec repo, prompt repo, or workflow repo unless those are its main purpose.

## Suggested GitHub metadata

For each repo, set consistent metadata such as:

- `layer` = spec | template | lib | sdk | svc | wf | data | model | eval | infra | exp | proto
- `domain` = standards | shared | research | nlp | vision | operating-models | agents | data | infra | labs
- `lifecycle` = production | incubation | experimental | archived
- `agentic` = yes | no
- `runtime` = python | node | none | mixed

## Preferred repo layout

The workspace-level default repo shape is:

```text
/AGENTS.md
/README.md
/.gitignore
/.env.example
/docs/
/.agents/
  /skills/
/examples/
/config/
/schemas/
/scripts/
/service/
/data/
/runs/
  /checkpoints/
  /logs/
  /manifests/
  /outputs/
/tests/
```

Use this as the master default, then narrow it locally. Not every repo needs every folder, but the folder meanings should stay consistent across the workspace.

## How to use these templates

1. Treat each folder in this package as a category guide.
2. Copy the relevant `README.md` and/or `AGENTS.md` into a directory repo, standards repo, or service repo.
3. Keep repo-level `AGENTS.md` practical and close to the code it governs.
4. Add more specific `AGENTS.md` files deeper in a repo when a subdirectory needs local rules.

## Codex notes

OpenAI recommends using `AGENTS.md` for durable project guidance and keeping it practical. Codex can use repo-level guidance and more specific nested `AGENTS.md` files closer to the current working directory. OpenAI also recommends using skills for richer reusable workflows; repository skills are discovered from `.agents/skills` directories along the path from the current working directory up to the repository root.
