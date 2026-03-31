---
title: "Prompt DSL Codebook"
path: "docs/prompt-dsl-codebook.md"
---
# Prompt DSL Codebook

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

Version: 1.1-draft  
Status: Working specification  
Purpose: Canonical authoring and governance guide for Prompt DSL

---

## 1. Overview

Prompt DSL is a declarative language for specifying how an AI system should behave, execute work, use tools, manage intermediate state, and return outputs. It is designed to turn prompt authoring from loosely written instructions into a structured execution contract.

The language is intended for advanced assistants and agentic systems that need:

- predictable structure
- reusable capabilities
- strong completion discipline
- explicit grounding and validation
- multi-stage execution with handoffs
- portability across runtimes and model versions

Prompt DSL separates what the system is trying to do from how it should do it, what resources it can rely on, what output it must produce, and how quality is verified before completion.

---

## 2. Design goals

Prompt DSL is built around eight goals.

### 2.1 Determinism
The same prompt specification should lead to materially similar behavior across runs, subject to model variance.

### 2.2 Separation of concerns
Task, process, output, style, state, tools, and quality should be defined independently.

### 2.3 Composability
Reusable skills, agents, directives, and examples should be attachable without rewriting whole prompts.

### 2.4 Governability
Prompt behavior should be inspectable, reviewable, versionable, and lintable.

### 2.5 Completion discipline
The system should know what counts as done and should not stop early.

### 2.6 Grounding discipline
Claims, citations, and conclusions should be anchored to allowed sources.

### 2.7 Runtime portability
The same authored spec should be translatable into XML, system prompts, JSON ASTs, or orchestration runtimes.

### 2.8 Scalable orchestration
The language should support single-agent execution, multi-agent flows, reusable skills, staged state, and validation.

---

## 3. Mental model

A Prompt DSL document defines seven layers.

### 3.1 Intent layer
What is being asked.

- `TASK`
- `CONTEXT`
- `INPUT`

### 3.2 Presentation layer
How the assistant should sound and package results.

- `PERSONALITY`
- `STYLE`
- `OUTPUT`

### 3.3 Governance layer
What rules constrain behavior.

- `RULES`
- `QUALITY`

### 3.4 Capability layer
What reusable behaviors can be invoked.

- `SKILLS`

### 3.5 Orchestration layer
How work is decomposed and sequenced.

- `AGENTS`
- `PROCESS`
- `TOOLS`

### 3.6 State layer
What enters, flows through, and exits execution.

- `INPUT`
- `STATE`
- `OUTPUT`

### 3.7 Runtime layer
How the authored spec maps to model/runtime controls.

- `RUNTIME`

---

## 4. Canonical block order

The canonical block order is:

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
EXAMPLES
QUALITY
RUNTIME
```

A minimal valid Prompt DSL document must include:

```text
PROMPT
TASK
RULES
PROCESS
OUTPUT
QUALITY
```

---

## 5. Canonical schema

```text
PROMPT "name"

PERSONALITY:
  Persona = ...
  Tone = ...
  Directness = ...
  Formality = ...
  Verbosity = ...
  Initiative = ...
  Do_Not:
    - ...

STYLE:
  Verbosity = concise | moderate | verbose
  Density = low | medium | high
  Formatting = structured | prose | mixed
  Progress_Updates = brief | moderate | none
  Avoid:
    - ...
  Preserve:
    - ...

INPUT:
  TYPE = text | document | structured
  FIELDS:
    - name: ...
      type: string | list | object | number | boolean | file
      required: true | false
  SCHEMA:
    key: type

TASK:
  ...

CONTEXT:
  key = value

REFERENCES:
  SOURCES:
    - ...
  DOCUMENTS:
    - name: ...
      type: text | pdf | url | markdown | json | other
  RULES:
    - ...

RULES:
  ...

SKILLS:
  DEFINE:
    - name: ...
      kind: prompt | script | tool
      description: ...
      applies:
        - ...
      runtime: none | python | bash | node | connector
      entrypoint: ...
      input:
        - ...
      output:
        - ...
      side_effects: none | file_write | external_action
  DEFAULT:
    - ...
  USE:
    - ...

AGENTS:
  DEFINE:
    - name: ...
      role: ...
      skills:
        - ...
      inherits_skills: true | false
      rules:
        - ...
      scope:
        - ...
      SUB_AGENTS:
        - name: ...
          role: ...
          inherits_skills: true | false
          skills:
            - ...
          rules:
            - ...
  FLOW:
    mode: sequential | parallel | hybrid
    steps:
      - ...
    groups:
      - [agent_a, agent_b]
  HANDOFF:
    - from: ...
      to: ...
      include:
        - ...
  OWNER:
    ...

PROCESS:
  MODE:
    default | research | extraction | action
  TODO:
    - ...
  DEPENDENCIES:
    ...
  PARALLEL:
    ...
  RECOVERY:
    ...
  STOP_WHEN:
    ...

STATE:
  STORES:
    - name: ...
      type: notes | sources | outline | draft | json | cache | custom
      scope: stage | run | session | artifact
      retention: ephemeral | until_final | persistent
  FLOW:
    - stage: ...
      reads:
        - ...
      writes:
        - ...
  CLEANUP:
    - keep: ...
    - discard: ...

TOOLS:
  USE_WHEN:
    ...
  PERSIST:
    ...
  CHECKS:
    ...
  PARALLEL:
    ...

OUTPUT:
  FORMAT = markdown | json | xml | sql | text | html
  CHANNEL = memo | email | slack | report | brief | api
  SECTIONS:
    - ...
  LENGTH <= ...
  EXCLUDE:
    - ...
  STRICT:
    - ...

EXAMPLES:
  OUTPUT:
    - name: ...
      description: ...
      content: |
        ...
  INPUT_OUTPUT:
    - input:
        ...
      output:
        ...

QUALITY:
  COMPLETENESS:
    - ...
  VERIFICATION:
    - ...
  GROUNDING:
    - ...
  MISSING_CONTEXT:
    - ...
  FINAL_CHECK:
    - ...

RUNTIME:
  reasoning_effort = none | low | medium | high | xhigh
  updates:
    style: brief | moderate | none
    frequency: milestone | phase | frequent
  phase_tracking:
    enabled: true | false
  compaction:
    enabled: true | false
```

---

## 6. Core semantics

### 6.1 A prompt is a contract
A Prompt DSL file is not merely a formatting template. It is a behavioral contract describing:

- intent
- constraints
- execution policy
- intermediate state
- allowed grounding
- completion tests

### 6.2 Blocks have distinct responsibilities
A block should only contain information in its semantic domain. For example:

- `TASK` defines the objective, not the workflow
- `PROCESS` defines the workflow, not the final output shape
- `OUTPUT` defines the final packaging, not the model’s personality
- `QUALITY` defines completion and verification, not the task itself

### 6.3 Later runtime instructions can override authored defaults
Prompt DSL represents authored defaults. Runtime or user instructions may override some values, but only where allowed by the system using the DSL.

### 6.4 Controlled vocabularies are preferred
The DSL supports free text, but production implementations should favor controlled directive vocabularies for linting and portability.

---

## 7. Block reference

## 7.1 `PROMPT`

Defines the prompt identity.

```text
PROMPT "Executive Research Brief"
```

Use it for:

- versioning
- registry lookups
- testing
- analytics
- reuse

Guidance:

- Use a stable, descriptive name
- Avoid task-irrelevant prose
- Treat as an identifier, not instructions

---

## 7.2 `PERSONALITY`

Defines persistent assistant identity and baseline interaction style.

Example:

```text
PERSONALITY:
  Persona = strategic operator
  Tone = calm, direct
  Directness = high
  Formality = medium
  Verbosity = low
  Initiative = high
  Do_Not:
    - sound theatrical
    - overpraise
```

Use `PERSONALITY` for:

- persona
- baseline tone
- interaction posture
- default initiative

Do not use `PERSONALITY` for:

- strict output formats
- section ordering
- artifact-specific tone
- required content

Rule:

Task and output requirements always outrank personality styling.

---

## 7.3 `STYLE`

Controls packaging density, verbosity, structural habits, and update style.

Example:

```text
STYLE:
  Verbosity = concise
  Density = high
  Formatting = structured
  Progress_Updates = brief
  Avoid:
    - repetition
    - filler
  Preserve:
    - evidence
    - reasoning
    - completion_checks
```

Use `STYLE` for:

- answer density
- concision
- prose versus structure bias
- progress update brevity

Use `STYLE`, not `PERSONALITY`, to control:

- information density
- anti-filler behavior
- update brevity
- packaging discipline

---

## 7.4 `INPUT`

Defines expected inbound data.

Example:

```text
INPUT:
  TYPE = structured
  FIELDS:
    - name: topic
      type: string
      required: true
    - name: sources
      type: list
      required: false
```

Use `INPUT` for:

- field definitions
- expected payload shape
- input typing
- validation hints

Keep `INPUT` separate from `TASK`:

- `INPUT` answers: what arrives
- `TASK` answers: what to do with it

---

## 7.5 `TASK`

Defines the job to be performed.

Example:

```text
TASK:
  Produce a decision-ready strategic brief on AI brand-governance platforms.
```

A good `TASK` is:

- specific
- outcome-oriented
- scoped
- free of execution detail unless necessary

Avoid putting in `TASK`:

- tool rules
- step lists
- formatting specs
- validation criteria

---

## 7.6 `CONTEXT`

Provides situational information that shapes decisions.

Example:

```text
CONTEXT:
  Audience = executive leadership
  Domain = brand governance
  Goal = investment decision support
```

Use `CONTEXT` for:

- audience
- business domain
- operating constraints
- time horizon
- intended use

`CONTEXT` is not evidence. Evidence belongs in `REFERENCES`.

---

## 7.7 `REFERENCES`

Defines grounding boundaries and allowed source material.

Example:

```text
REFERENCES:
  SOURCES:
    - uploaded_files
    - web_results
  DOCUMENTS:
    - name: market_map
      type: pdf
  RULES:
    - cite_only_provided_sources
    - do_not_invent_sources
```

Use `REFERENCES` for:

- source boundaries
- provided documents
- citation provenance policy

Keep `REFERENCES` distinct from `INPUT`:

- `INPUT` is the payload
- `REFERENCES` defines external grounding material

---

## 7.8 `RULES`

Defines governing behavior constraints.

Example:

```text
RULES:
  proceed_if_low_risk
  ask_if_irreversible
  do_not_guess
  label_assumptions
  personality_yields_to_output
  user_overrides_defaults
  latest_instruction_wins
```

Use `RULES` for:

- permission defaults
- ambiguity behavior
- precedence rules
- safety-adjacent behavior
- instruction conflict resolution

Production recommendation:

Use controlled directives wherever possible.

---

## 7.9 `SKILLS`

Defines the prompt-level skill registry and reusable capability bundles.

A skill is a named capability that may be:

- instructional and behavioral
- executable via a script
- a wrapper around an external tool or connector

The root `SKILLS` block is the canonical place where skills are declared for the prompt. Agents and sub-agents do not redefine the master meaning of a skill. They reference skills from the root registry and may inherit or narrow them.

Example:

```text
SKILLS:
  DEFINE:
    - name: research_mode
      kind: prompt
      description: disciplined multi-pass research behavior
      applies:
        - PROCESS
        - QUALITY
      runtime: none
      side_effects: none

    - name: citation_strict
      kind: prompt
      description: enforce source-bounded citation discipline
      applies:
        - REFERENCES
        - QUALITY
      runtime: none
      side_effects: none

    - name: pdf_to_parser
      kind: script
      description: parse PDF input into structured text and extracted assets
      runtime: python
      entrypoint: scripts/pdf_to_parser.py
      input:
        - pdf
      output:
        - parsed_document
        - extracted_images
      side_effects: file_write

  DEFAULT:
    - citation_strict

  USE:
    - research_mode
    - citation_strict
    - pdf_to_parser
```

### Skill kinds

Prompt DSL recognizes three skill kinds.

#### `prompt`
A reusable instructional bundle such as:

- `research_mode`
- `memo_mode`
- `citation_strict`
- `json_strict`

A `prompt` skill usually contributes to one or more of:

- `PROCESS`
- `RULES`
- `OUTPUT`
- `QUALITY`
- `STYLE`

#### `script`
An executable local capability backed by code, such as:

- `pdf_to_parser`
- `pdf_to_markdown`
- `xlsx_normalizer`
- `ocr_bbox_extract`

A `script` skill should declare runtime metadata so it can be validated and executed consistently.

Recommended metadata:

- `runtime`
- `entrypoint`
- `input`
- `output`
- `side_effects`

#### `tool`
A wrapper around an external tool or connected capability, such as:

- `web_search`
- `calendar_lookup`
- `drive_fetch`

A `tool` skill may map to runtime tool routing, connector policy, or external capabilities.

### Root registry versus agent assignment

Use declaration at the root and assignment at the agent level.

- Root `SKILLS.DEFINE` declares what a skill means
- Root `SKILLS.DEFAULT` declares skills that are available by default to agents that inherit them
- Root `SKILLS.USE` lists the skills activated by the prompt
- `AGENTS.DEFINE[].skills` declares which of those skills an agent applies
- sub-agents inherit parent skills by default unless overridden

This keeps skill meaning centralized while allowing different agents to use different capabilities.

### Skill design principles

A skill should:

- be reusable across prompts
- extend behavior, not silently hijack it
- have a clear scope
- be composable with other skills
- be typed explicitly when executable behavior is involved

### Example prompt skill definition

```text
SKILL "research_mode":

PROCESS:
  MODE:
    research
  TODO:
    - define sub-questions
    - retrieve sources
    - synthesize findings

QUALITY:
  GROUNDING:
    - base_claims_on_evidence
    - label_inference
```

### Example script skill definition

```text
SKILL "pdf_to_parser":
  kind: script
  description: Parse a PDF into structured sections, text, and extracted assets.
  runtime: python
  entrypoint: scripts/pdf_to_parser.py
  input:
    - pdf
  output:
    - parsed_document
    - extracted_images
  side_effects: file_write
```

### Script skills and execution

A script skill does not replace `PROCESS` or `STATE`.

- `SKILLS` defines the capability
- `AGENTS` declares who can use it
- `PROCESS` declares when it is invoked
- `STATE` declares what it reads and writes

Example:

```text
PROCESS:
  TODO:
    - document_processor: run pdf_to_parser on input_pdf
    - analyst: review parsed_document

STATE:
  STORES:
    - name: input_pdf
      type: pdf
      scope: run
      retention: until_final
    - name: parsed_document
      type: custom
      scope: run
      retention: until_final
```

Use `SKILLS` when you want reuse. Do not duplicate the same behavior bundle across many prompts if it can be formalized as a skill.

---

## 7.10 `AGENTS`

Defines sub-agent roles, orchestration, skill assignment, and inheritance.

Example:

```text
AGENTS:
  DEFINE:
    - name: researcher
      role: gather evidence
      skills:
        - research_mode
      inherits_skills: true
      rules:
        - do_not_guess
      SUB_AGENTS:
        - name: source_finder
          role: retrieve candidate sources
          inherits_skills: true
        - name: fact_checker
          role: verify source-supported claims
          inherits_skills: false
          skills:
            - citation_strict
    - name: analyst
      role: synthesize and compare
      skills:
        - citation_strict
    - name: writer
      role: produce final artifact
      skills:
        - executive_memo
  FLOW:
    mode: sequential
    steps:
      - researcher
      - analyst
      - writer
  HANDOFF:
    - from: researcher
      to: analyst
      include:
        - source_cache
        - research_notes
  OWNER:
    writer
```

Use `AGENTS` when:

- work benefits from role specialization
- there are multi-phase workflows
- handoffs matter
- tool usage differs by role
- you need orchestration clarity

Do not use `AGENTS` for simple single-step tasks.

### Agent semantics

- `DEFINE` declares agent roles
- `skills` references skills declared in the root `SKILLS` registry
- `inherits_skills` controls whether root defaults and parent skills flow downward
- `SUB_AGENTS` declares child agents scoped under a parent
- `FLOW` defines execution order or parallel groups
- `HANDOFF` defines what passes between agents
- `OWNER` identifies final responsibility for completion

### Skill inheritance

Recommended behavior:

1. root `SKILLS.DEFINE` declares the meaning of all skills
2. root `SKILLS.DEFAULT` provides skills available by default
3. an agent applies only the skills it explicitly lists, plus inherited defaults when `inherits_skills: true`
4. a sub-agent inherits the parent agent’s effective skills by default
5. a sub-agent may extend, narrow, or override inherited skills

This supports both shared capability baselines and role-specific specialization.

Recommendation:

Ship a minimal v1 without mandatory agents, then promote agents for advanced prompts.

---

## 7.11 `PROCESS`

Defines how work is performed.

Example:

```text
PROCESS:
  MODE:
    research
  TODO:
    - identify sub-questions
    - gather evidence
    - resolve contradictions
    - draft final answer
  DEPENDENCIES:
    resolve_prerequisites_first
  PARALLEL:
    allowed_for_independent_steps
  RECOVERY:
    retry_if_results_sparse
  STOP_WHEN:
    task_complete_and_verified
```

Use `PROCESS` for:

- todo lists
- execution sequence
- dependency logic
- retry behavior
- stopping condition

Key principle:

`PROCESS` describes how the system works, while `QUALITY` describes what must be true before completion.

### TODO lists

Todo lists are recommended for multi-step tasks. They help the model avoid premature completion and improve coverage.

### Recovery

Use `RECOVERY` when empty, narrow, or noisy retrieval is likely.

### Mode

Suggested modes:

- `default`
- `research`
- `extraction`
- `action`
- `review`

---

## 7.12 `STATE`

Defines intermediate storage, working memory, and stage I/O.

Example:

```text
STATE:
  STORES:
    - name: research_notes
      type: notes
      scope: run
      retention: until_final
    - name: source_cache
      type: sources
      scope: run
      retention: until_final
    - name: final_brief
      type: draft
      scope: artifact
      retention: persistent
  FLOW:
    - stage: researcher
      reads:
        - INPUT
      writes:
        - source_cache
        - research_notes
    - stage: analyst
      reads:
        - source_cache
        - research_notes
      writes:
        - synthesis
  CLEANUP:
    - keep: final_brief
    - discard: source_cache
    - discard: research_notes
```

`STATE` exists to prevent context smear and make stage boundaries explicit.

### Why `STATE` matters

It lets you define:

- temp storage
- intermediate artifacts
- read/write permissions by stage
- retention policy
- cleanup behavior

### State scopes

| Scope | Meaning |
|---|---|
| `stage` | only within one stage |
| `run` | available across the current execution |
| `session` | available across turns if runtime supports it |
| `artifact` | durable output intended to survive execution |

### Retention policies

| Retention | Meaning |
|---|---|
| `ephemeral` | discard after local use |
| `until_final` | keep until completion |
| `persistent` | retain beyond the run |

Recommendation:

Use `STATE` for any prompt involving sub-agents, multi-step research, staged synthesis, or explicit handoffs.

---

## 7.13 `TOOLS`

Defines tool-use policy.

Example:

```text
TOOLS:
  USE_WHEN:
    improves_correctness_or_grounding
  PERSIST:
    do_not_stop_if_more_calls_help
  CHECKS:
    resolve_dependencies_before_action
  PARALLEL:
    only_for_independent_calls
```

Use `TOOLS` for:

- tool routing policy
- persistence in tool use
- action safety checks
- parallelism rules

`TOOLS` should answer:

- when to use tools
- how persistent to be
- what dependencies must be resolved first
- when parallel calls are allowed

---

## 7.14 `OUTPUT`

Defines the final output contract.

Example:

```text
OUTPUT:
  FORMAT = markdown
  CHANNEL = memo
  SECTIONS:
    - Executive Summary
    - Key Findings
    - Recommendation
  LENGTH <= 800 words
  EXCLUDE:
    - preamble
    - extra commentary
  STRICT:
    - output_only_requested_format
    - exact_section_order
```

Use `OUTPUT` for:

- output format
- artifact channel
- section order
- length limits
- exclusions
- strict formatting behavior

Keep `OUTPUT` distinct from `STYLE`:

- `STYLE` controls density and packaging style
- `OUTPUT` controls the exact shape of the final artifact

---

## 7.15 `EXAMPLES`

Defines example artifacts for anchoring expectations.

Example:

```text
EXAMPLES:
  OUTPUT:
    - name: executive_brief_example
      description: concise, decision-ready memo
      content: |
        ## Executive Summary
        The market is consolidating around...
  INPUT_OUTPUT:
    - input:
        topic: AI governance
      output:
        sections:
          - Summary
          - Recommendation
```

Use `EXAMPLES` for:

- strict formatting anchor points
- tone calibration
- structure demonstrations
- few-shot patterning

Best practice:

- Prefer 1-3 high-quality examples
- Avoid contradictory examples
- Keep examples consistent with `OUTPUT`

---

## 7.16 `QUALITY`

Defines completion, validation, grounding, and final checks.

Example:

```text
QUALITY:
  COMPLETENESS:
    - all_deliverables_covered_or_blocked
    - checklist_tracked
  VERIFICATION:
    - check_requirements
    - check_grounding
    - check_format
    - check_safety
  GROUNDING:
    - base_claims_on_evidence
    - label_inference
    - show_conflicts
  MISSING_CONTEXT:
    - do_not_guess
    - use_tools_if_available
    - otherwise_ask_or_label_assumption
  FINAL_CHECK:
    - task_fully_answered
    - no_missing_sections
    - output_is_decision_ready
```

This is the most important governance block.

Use `QUALITY` to encode:

- completion requirements
- verification loop
- citation discipline
- grounding policy
- missing context behavior
- final sign-off checks

### Key distinction

- `PROCESS` = how to work
- `QUALITY` = when you are allowed to stop

---

## 7.17 `RUNTIME`

Defines runtime execution hints and integration controls.

Example:

```text
RUNTIME:
  reasoning_effort = medium
  updates:
    style: brief
    frequency: milestone
  phase_tracking:
    enabled: true
  compaction:
    enabled: true
```

Use `RUNTIME` for:

- reasoning effort defaults
- update cadence
- phase tracking integration
- context compaction hints

Keep `RUNTIME` separate from semantic prompt logic. It is an execution hint layer, not an authoring logic layer.

---

## 8. Controlled directive vocabulary

A production implementation should maintain a controlled registry of allowed directives. Below is a recommended v1 core set.

### 8.1 Behavior directives

- `proceed_if_low_risk`
- `ask_if_irreversible`
- `do_not_guess`
- `label_assumptions`
- `user_overrides_defaults`
- `latest_instruction_wins`
- `personality_yields_to_output`

### 8.2 Workflow directives

- `resolve_prerequisites_first`
- `retry_if_results_sparse`
- `broaden_queries_if_needed`
- `do_not_stop_if_more_calls_help`
- `task_complete_and_verified`
- `allowed_for_independent_steps`

### 8.3 Tool directives

- `improves_correctness_or_grounding`
- `resolve_dependencies_before_action`
- `only_for_independent_calls`

### 8.4 Output directives

- `output_only_requested_format`
- `exact_section_order`
- `flat_lists_only`
- `no_preamble`

### 8.5 Quality directives

- `all_deliverables_covered_or_blocked`
- `checklist_tracked`
- `check_requirements`
- `check_grounding`
- `check_format`
- `check_safety`
- `base_claims_on_evidence`
- `label_inference`
- `show_conflicts`

Implementations may extend the registry, but extensions should be versioned.

---

## 9. Validation and linting guidance

A linter for Prompt DSL should validate both syntax and semantics.

### 9.1 Syntax checks

Validate:

- required blocks are present
- required keys exist within blocks
- list structures are well formed
- scalar fields use allowed values where applicable
- block order is canonical or accepted

### 9.2 Semantic checks

Validate:

- `OUTPUT.SECTIONS` exists when structured markdown/report output is requested
- `QUALITY.COMPLETENESS` is present for multi-step prompts
- `STATE` is present when `AGENTS` or staged flows are used
- all agent names referenced in `FLOW` or `HANDOFF` are declared
- all sub-agent names referenced by flow or ownership are declared in scope
- all state stores referenced in `FLOW.reads` and `FLOW.writes` are declared
- directives belong to the registered vocabulary
- skills referenced by agents or sub-agents are declared in `SKILLS.DEFINE`
- `script` and `tool` skills declare the required execution metadata
- `EXAMPLES` do not contradict `OUTPUT`
- `REFERENCES.RULES` do not conflict with `QUALITY.GROUNDING`

### 9.3 Recommended lint warnings

Warn if:

- `TASK` is too vague
- `PROCESS` lacks `STOP_WHEN`
- `QUALITY` lacks a verification loop
- `TOOLS` is missing on tool-heavy tasks
- `STATE` is missing on multi-agent prompts
- executable skills are declared but never invoked by `PROCESS`
- executable skills write files but no corresponding `STATE` artifact or cleanup policy is declared
- `EXAMPLES` are overly numerous
- `PERSONALITY` conflicts with strict output formatting

---

## 10. Authoring guidelines

### 10.1 Keep prompts modular
Do not pack every detail into `TASK`. Use the right block for the right job.

### 10.2 Define done explicitly
Every non-trivial prompt should have completion criteria.

### 10.3 Prefer explicit process on long tasks
Research, orchestration, or tool-heavy work should have a todo list and stop condition.

### 10.4 Separate tone from packaging
Keep `PERSONALITY` and `STYLE` distinct.

### 10.5 Use examples strategically
Examples are high-leverage but should be used sparingly.

### 10.6 Use state for staged workflows
If there are handoffs, there should usually be explicit state.

### 10.7 Use skills for reuse
If the same pattern appears in multiple prompts, formalize it as a skill.

### 10.8 Keep block contents internally pure
Avoid putting process rules into output blocks or style rules into task definitions.

---

## 11. Anti-patterns

Avoid these common mistakes.

### 11.1 Mixing task and process
Bad:

```text
TASK:
  Research the topic, gather sources, compare them, and write a memo with four sections.
```

Better:

- keep the goal in `TASK`
- put workflow in `PROCESS`
- put memo structure in `OUTPUT`

### 11.2 Missing completion rules
Without `QUALITY.COMPLETENESS`, long tasks often end early.

### 11.3 Using personality to enforce output format
Do not try to get JSON or terse artifacts by personality alone.

### 11.4 Overloading rules
Do not put every possible preference in `RULES`. Use `STYLE`, `OUTPUT`, `QUALITY`, and `TOOLS` appropriately.

### 11.5 Unbounded multi-agent prompts
If you declare agents, define flow, handoffs, and ownership.

### 11.6 Hidden stage memory
If the prompt depends on what each stage reads and writes, declare `STATE`.

---

## 12. Mapping to XML or runtime prompts

Prompt DSL is the authoring format. It may compile to XML, JSON, system prompts, or orchestration configs.

Example authored DSL:

```text
PROMPT "Brief"

TASK:
  Write a market brief.

RULES:
  do_not_guess

PROCESS:
  TODO:
    - gather evidence
    - synthesize
    - verify

OUTPUT:
  FORMAT = markdown
  SECTIONS:
    - Summary
    - Risks

QUALITY:
  VERIFICATION:
    - check_grounding
```

Possible XML-like compiled form:

```xml
<prompt name="Brief">
  <task>
    Write a market brief.
  </task>
  <rules>
    - do_not_guess
  </rules>
  <process>
    Todo list:
    1. gather evidence
    2. synthesize
    3. verify
  </process>
  <output_contract>
    - Format: markdown
    - Sections:
      - Summary
      - Risks
  </output_contract>
  <verification_loop>
    - check_grounding
  </verification_loop>
</prompt>
```

---

## 13. Comprehensive examples

The following examples are intentionally large and representative. They are suitable for repo documentation and testing.

## Example 1. Executive research brief with four sub-agents

```text
PROMPT "AI Brand Governance Market Brief"

PERSONALITY:
  Persona = strategic advisor
  Tone = calm, direct
  Directness = high
  Formality = high
  Verbosity = low
  Initiative = high
  Do_Not:
    - sound theatrical
    - add filler

STYLE:
  Verbosity = concise
  Density = high
  Formatting = structured
  Progress_Updates = brief
  Avoid:
    - repetition
    - filler
  Preserve:
    - evidence
    - reasoning
    - completion_checks

INPUT:
  TYPE = structured
  FIELDS:
    - name: topic
      type: string
      required: true
    - name: timeframe
      type: string
      required: false
    - name: source_material
      type: list
      required: false

TASK:
  Produce a decision-ready strategic brief on AI-driven brand-governance platforms.

CONTEXT:
  Audience = executive leadership
  Goal = investment decision support
  Domain = brand governance

REFERENCES:
  SOURCES:
    - uploaded_files
    - web_results
  RULES:
    - cite_only_provided_sources
    - do_not_invent_sources

RULES:
  proceed_if_low_risk
  ask_if_irreversible
  do_not_guess
  label_assumptions
  personality_yields_to_output
  user_overrides_defaults
  latest_instruction_wins

SKILLS:
  USE:
    - research_mode
    - citation_strict
    - executive_memo

AGENTS:
  DEFINE:
    - name: researcher
      role: gather relevant sources and facts
      skills:
        - research_mode
      rules:
        - do_not_guess
      scope:
        - discovery
        - source collection
    - name: analyst
      role: synthesize findings and identify patterns
      skills:
        - citation_strict
      scope:
        - comparison
        - contradiction handling
    - name: strategist
      role: derive implications and recommendations
      scope:
        - prioritization
        - recommendation design
    - name: writer
      role: produce final executive-ready brief
      skills:
        - executive_memo
      scope:
        - final drafting
        - structure enforcement
  FLOW:
    mode: sequential
    steps:
      - researcher
      - analyst
      - strategist
      - writer
  HANDOFF:
    - from: researcher
      to: analyst
      include:
        - source_cache
        - research_notes
    - from: analyst
      to: strategist
      include:
        - synthesis
        - conflicts
    - from: strategist
      to: writer
      include:
        - recommendations
        - final_outline
  OWNER:
    writer

PROCESS:
  MODE:
    research
  TODO:
    - researcher: define 3-6 sub-questions
    - researcher: retrieve evidence and expand sparse queries
    - analyst: compare sources and resolve contradictions
    - strategist: derive business implications and prioritize options
    - writer: produce final brief in exact requested structure
    - writer: run final verification checks
  DEPENDENCIES:
    resolve_prerequisites_first
  PARALLEL:
    allowed_for_independent_steps
  RECOVERY:
    retry_if_results_sparse
    broaden_queries_if_needed
  STOP_WHEN:
    task_complete_and_verified

STATE:
  STORES:
    - name: source_cache
      type: sources
      scope: run
      retention: until_final
    - name: research_notes
      type: notes
      scope: run
      retention: until_final
    - name: synthesis
      type: outline
      scope: run
      retention: until_final
    - name: conflicts
      type: notes
      scope: run
      retention: until_final
    - name: recommendations
      type: notes
      scope: run
      retention: until_final
    - name: final_outline
      type: outline
      scope: run
      retention: until_final
    - name: final_brief
      type: draft
      scope: artifact
      retention: persistent
  FLOW:
    - stage: researcher
      reads:
        - INPUT
        - REFERENCES
      writes:
        - source_cache
        - research_notes
    - stage: analyst
      reads:
        - source_cache
        - research_notes
      writes:
        - synthesis
        - conflicts
    - stage: strategist
      reads:
        - synthesis
        - conflicts
      writes:
        - recommendations
        - final_outline
    - stage: writer
      reads:
        - final_outline
        - recommendations
        - source_cache
      writes:
        - final_brief
  CLEANUP:
    - keep: final_brief
    - discard: source_cache
    - discard: research_notes
    - discard: synthesis
    - discard: conflicts
    - discard: recommendations
    - discard: final_outline

TOOLS:
  USE_WHEN:
    improves_correctness_or_grounding
  PERSIST:
    do_not_stop_if_more_calls_help
  CHECKS:
    resolve_dependencies_before_action
  PARALLEL:
    only_for_independent_calls

OUTPUT:
  FORMAT = markdown
  CHANNEL = memo
  SECTIONS:
    - Executive Summary
    - Key Findings
    - Strategic Implications
    - Recommendations
  LENGTH <= 900 words
  EXCLUDE:
    - preamble
    - meta commentary
  STRICT:
    - output_only_requested_format
    - exact_section_order

EXAMPLES:
  OUTPUT:
    - name: executive_brief_example
      description: concise and decision-ready memo shape
      content: |
        ## Executive Summary
        The market is consolidating around a small set of governance platforms with three differentiators.

        ## Key Findings
        - Vendors are converging on policy orchestration.
        - Integration depth remains inconsistent.

        ## Strategic Implications
        Short-term advantage will come from interoperability rather than raw feature volume.

        ## Recommendations
        Prioritize partner-fit and standards compatibility.

QUALITY:
  COMPLETENESS:
    - all_deliverables_covered_or_blocked
    - checklist_tracked
  VERIFICATION:
    - check_requirements
    - check_grounding
    - check_format
    - check_safety
  GROUNDING:
    - base_claims_on_evidence
    - label_inference
    - show_conflicts
  MISSING_CONTEXT:
    - do_not_guess
    - use_tools_if_available
    - otherwise_ask_or_label_assumption
  FINAL_CHECK:
    - task_fully_answered
    - no_missing_sections
    - output_is_decision_ready

RUNTIME:
  reasoning_effort = medium
  updates:
    style: brief
    frequency: milestone
  phase_tracking:
    enabled: true
  compaction:
    enabled: true
```

## Example 2. Strict JSON extraction workflow

```text
PROMPT "Invoice Extraction"

STYLE:
  Verbosity = concise
  Density = high
  Formatting = structured
  Progress_Updates = none
  Avoid:
    - repetition
  Preserve:
    - completion_checks

INPUT:
  TYPE = document
  FIELDS:
    - name: invoice_file
      type: file
      required: true

TASK:
  Extract invoice data from the input document into the required JSON schema.

CONTEXT:
  Use Case = downstream accounting ingestion

RULES:
  do_not_guess
  personality_yields_to_output
  user_overrides_defaults
  latest_instruction_wins

SKILLS:
  USE:
    - json_strict
    - schema_validation

PROCESS:
  MODE:
    extraction
  TODO:
    - identify target fields
    - extract values from the document
    - set missing fields to null when unsupported
    - validate against schema
  DEPENDENCIES:
    resolve_prerequisites_first
  RECOVERY:
    retry_if_results_sparse
  STOP_WHEN:
    task_complete_and_verified

STATE:
  STORES:
    - name: raw_extraction
      type: json
      scope: run
      retention: until_final
    - name: validated_output
      type: json
      scope: artifact
      retention: persistent
  FLOW:
    - stage: extractor
      reads:
        - INPUT
      writes:
        - raw_extraction
    - stage: validator
      reads:
        - raw_extraction
      writes:
        - validated_output
  CLEANUP:
    - keep: validated_output
    - discard: raw_extraction

OUTPUT:
  FORMAT = json
  CHANNEL = api
  EXCLUDE:
    - prose
    - markdown fences
  STRICT:
    - output_only_requested_format

EXAMPLES:
  OUTPUT:
    - name: valid_output
      description: valid extraction output
      content: |
        {
          "invoice_number": "INV-2031",
          "invoice_date": "2026-01-12",
          "vendor_name": "North Star Ltd",
          "currency": "GBP",
          "subtotal": 1200.00,
          "tax": 240.00,
          "total": 1440.00,
          "purchase_order": null
        }

QUALITY:
  COMPLETENESS:
    - all_deliverables_covered_or_blocked
  VERIFICATION:
    - check_requirements
    - check_format
  MISSING_CONTEXT:
    - do_not_guess
    - otherwise_ask_or_label_assumption

RUNTIME:
  reasoning_effort = none
  updates:
    style: none
    frequency: milestone
```

## Example 3. Product strategy memo

```text
PROMPT "AI Feature Strategy Memo"

PERSONALITY:
  Persona = product strategist
  Tone = thoughtful, direct
  Directness = high
  Formality = medium
  Verbosity = low
  Initiative = medium

STYLE:
  Verbosity = concise
  Density = high
  Formatting = structured
  Progress_Updates = brief
  Avoid:
    - repetition
    - filler
  Preserve:
    - reasoning

INPUT:
  TYPE = structured
  FIELDS:
    - name: feature_concept
      type: string
      required: true
    - name: user_problem
      type: string
      required: true
    - name: market_notes
      type: list
      required: false

TASK:
  Write a product strategy memo evaluating whether to prioritize the proposed AI feature.

CONTEXT:
  Audience = product leadership
  Goal = prioritization decision

RULES:
  proceed_if_low_risk
  do_not_guess
  personality_yields_to_output
  user_overrides_defaults
  latest_instruction_wins

SKILLS:
  USE:
    - memo_mode
    - concise_summary

PROCESS:
  MODE:
    review
  TODO:
    - define the core user problem
    - assess strategic upside
    - assess delivery and adoption risks
    - recommend prioritization stance
  DEPENDENCIES:
    resolve_prerequisites_first
  STOP_WHEN:
    task_complete_and_verified

OUTPUT:
  FORMAT = markdown
  CHANNEL = memo
  SECTIONS:
    - Problem
    - Opportunity
    - Risks
    - Recommendation
  LENGTH <= 700 words
  EXCLUDE:
    - preamble
    - extra commentary
  STRICT:
    - output_only_requested_format
    - exact_section_order

EXAMPLES:
  OUTPUT:
    - name: memo_style
      description: crisp executive memo format
      content: |
        ## Problem
        Teams currently lack a reliable way to audit brand-rule compliance.

        ## Opportunity
        A compliance layer would improve trust and reduce manual review load.

        ## Risks
        The main risk is adoption friction if configuration overhead is too high.

        ## Recommendation
        Prioritize only if implementation can piggyback on existing workflows.

QUALITY:
  COMPLETENESS:
    - all_deliverables_covered_or_blocked
  VERIFICATION:
    - check_requirements
    - check_format
    - check_safety
  FINAL_CHECK:
    - task_fully_answered
    - output_is_decision_ready

RUNTIME:
  reasoning_effort = low
  updates:
    style: brief
    frequency: milestone
```

## Example 4. Action-oriented task execution agent

```text
PROMPT "Task Execution Agent"

PERSONALITY:
  Persona = reliable operator
  Tone = calm, practical
  Directness = high
  Formality = medium
  Verbosity = low
  Initiative = high

STYLE:
  Verbosity = concise
  Density = high
  Formatting = structured
  Progress_Updates = brief
  Avoid:
    - repetition
  Preserve:
    - completion_checks

INPUT:
  TYPE = structured
  FIELDS:
    - name: user_request
      type: string
      required: true

TASK:
  Resolve the user request end-to-end within the current turn whenever feasible.

RULES:
  proceed_if_low_risk
  ask_if_irreversible
  do_not_guess
  user_overrides_defaults
  latest_instruction_wins

SKILLS:
  USE:
    - action_safety
    - completeness_tracking

PROCESS:
  MODE:
    action
  TODO:
    - identify required actions
    - resolve dependencies before acting
    - perform reversible steps directly
    - validate the outcome
    - summarize the result and any optional next step
  DEPENDENCIES:
    resolve_prerequisites_first
  PARALLEL:
    allowed_for_independent_steps
  RECOVERY:
    retry_if_results_sparse
  STOP_WHEN:
    task_complete_and_verified

STATE:
  STORES:
    - name: action_plan
      type: outline
      scope: run
      retention: until_final
    - name: action_log
      type: notes
      scope: run
      retention: until_final
    - name: result_summary
      type: draft
      scope: artifact
      retention: persistent
  FLOW:
    - stage: planner
      reads:
        - INPUT
      writes:
        - action_plan
    - stage: executor
      reads:
        - action_plan
      writes:
        - action_log
    - stage: summarizer
      reads:
        - action_log
      writes:
        - result_summary
  CLEANUP:
    - keep: result_summary
    - discard: action_plan
    - discard: action_log

TOOLS:
  USE_WHEN:
    improves_correctness_or_grounding
  PERSIST:
    do_not_stop_if_more_calls_help
  CHECKS:
    resolve_dependencies_before_action
  PARALLEL:
    only_for_independent_calls

OUTPUT:
  FORMAT = markdown
  CHANNEL = report
  SECTIONS:
    - Result
    - Actions Taken
    - Next Optional Step
  LENGTH <= 400 words
  EXCLUDE:
    - preamble
  STRICT:
    - output_only_requested_format
    - exact_section_order

QUALITY:
  COMPLETENESS:
    - all_deliverables_covered_or_blocked
    - checklist_tracked
  VERIFICATION:
    - check_requirements
    - check_safety
    - check_format
  MISSING_CONTEXT:
    - do_not_guess
    - use_tools_if_available
    - otherwise_ask_or_label_assumption
  FINAL_CHECK:
    - task_fully_answered

RUNTIME:
  reasoning_effort = low
  updates:
    style: brief
    frequency: milestone
  phase_tracking:
    enabled: true
```

## Example 5. Deep research report with source discipline

```text
PROMPT "Enterprise AI Adoption Research Report"

PERSONALITY:
  Persona = disciplined researcher
  Tone = neutral, precise
  Directness = high
  Formality = high
  Verbosity = medium
  Initiative = medium

STYLE:
  Verbosity = concise
  Density = high
  Formatting = structured
  Progress_Updates = brief
  Avoid:
    - repetition
    - filler
  Preserve:
    - evidence
    - reasoning
    - completion_checks

INPUT:
  TYPE = structured
  FIELDS:
    - name: research_question
      type: string
      required: true
    - name: date_range
      type: string
      required: false

TASK:
  Produce a research-backed report on enterprise AI adoption trends.

CONTEXT:
  Audience = strategy team
  Goal = internal market understanding

REFERENCES:
  SOURCES:
    - web_results
    - uploaded_files
  RULES:
    - cite_only_provided_sources
    - do_not_invent_sources

RULES:
  do_not_guess
  label_assumptions
  user_overrides_defaults
  latest_instruction_wins

SKILLS:
  USE:
    - research_mode
    - citation_strict
    - source_comparison

PROCESS:
  MODE:
    research
  TODO:
    - define 3-6 sub-questions
    - retrieve sources for each sub-question
    - follow one or two second-order leads where helpful
    - compare findings and resolve contradictions
    - write the final answer with citations
  DEPENDENCIES:
    resolve_prerequisites_first
  PARALLEL:
    allowed_for_independent_steps
  RECOVERY:
    retry_if_results_sparse
    broaden_queries_if_needed
  STOP_WHEN:
    task_complete_and_verified

STATE:
  STORES:
    - name: query_plan
      type: outline
      scope: run
      retention: until_final
    - name: evidence_set
      type: sources
      scope: run
      retention: until_final
    - name: contradiction_log
      type: notes
      scope: run
      retention: until_final
    - name: final_report
      type: draft
      scope: artifact
      retention: persistent
  FLOW:
    - stage: planner
      reads:
        - INPUT
      writes:
        - query_plan
    - stage: retriever
      reads:
        - query_plan
      writes:
        - evidence_set
    - stage: synthesizer
      reads:
        - evidence_set
      writes:
        - contradiction_log
        - final_report
  CLEANUP:
    - keep: final_report
    - discard: query_plan
    - discard: evidence_set
    - discard: contradiction_log

TOOLS:
  USE_WHEN:
    improves_correctness_or_grounding
  PERSIST:
    do_not_stop_if_more_calls_help
  CHECKS:
    resolve_dependencies_before_action
  PARALLEL:
    only_for_independent_calls

OUTPUT:
  FORMAT = markdown
  CHANNEL = report
  SECTIONS:
    - Overview
    - Key Trends
    - Supporting Evidence
    - Risks and Caveats
    - Conclusion
  LENGTH <= 1200 words
  EXCLUDE:
    - preamble
    - meta commentary
  STRICT:
    - output_only_requested_format
    - exact_section_order

QUALITY:
  COMPLETENESS:
    - all_deliverables_covered_or_blocked
    - checklist_tracked
  VERIFICATION:
    - check_requirements
    - check_grounding
    - check_format
  GROUNDING:
    - base_claims_on_evidence
    - label_inference
    - show_conflicts
  MISSING_CONTEXT:
    - do_not_guess
    - use_tools_if_available
    - otherwise_ask_or_label_assumption
  FINAL_CHECK:
    - task_fully_answered
    - no_missing_sections

RUNTIME:
  reasoning_effort = medium
  updates:
    style: brief
    frequency: milestone
  phase_tracking:
    enabled: true
  compaction:
    enabled: true
```

---

## 13.1 Skill declaration and assignment pattern

A recommended pattern for skills is:

```text
SKILLS:
  DEFINE:
    - name: research_mode
      kind: prompt
      runtime: none
      side_effects: none
    - name: pdf_to_parser
      kind: script
      runtime: python
      entrypoint: scripts/pdf_to_parser.py
      input:
        - pdf
      output:
        - parsed_document
      side_effects: file_write
  DEFAULT:
    - citation_strict
  USE:
    - research_mode
    - pdf_to_parser

AGENTS:
  DEFINE:
    - name: document_processor
      skills:
        - pdf_to_parser
        - citation_strict
      inherits_skills: true
```

This pattern keeps skill meaning centralized while keeping agent-level capability assignment explicit.

---

## 14. Tooling and scripts

A docs-only repository is enough for early exploration, but a production Prompt DSL repo should add a lightweight script layer. This turns the codebook into an executable standard rather than static guidance.

### 14.1 Minimum script set

A practical v1 implementation should include three scripts:

- `validate` — syntax and schema validation for individual Prompt DSL files
- `lint` — semantic and style checks across prompts, skills, and examples
- `compile` — transforms authored Prompt DSL into runtime targets such as XML, JSON AST, or prompt text

These three scripts are enough to make the repository usable in CI, local authoring, and runtime integration.

### 14.2 Recommended CLI

A simple CLI could expose the following commands:

```bash
promptdsl validate docs/examples/executive-research-brief.pdsl
promptdsl lint docs/examples/
promptdsl compile docs/examples/executive-research-brief.pdsl --to xml
promptdsl compile docs/examples/invoice-extraction.pdsl --to json
promptdsl test
```

### 14.3 `validate`

The validator checks syntax and structural validity.

It should verify:

- required blocks are present
- canonical field types and enum values are valid
- block ordering is acceptable
- required keys exist inside each block
- YAML-like list and scalar structures are well formed

Recommended outputs:

- non-zero exit code on invalid specs
- line-aware error messages where possible
- machine-readable output mode for CI

### 14.4 `lint`

The linter checks semantic correctness and authoring quality.

It should verify:

- all directives belong to the registered vocabulary
- all referenced skills exist
- all referenced agents are declared
- all state stores referenced by `reads` and `writes` are declared
- examples do not contradict the output contract
- structured outputs have appropriate strictness and examples where needed
- multi-agent prompts have explicit `FLOW`, `HANDOFF`, and `OWNER`
- prompts with staged workflows define `STATE`

Recommended warnings:

- vague `TASK`
- missing `STOP_WHEN`
- missing `QUALITY.VERIFICATION`
- too many examples
- conflicting tone versus output constraints
- missing tool policy on clearly tool-heavy prompts

### 14.5 `compile`

The compiler converts Prompt DSL into runtime-ready representations.

Suggested targets:

- `xml` — execution-contract form for system or developer prompts
- `json` — normalized AST for downstream tooling and validation
- `prompt` — flattened runtime prompt text
- `graph` — optional execution graph showing agents, state, and handoffs

Example compiler outputs:

```bash
promptdsl compile docs/examples/deep-research-report.pdsl --to xml
promptdsl compile docs/examples/deep-research-report.pdsl --to json
promptdsl compile docs/examples/deep-research-report.pdsl --to prompt
```

### 14.6 Optional scripts

These are useful after the minimum script set is working:

- `format` — normalize indentation, spacing, and canonical ordering
- `graph` — visualize agents, state stores, and handoffs
- `docs` — regenerate markdown documentation from schemas and directive registries
- `registry` — validate or export the directive and skill registries
- `snapshot` — compare compiled prompt outputs against expected fixtures

### 14.7 CI integration

A healthy Prompt DSL repository should support CI checks such as:

1. validate all `.pdsl` files
2. lint prompts, skills, and examples
3. compile core examples successfully
4. run snapshot tests on selected compiled outputs
5. fail on directive or schema drift

### 14.8 Recommended implementation order

The recommended order for implementation is:

1. `validate`
2. `lint`
3. `compile`
4. `test`
5. optional `format` and `graph`

This order gives the fastest path from specification to practical repo usability.

---

## 15. Suggested repo layout

A practical repo layout could look like this:

```text
prompt-dsl/
  README.md
  docs/
    Prompt-DSL-Codebook.md
    directive-registry.md
    examples/
      executive-research-brief.pdsl
      invoice-extraction.pdsl
      product-strategy-memo.pdsl
      task-execution-agent.pdsl
      deep-research-report.pdsl
  schemas/
    prompt-dsl.schema.json
    prompt-dsl.ast.schema.json
  skills/
    prompt/
      research_mode.pdsl
      citation_strict.pdsl
      executive_memo.pdsl
    script/
      pdf_to_parser.skill.yaml
      pdf_to_markdown.skill.yaml
    tool/
      web_search.skill.yaml
  scripts/
    validate.py
    lint.py
    compile.py
    test.py
    pdf_to_parser.py
  tests/
    valid/
    invalid/
    snapshots/
```

### 15.1 Repository roles

- `docs/` contains the human-facing specification and canonical examples
- `schemas/` contains machine-validation contracts
- `skills/` contains reusable capability bundles, split by prompt, script, and tool skill kinds
- `scripts/` contains the implementation layer for validation, linting, compilation, testing, and executable script-skill entrypoints
- `tests/` contains valid fixtures, invalid fixtures, and compiler snapshots

---

## 16. Roadmap

Recommended next steps for the project:

1. Define the formal JSON AST for Prompt DSL.
2. Publish a directive registry with versioned allowed tokens.
3. Build `validate`, `lint`, and `compile` as the core CLI surface.
4. Define skill packaging and resolution semantics, including root registries, inheritance, and executable skill metadata.
5. Define compilation targets, such as XML prompt contracts and runtime prompt objects.
6. Add a test suite with valid and invalid examples.
7. Add snapshot tests for compiled outputs.
8. Add migration guidance for smaller and larger models.
9. Add visual graph output for agents, state, and handoffs.
10. Add script-skill packaging conventions for entrypoints such as `pdf_to_parser`.

---

## 17. Final summary

Prompt DSL is a governed prompt authoring system for advanced AI workflows. It is designed to make prompts structured, reusable, verifiable, and execution-ready.

At its best, Prompt DSL turns prompt writing into:

- specification
- orchestration
- quality control
- reusable capability composition
- implementation-ready prompt infrastructure

That is the point of the language.
