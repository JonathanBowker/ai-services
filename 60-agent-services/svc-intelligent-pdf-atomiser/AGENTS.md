---
title: "AGENTS.md"
path: "AGENTS.md"
---
# AGENTS.md

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This file is the repo-wide operating contract for agentic workflows in this repository.

Use it to keep LLM behavior consistent across contributors, runtimes, and workflow implementations. It defines:

- how workflows should be structured
- how prompts, skills, tools, and scripts should be used
- how agents and sub-agents should be organized
- how intermediate state should be managed
- when prompt-only workflows are enough
- when Python orchestration should be added
- what quality checks must pass before work is treated as done

This file is intentionally operational. Detailed specifications should live in workflow-local `AGENTS.md` files or in `docs/`.

## Scope

This root file applies to the entire repository unless a more specific nested `AGENTS.md` overrides or extends local behavior.

Use nested `AGENTS.md` files for:

- workflow-specific stage contracts
- service-specific repo rules
- local naming or artifact conventions
- specialized tooling and schemas

## Core principles

1. Treat prompts as contracts, not loose instructions.
2. Separate intent, process, skills, tools, state, and quality.
3. Prefer explicit over implicit.
4. Use agents only when they add clarity.
5. Use skills for reuse.
6. Use Python orchestration when determinism matters.
7. Track state explicitly in multi-stage workflows.
8. Do not finalize without verification.
9. Keep human-facing docs aligned with the current repo behavior.

## Repo layout

Preferred structure:

```text
/AGENTS.md
/docs/
  prompt-dsl-codebook.md
/.agents/
  /skills/
/examples/
/config/
/schemas/
/scripts/
/service/
/runs/
  /checkpoints/
  /logs/
  /manifests/
  /outputs/
/tests/
```

Recommended meaning:

- `AGENTS.md` = repo-wide operating rules
- `docs/` = human-readable reference material
- `.agents/skills/` = reusable Codex skills
- `examples/` = canonical workflow specs
- `config/` = committed runtime and integration settings
- `schemas/` = validation artifacts
- `scripts/` = validators, compilers, orchestrators, helpers
- `service/` = concrete service code, agents, orchestration, adapters, and state helpers
- `runs/` = runtime checkpoints, logs, manifests, and generated outputs
- `tests/` = verification and fixtures

## Documentation defaults

Every durable Markdown document created in this repo should include YAML front matter at the top.

Minimum front matter:

```yaml
---
title: "Document Title"
path: "relative/path.md"
---
```

Defaults:

- apply front matter to `README.md`, `AGENTS.md`, workflow docs, prompt specs, and operational guides
- keep the `path` value aligned to the repo-relative path
- update front matter when files are renamed or moved
- when a repo structure or workflow contract changes, update the relevant `README.md` and human-facing docs in the same change
- when the file is owned by Advanced Analytica, include a copyright notice in the file header or front matter-adjacent header block where appropriate
- for a newly created file, use the current year
- for an updated file, preserve the original year and extend it to a range if the current year is later
- preferred format is:
  `© YYYY Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.`
- for multi-year maintenance use:
  `© YYYY-YYYY Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.`
- `README.md` should include an explicit repo tree when the structure is non-trivial
- if structure is operationally important, `AGENTS.md` should also include or reference the governed tree

## Script documentation defaults

Every script entrypoint should explain itself at the file level.

Defaults:

- Python scripts should have a top-level docstring describing purpose, inputs, outputs, side effects, and expected working directory or runtime assumptions
- shell scripts should have an equivalent header comment block
- if a script is a stage in a larger workflow, the header should state which stage it belongs to and what artifacts it reads and writes
- if a script depends on environment variables, document them in the header and in `.env.example` or README guidance
- where the repo is owned by Advanced Analytica, script headers should include the copyright notice with the correct single year or maintained year range

## Repo scaffolding defaults

When this repo is used to scaffold or create another repo, do not stop at code alone.

By default, create or update:

- root `README.md`
- root `AGENTS.md`
- `.gitignore`
- `.env.example` when runtime configuration is needed
- dependency manifest such as `requirements.txt`, `pyproject.toml`, or equivalent
- a documented repo tree in `README.md` or `docs/`
- tests or an explicit statement of the current verification story

Every newly created repo should be understandable to a human without reading the implementation first.

## Workflow design rules

Every important workflow should define:

- a clear task
- explicit process steps
- named outputs
- completion criteria
- verification criteria

Minimal valid operational spec:

```text
PROMPT
TASK
RULES
PROCESS
OUTPUT
QUALITY
```

Preferred operational spec:

```text
PROMPT
PERSONALITY
STYLE
INPUT
TASK
CONTEXT
REFERENCES
RULES
SKILLS
AGENTS
PROCESS
STATE
TOOLS
OUTPUT
QUALITY
```

## Skills

Skills are reusable capabilities and must be declared once, then assigned explicitly.

Supported skill kinds:

- `prompt`
- `script`
- `tool`

Rules:

- define shared skills at the root skill registry
- do not duplicate skill definitions across workflows unless they are genuinely local
- script skills must declare runtime, entrypoint, input, output, and side effects
- tool skills must describe what external capability they wrap
- agents reference skills; they do not redefine them

Preferred location for shared skills:

```text
/.agents/skills/
```

## Agents and sub-agents

Use multiple agents only when the workflow has genuinely different roles, such as:

- retrieval
- extraction
- analysis
- validation
- writing
- packaging

Rules:

- do not create sub-agents just to mirror a checklist
- use explicit handoffs between agents
- identify the final owner of completion in multi-agent workflows
- keep agent responsibilities narrow and legible

## State and artifacts

For multi-stage workflows, state must be explicit.

Rules:

- name intermediate artifacts clearly
- store them predictably
- declare read/write flow where practical
- do not rely on hidden model memory for workflow-critical state
- prefer JSON manifests and structured files over ad hoc text blobs

State should distinguish:

- run state
- session state
- artifact outputs

## Checkpoints and logging

Long-running, multi-stage, or failure-prone workflows should expose checkpoints and logs by default.

Rules:

- break important workflows into named checkpoints or stages
- persist checkpoint state when resumability or recovery matters
- write logs to a predictable path for non-trivial workflows
- default log location should be `runs/logs/` unless a more specific workflow-local path is documented
- when per-run isolation matters, prefer `runs/<run-id>/logs/`
- logging should be activatable without code edits, preferably through environment variables such as `LOG_LEVEL`, `LOG_TO_FILE`, or `DEBUG`
- debugging logs should be easy to turn on during development and easy to quiet down once the workflow is stable
- ensure logs are useful for both debugging and auditability
- document where logs live and what they are for
- document whether logs are console-only, file-based, or both
- ensure debug logs and transient log files are ignored by version control unless intentionally curated as fixtures
- when a workflow can partially succeed, make partial completion visible in manifests or logs rather than hiding it

## Tool and script rules

Use tools or scripts when they materially improve correctness, completeness, grounding, or determinism.

Prefer Python orchestration when the workflow needs:

- enforced stage order
- validation
- retries
- branching
- file parsing
- file generation
- resumability
- structured state transitions
- packaging
- external side effects

Do not rely on prompt-only orchestration when failure to enforce the workflow would materially reduce accuracy or auditability.

## Output and quality rules

Every important workflow should define an output contract and a quality contract.

Outputs should define:

- format
- expected sections or files
- exclusions
- strictness requirements

Quality should define:

- completeness requirements
- verification checks
- missing-context behavior
- safety requirements where relevant

Minimum checks before finalizing:

- requirements satisfied
- output format correct
- key claims grounded
- missing items explicitly marked
- workflow completed rather than stopped early
- relevant docs updated to match the new behavior
- displayed repo tree updated if structure changed materially

## Validation checklist

Before committing a meaningful workflow change, check:

- required blocks are present
- task is outcome-oriented
- process is explicit
- output requirements are clear
- completion is defined
- verification is defined
- agents only use declared skills
- script skills declare runtime and entrypoint
- Markdown docs include front matter
- script entrypoints include file-level docstrings or header comments
- Advanced Analytica-owned file headers include the required copyright notice with the correct single year or year range
- state flow is explicit when stages hand off artifacts
- checkpoints and logs are present when the workflow complexity warrants them
- Python orchestration is used when determinism is required
- `README.md` still explains the current repo tree and workflow behavior
- repo tree is visible in docs when structure is important to operation

## Nested workflow rule

If a workflow or service has stage-specific behavior, add a nested `AGENTS.md` inside its service directory.

In a repo that contains one agent service rooted at `./service/`, the nested contract may live at:

```text
/service/AGENTS.md
```

In a repo that contains multiple workflow areas, prefer one nested file per service or workflow, for example:

```text
/service/brand_graph/AGENTS.md
```

The nested file should define:

- local workflow purpose
- stage contracts
- artifact naming
- manifests
- failure handling
- workflow-specific tests
- packaging expectations

## Final rule

Keep this root file portable and stable.

It should help a contributor or coding agent understand:

- how this repo expects workflows to be structured
- when to use skills, tools, state, and scripts
- when Python is required
- what quality bar must be met

Put workflow-specific detail in nested `AGENTS.md` files.
