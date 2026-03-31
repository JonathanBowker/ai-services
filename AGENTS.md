---
title: "AGENTS.md"
path: "AGENTS.md"
---
# AGENTS.md

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose
This repository or directory defines the canonical taxonomy for organizing development repositories.

Use this file to help classify repositories, suggest better placement, and keep naming and metadata consistent.

## Core rule
Classify a repo by its **primary job**.

Do not reclassify a repo just because it contains secondary assets such as docs, prompts, scripts, tests, or sample data.

## Allowed top-level categories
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

## What Codex should do
When asked to organize, rename, or relocate repositories:

1. Inspect the repo name, README, deployment boundary, runtime code, workflows, and ownership signals.
2. Determine the repo's primary job.
3. Match it to the closest category.
4. If the current placement looks wrong, propose the smallest sensible change.
5. Prefer consistency over novelty.
6. Do not create new categories unless the existing taxonomy clearly fails.

## What Codex should not do
- Do not move a repo just because it has prompts, docs, or scripts.
- Do not split a repo unless there is a real boundary such as deployment, ownership, lifecycle, or release cadence.
- Do not create one repo per tiny tool, prompt, or parser.
- Do not rename repos casually; prefer stable names.

## Move signals
A repo likely belongs in a different category when most of these are true:

- its prefix conflicts with its current category
- its README describes a different primary job than its current bucket
- its deployment or runtime boundary differs from nearby repos
- ownership and release cadence align with another category
- most commits and files fit another category better

## Skills guidance
Use `AGENTS.md` for durable repo instructions and `.agents/skills/` for reusable repeatable workflows. Script-backed skills may include `SKILL.md`, scripts, references, and assets.

## Master repo layout
Use this as the workspace-level default repo skeleton unless a more specific local `AGENTS.md` narrows it.

Preferred structure:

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

Notes:

- this is the master preferred shape, not a requirement that every repo use every folder
- `README.md`, `AGENTS.md`, `.gitignore`, and a dependency manifest are expected by default for runnable repos
- use only the folders that match the repo's primary job and runtime needs
- if a repo diverges from this shape, document the reason clearly in its local `README.md` or `AGENTS.md`

## Repository governance defaults
When creating, importing, or substantially restructuring a repo anywhere in this workspace, apply these defaults unless a more specific nested `AGENTS.md` overrides them:

- every Markdown file should include YAML front matter describing the document at minimum with `title` and `path`
- every Python or shell entrypoint script should include a top-level docstring or header comment describing purpose, inputs, outputs, side effects, and expected runtime context
- file-level headers should include an Advanced Analytica copyright notice where the repo or file is owned by Advanced Analytica
- every meaningful workflow or multi-stage script should include checkpoints, resumability or progress markers where practical, and a clear logging path or logging strategy
- every new repo should include a root `README.md` and root `AGENTS.md`
- every new repo should include a `docs/` folder, even if it initially contains only a minimal documentation index or structure note
- every new repo should document its expected repo tree either in the `README.md` or in a dedicated structure document under `docs/`
- every new repo should include the local-environment defaults needed for safe execution such as `.gitignore`, `.env.example`, and dependency manifests where relevant
- when a repo uses external AI or model providers, keep model selection configurable rather than hard-coding it as the only option
- when a repo boundary, workflow, or runtime contract changes, update the `README.md` so a human can understand the current behavior without reading the code first

Copyright default:

- for a newly created file, use the current year in the notice
- for an existing file that already has a copyright year, preserve it and extend it to a range when the file is updated in a later year
- do not collapse an existing year range back to a single year
- preferred format for Advanced Analytica-owned files is:
  `© YYYY Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.`
- when updating a file across years, use:
  `© YYYY-YYYY Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.`

## Documentation defaults
Prefer documentation that makes the repository understandable to both agents and humans.

Minimum expectations for a newly created or heavily revised repo:

- `README.md` explains purpose, category fit, expected layout, how to run it, and current status
- `AGENTS.md` explains operating rules, structure, quality requirements, and local conventions
- `README.md` should include an explicit repo or folder tree when the structure is non-trivial
- `AGENTS.md` should include or reference the governed repo tree when structure materially affects behavior
- document and script headers include the Advanced Analytica copyright notice with the correct single year or year range when applicable
- runtime directories, generated artifacts, and input directories are clearly distinguished
- if the repo contains workflows, the main workflow stages and outputs are documented

Repository tree default:

- every new repo should display its expected folder tree in `README.md`, or in `README.md` plus a linked structure document under `docs/`
- when structure is operationally important, the tree should distinguish source code, inputs, generated outputs, tests, schemas, examples, and logs
- when a repo contains multiple runtime areas, document which directories are committed source, which are runtime inputs, and which are generated artifacts
- when the repo tree changes materially, update the displayed tree in the same change

## Canonical repo structure
Use one predictable repo shape across services unless there is a strong reason to diverge.

Preferred standard structure:

```text
repo-root/
  AGENTS.md
  README.md
  .gitignore
  .env.example
  pyproject.toml | requirements.txt

  docs/
  examples/
  tests/

  .agents/
    skills/

  schemas/
  scripts/
  config/

  service/
    api/
    core/
    models/
    adapters/
    prompts/
    agents/
    workflows/
    state/
    logging/

  data/
    inputs/
    fixtures/
    curated/
    scratch/

  runs/
    logs/
    checkpoints/
    outputs/
    manifests/
```

Required by default for most runnable repos:

- `README.md`
- `AGENTS.md`
- `docs/`
- `.gitignore`
- dependency manifest such as `pyproject.toml` or `requirements.txt`
- `scripts/` when the repo has runnable entrypoints
- `tests/` or an explicit statement of why tests are absent

Recommended when relevant:

- `.env.example`
- `docs/`
- `examples/`
- `schemas/`
- `config/`
- `service/`
- `data/`
- `runs/`
- `.agents/skills/`

## Directory semantics
Directory names should mean the same thing across repos.

Defaults:

- use `schemas/`, not `schema/`, for validation artifacts
- use `service/` for committed application or workflow code rather than mixing core logic into top-level runtime folders
- use `scripts/` for operator entrypoints, validators, importers, migrations, and helper commands, not as the primary home of business logic
- use `config/` for committed configuration defaults and static runtime settings
- use `data/inputs/` for non-generated runtime inputs when the repo intentionally manages them
- use `data/fixtures/` for small committed test fixtures
- use `data/curated/` for intentionally versioned examples or reference assets
- use `data/scratch/` only for disposable local working material and ignore it by default
- use `runs/outputs/` for generated output artifacts
- use `runs/checkpoints/` for resumability state and stage markers
- use `runs/logs/` for debug and runtime logging
- use `runs/manifests/` for run manifests, summaries, and status artifacts
- keep generated material out of committed source directories unless it is an intentional fixture or example

## Agent service structure defaults
Agent-service repos should share one service-internal layout even if some folders are unused.

Defaults:

- `service/agents/` holds agent roles, stage agents, or task-specialist components
- `service/workflows/` holds orchestration graphs, pipelines, or LangChain or LangGraph-style flows
- `service/prompts/` holds durable prompt contracts and prompt fragments
- `service/state/` holds checkpoint helpers, manifests, resumability logic, and state models
- `service/adapters/` holds integrations with model providers, storage, OCR, search, queues, or external systems
- `service/logging/` holds structured logging setup and shared logging helpers
- `service/core/` holds domain logic that should not depend directly on a particular orchestration framework
- `service/models/` holds typed data models, schemas mirrored into code, or domain entities
- `service/api/` is optional and should only exist when the repo exposes a callable service boundary such as HTTP, CLI, or worker entrypoints
- nested `AGENTS.md` files may narrow these defaults, but should not redefine the meaning of the directory names

## Agent hierarchy and role rules
Keep the distinction clear between governance agents, reusable skills, code-level agents, and runtime sub-agents.

Defaults:

- use root or nested `AGENTS.md` files for durable operating rules, role boundaries, and local conventions
- use `.agents/skills/` for reusable capabilities that should be shared across tasks or repos
- use `service/agents/` for application or workflow agents that are part of the implemented system
- treat spawned sub-agents as runtime roles by default, not as folders that must always exist on disk
- create a documented sub-agent role only when the role is stable, named, and repeatedly useful
- if a repo has a stable multi-agent topology, document it in the local `AGENTS.md`, `README.md`, or a dedicated document under `docs/`
- use `examples/agent-topologies/` only when canonical examples would help contributors understand handoffs, role boundaries, or stage ownership
- do not add placeholder topology examples with no operational value; examples should be concrete, minimal, and reusable

## Software quality defaults
Prefer boring, explicit software practices over implicit agent behavior.

Defaults to apply when feasible:

- add checkpoints or stage boundaries to long-running or multi-step processes
- emit logs or write a persistent log artifact for workflows that may fail mid-run
- validate input and output contracts
- keep generated artifacts out of version control unless they are intentionally curated examples
- update tests or add minimal tests when changing script contracts or workflow boundaries

## Logging defaults
Debugging should not depend on ad hoc print statements or guessing where runtime traces were written.

Defaults:

- repos with runnable workflows or services should use a predictable log location, preferably `runs/logs/`
- if per-run separation matters, prefer `runs/<run-id>/logs/` or a clearly documented equivalent
- logs should be disabled or quiet by default in normal operation, but easy to activate without code edits
- prefer environment-driven controls such as `LOG_LEVEL`, `LOG_TO_FILE`, `DEBUG`, or documented equivalents
- when file logging is enabled, document the filename pattern and retention expectation in `README.md` or repo-local `AGENTS.md`
- debugging logs should be safe to remove from version control and should normally be ignored by `.gitignore`
- if a workflow emits both console logs and file logs, document which is for operators and which is for debugging

## Model configuration defaults
Model-backed repos should make model choice explicit, documented, and easy to change without code edits.

Defaults:

- do not hard-code a single model name as the only supported runtime option when a repo depends on an external model provider
- prefer a documented resolution order of explicit CLI override where supported, then repo-specific env var or config, then a code fallback
- keep model-selection variable names context-specific to the repo rather than forcing one global naming scheme
- document the chosen model variables in `.env.example`, `README.md`, and repo-local `AGENTS.md`
- when different tasks in one repo use different models, use separate variables per responsibility such as tagging, extraction, analysis, or routing
- if a repo intentionally fixes a model for compatibility or evaluation reasons, document that decision explicitly in local repo docs

## Ownership and decision rights
When organizing or creating repos in this workspace, keep ownership legible.

Defaults:

- each repo should have one clear primary owner or owning team recorded in human-readable docs when known
- major decisions about repo placement, naming, lifecycle, or public interface should be treated as repo-level decisions, not hidden implementation details
- shared standards belong in workspace or category-level `AGENTS.md` files, while service-specific decisions belong in repo-local `AGENTS.md`
- if ownership is unclear, do not invent it; mark it as unknown or pending rather than implying certainty

## Change management
Structural and contract changes should be handled as explicit governance changes, not incidental edits.

Defaults:

- when changing a repo boundary, runtime contract, output directory, or workflow stage structure, update the relevant `README.md`, `AGENTS.md`, and any repo-tree documentation in the same change
- when renaming files, directories, or scripts, update references, front matter `path` values, and documented commands
- when changing script inputs or outputs, update examples, `.env.example`, tests, and generated-artifact guidance where relevant
- avoid silent breaking changes to paths, schemas, or workflow expectations
- if a breaking change is necessary, document it plainly in the repo docs

## Security and data handling
Treat secrets, customer data, and generated artifacts conservatively by default.

Defaults:

- never commit secrets, real API keys, tokens, passwords, or real `.env` files
- prefer `.env.example` for required variables and keep it synchronized with runtime expectations
- do not commit customer data, personal data, raw evidence, or proprietary generated outputs unless the repo explicitly exists to version those assets
- distinguish clearly between source inputs, generated outputs, curated fixtures, and examples
- if sample data is committed, prefer redacted, synthetic, or deliberately public-safe examples
- when a workflow handles regulated, customer, or potentially sensitive data, document the handling expectations in the repo docs or local `AGENTS.md`

## Compatibility defaults
Repos should be runnable by others without reverse-engineering the environment.

Defaults:

- document the expected runtime language and major dependency assumptions
- document OS or tool dependencies when they matter materially, such as ExifTool, OCR binaries, or external CLIs
- when a repo depends on a specific Python generation or language feature, declare that in repo documentation or dependency manifests
- prefer compatibility with the repo's documented runtime over convenience shortcuts that only work on one machine

## Testing and release minimums
Every repo should have a minimum verification story that matches its maturity.

Defaults:

- new or imported repos should have at least a smoke test, contract test, or syntax check if they contain runnable scripts
- repos with meaningful workflow boundaries should verify the main path, not just helper functions
- when changing a workflow contract, update or add tests that exercise the changed contract
- if tests are intentionally absent, the `README.md` or `AGENTS.md` should make that clear
- do not call a repo production-ready unless its run path, docs, and verification story are aligned

## Compliance manifest defaults
Repos should preserve a lightweight record of the latest governance and verification pass.

Defaults:

- keep a canonical latest compliance manifest at `runs/manifests/compliance.latest.json` for runnable repos unless a more specific local contract documents a different path
- keep a root-level mirror copy at `compliance.latest.json` for instant human inspection
- also keep timestamped compliance snapshots such as `runs/manifests/compliance-YYYY-MM-DDTHH-MM-SSZ.json` when a meaningful compliance pass is recorded
- update the canonical latest manifest, the root mirror, and the snapshot history after a meaningful compliance pass, structural governance update, or verification sweep
- prefer machine-readable JSON for the canonical record; optional human summaries may live in `docs/` or `README.md`
- record at minimum: repo name, checked timestamp, performer, overall status, checks performed, exceptions or known gaps, and evidence such as commands or artifact paths
- keep the root mirror aligned with the canonical latest manifest, and keep the latest manifest aligned with the most recent snapshot so humans and tools can read current state quickly without losing audit history
- do not mark a repo fully compliant in the manifest if known gaps or unverified critical paths still exist
- if a repo is too early-stage to support a compliance manifest, document that explicitly in its local `AGENTS.md` or `README.md`

## Governance strength defaults
Prefer controlled repos over ambiguous ones.

Defaults:

- repo rules should tell a contributor what to create, where to put it, how to document it, and how to verify it
- operationally important structure should be visible in docs, not inferred from directory listings
- long-running workflows should define checkpoints, logs, inputs, outputs, and recovery expectations
- scripts should state what they read, what they write, and what assumptions they make about the working directory
- service repos should make it easy for a human reviewer to understand the current shape of the system without opening every file
- if governance is weak or ambiguous, strengthen the repo contract rather than relying on tribal knowledge

## Generated artifacts and examples
Generated outputs need explicit governance so repos do not drift into data dumps.

Defaults:

- generated artifacts should be ignored by default unless they are intentionally curated examples, fixtures, or golden outputs
- curated examples should live in clearly named directories such as `examples/`, `tests/fixtures/`, or documented sample-output paths
- if a repo keeps generated artifacts on purpose, document why they are versioned and how they differ from disposable runtime output

## Output format for organization work
When asked where a repo belongs, answer with:

1. `Recommended category`
2. `Why`
3. `Suggested repo name` (if needed)
4. `Suggested metadata` (topics / properties)
5. `Whether to move now or leave as-is`
