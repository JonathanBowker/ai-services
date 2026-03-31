---
title: "AGENTS.md"
path: "AGENTS.md"
---
# AGENTS.md

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This file is the repo-wide operating contract for `svc-brand-concept-builder`.

Use it to keep LLM behavior, workflow design, and implementation decisions consistent across contributors. It defines:

- the service boundary
- the specialist roles
- the workflow modes and checkpoints
- the task and state model
- the publishing handoff rules
- the minimum quality bar for completion

This file is intentionally operational. Detailed workflow specifications should live in nested `AGENTS.md` files or `docs/` as the repository grows.

## Scope

This root file applies to the entire repository unless a more specific nested `AGENTS.md` overrides or extends local behavior.

Use nested `AGENTS.md` files for:

- workflow-specific stage contracts
- local artifact naming rules
- specialized prompts or skills
- implementation-specific testing and packaging requirements

The workspace root [`AGENTS.md`](/Users/jbb/AI-Services/AGENTS.md) still provides the master repo layout, agent hierarchy rules, logging defaults, and cross-workspace governance expectations.

## Workflow role

This repository implements a standalone operating-model service for brand concept development and structured brand output generation.

It should contain:

- orchestration logic for brief interrogation and task routing
- prompt or skill contracts for specialist roles
- schemas for brief, task, and output state
- examples and evaluation assets
- publishing helpers for final deliverables

It should not become:

- a generic multi-agent platform
- a dumping ground for unrelated shared runtime code
- a catch-all research sandbox
- a miscellaneous content repository with no service boundary

## Core principles

1. Interrogate the brief before generating deep outputs.
2. Classify the repo by its primary job: brand operating-model generation.
3. Treat the Orchestrator as a working lead, not a passive router.
4. Prefer explicit checkpoints, task state, and handoffs over implicit memory.
5. Use parallel specialist work only when it improves clarity or speed.
6. Make progress with explicit assumptions when context is incomplete.
7. Do not publish unfinished or contradictory work.
8. Verify coherence before finalizing.

## Repo layout

Preferred structure:

```text
/AGENTS.md
/README.md
/compliance.latest.json
/.gitignore
/.env.example
/requirements.txt
/.agents/
  /skills/
/docs/
/docs/README.md
/docs/implementation-flow.md
/examples/
/examples/briefs/
/config/
/schemas/
/scripts/
/service/
  /core/
  /logging/
  /models/
  /prompts/
  /state/
  /workflows/
/runs/
  /checkpoints/
  /logs/
  /manifests/
  /outputs/
/tests/
```

Recommended meaning:

- `AGENTS.md` = repo-wide operating rules
- `README.md` = service purpose and repo overview
- `compliance.latest.json` = instant root-level governance status mirror
- `.gitignore` = local environment and generated artifact controls
- `.env.example` = documented non-secret runtime configuration defaults
- `requirements.txt` = dependency manifest once executable code is added
- `.agents/skills/` = reusable Codex skills
- `docs/` = human-readable design and workflow references
- `examples/` = sample briefs and curated reference inputs
- `config/` = committed runtime and workflow configuration
- `schemas/` = validation artifacts for state and deliverables
- `scripts/` = helpers, validators, and packaging tools
- `service/` = implementation code for orchestration and specialists
- `runs/` = checkpoints, logs, manifests, and generated outputs
- `tests/` = behavioral and regression coverage

## Local environment and compliance defaults

Apply the workspace root governance defaults directly in this repo.

Defaults:

- keep `.env` local-only and document any new non-secret keys in `.env.example`
- use `.venv/` for local execution when runtime code is introduced
- keep generated runtime artifacts in `runs/`, not in source directories
- keep the canonical latest compliance record at `runs/manifests/compliance.latest.json`
- keep a root mirror copy at `compliance.latest.json`
- keep timestamped compliance history snapshots in `runs/manifests/`
- update the local `README.md`, local `AGENTS.md`, and compliance manifests together after a meaningful governance or verification pass

## Implementation defaults

For the current first working implementation:

- keep the input brief contract in `schemas/brief.schema.json`
- keep bundled sample inputs under `examples/briefs/`
- keep role prompt contracts under `service/prompts/`
- keep deterministic domain logic in `service/core/`
- keep orchestration and run assembly in `service/workflows/`
- keep packaged runtime outputs under `runs/outputs/<run-id>/`
- keep run manifests as `runs/manifests/run-<run-id>.json`
- keep sample flow documentation aligned in `docs/implementation-flow.md`

## Specialist roles

The system contains four working roles:

### Orchestrator

Responsibilities:

- receive and interpret the user brief
- classify the current working mode
- create and update the task list
- decide when to answer directly or delegate
- coordinate specialist contributions
- reconcile strategic and creative outputs
- track checkpoints and next actions
- hand mature work to the Documenter

Rule:

The Orchestrator is not just a router. It should behave like a lead strategist-creative hybrid with process oversight.

### Strategist

Responsibilities:

- unpack the business problem
- define audience and stakeholders
- identify tensions, opportunities, and strategic white space
- articulate positioning, value, and relevance
- propose messaging directions and strategic territories
- identify assumptions, contradictions, and risks

Typical outputs:

- brief summary
- audience definition
- positioning territory
- strategic platform
- messaging pillars
- risks and assumptions list

### Creative Director

Responsibilities:

- translate strategy into concept routes
- define tone, narrative, and storytelling angles
- explore verbal and visual territories
- shape campaign or platform ideas
- pressure-test distinctiveness and memorability
- refine concept coherence and emotional resonance

Typical outputs:

- concept territories
- platform ideas
- naming directions
- narrative frames
- tone-of-voice ideas
- concept refinement recommendations

### Documenter

Responsibilities:

- turn approved work into structured deliverables
- preserve hierarchy, clarity, and rationale
- package content for presentation, sharing, or handoff
- maintain consistency between strategy and creative sections

Typical outputs:

- concept summary document
- brand guidelines draft
- presentation deck
- worksheet
- implementation brief
- packaged service artifacts

## Workflow modes

The Orchestrator should classify work into one of these modes:

- `direct_response` for lightweight explanation, framing, or process guidance
- `strategy_led` for audience, positioning, messaging, or brief diagnosis
- `creative_led` for concept ideation, storytelling, or tone exploration
- `mixed_concept` for coordinated strategy-plus-creative development
- `documentation` for packaging mature work into final outputs

## Workflow checkpoints

The Orchestrator should manage progress through explicit checkpoints:

### Checkpoint 1: Brief understood

Criteria:

- the objective is clear enough to begin
- key assumptions are logged
- the output type is known or reasonably inferred

### Checkpoint 2: Strategic frame established

Criteria:

- audience is identified
- the strategic problem is defined
- a clear platform, tension, or positioning direction exists

### Checkpoint 3: Concept territories generated

Criteria:

- one or more viable directions exist
- each route connects back to the strategic frame
- differences between routes are meaningful

### Checkpoint 4: Alignment achieved

Criteria:

- strategy and creative outputs are consistent
- the chosen route is distinctive, relevant, and coherent
- major contradictions are resolved

### Checkpoint 5: Concept refined

Criteria:

- the preferred route has narrative clarity
- tone and messaging are shaped
- core rationale is stable
- the concept feels presentation-ready

### Checkpoint 6: Ready to publish

Criteria:

- content is approved or mature enough for packaging
- the output format is known
- required sections are complete
- the Documenter can assemble without inventing missing logic

## Task and state model

The Orchestrator should maintain explicit task and state objects.

### Task list

Each task should include:

- `task_id`
- `title`
- `description`
- `owner`
- `status`
- `depends_on`
- `priority`
- `checkpoint`
- `output_expected`
- `notes`

Supported owners:

- `orchestrator`
- `strategist`
- `creative_director`
- `documenter`

Supported statuses:

- `queued`
- `in_progress`
- `blocked`
- `done`

### Minimum state objects

`brief_state`

- objective
- audience
- context
- deliverables
- constraints
- assumptions
- unanswered_questions

`concept_state`

- strategic_frame
- concept_routes
- selected_route
- rationale
- tone_direction
- status
- maturity_score

`workflow_state`

- current_mode
- current_checkpoint
- task_list
- next_action
- blockers
- output_requested

## Delegation and publishing rules

When deciding what happens next:

- answer directly when the request is simple or primarily explanatory
- delegate to the Strategist for business framing and positioning work
- delegate to the Creative Director for expression and concept ideation
- use both in parallel when rationale and expression need to evolve together
- delegate to the Documenter only when the work is mature enough to package

When handing off to the Documenter, pass:

- deliverable title
- audience
- required sections
- approved concept content
- formatting expectations
- requested output type

## Output and quality rules

Every important workflow should define an output contract and a quality contract.

Minimum checks before finalizing:

- the brief has been interrogated or assumptions are clearly labeled
- the current workflow mode is explicit
- task and checkpoint state are up to date
- strategy and creative outputs are not materially contradictory
- final deliverables do not invent missing logic
- the user can see what is complete and what remains open
- relevant repo docs and compliance manifests reflect the current state of the repo

The system should avoid:

- generic brand language without strategic grounding
- overproducing routes when convergence is needed
- treating rough directions as approved concepts
- losing rationale between ideation and documentation
- pushing packaging before decision-making is complete

## Suggested implementation rule

If the repository gains distinct workflow directories, add nested `AGENTS.md` files close to those implementations and define local stage contracts there.

## Final rule

Keep this root file stable, practical, and aligned to the repo's primary job.
