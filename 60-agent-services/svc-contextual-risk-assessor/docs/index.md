---
title: "Documentation Index"
path: "docs/index.md"
---
# Documentation Index

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This directory holds durable human-facing documentation for `svc-contextual-risk-assessor`.

## Current state

The repository is now `scaffold-first` rather than documentation-only. A minimal runnable bootstrap flow exists and the docs should describe the checked-in scaffold as it grows into the full assessment service.

## What exists now

- the root [README.md](/Users/jbb/AI-Services/60-agent-services/svc-contextual-risk-assessor/README.md) defines the repo purpose, checked-in scaffold, runtime layout, and bootstrap command
- the root [AGENTS.md](/Users/jbb/AI-Services/60-agent-services/svc-contextual-risk-assessor/AGENTS.md) defines the repo-wide operating contract, workflow rules, and runtime governance
- [service/AGENTS.md](/Users/jbb/AI-Services/60-agent-services/svc-contextual-risk-assessor/service/AGENTS.md) narrows the contract for code under `service/`
- [scripts/run_assessment.py](/Users/jbb/AI-Services/60-agent-services/svc-contextual-risk-assessor/scripts/run_assessment.py) initializes a governed assessment workspace and performs Stage `0A` intake when an input directory is supplied
- [service/workflows/bootstrap.py](/Users/jbb/AI-Services/60-agent-services/svc-contextual-risk-assessor/service/workflows/bootstrap.py) creates the starter run manifest, status file, and assumptions log
- [service/workflows/intake.py](/Users/jbb/AI-Services/60-agent-services/svc-contextual-risk-assessor/service/workflows/intake.py) validates supported source files and copies them into the run-scoped `intake/` directory
- [service/models/runtime.py](/Users/jbb/AI-Services/60-agent-services/svc-contextual-risk-assessor/service/models/runtime.py) defines runtime configuration and assessment path models
- [service/state/filesystem.py](/Users/jbb/AI-Services/60-agent-services/svc-contextual-risk-assessor/service/state/filesystem.py) creates the standard `runs/` directory structure and writes persisted artifacts
- [service/logging/runtime.py](/Users/jbb/AI-Services/60-agent-services/svc-contextual-risk-assessor/service/logging/runtime.py) configures predictable console and file logging
- [compliance.latest.json](/Users/jbb/AI-Services/60-agent-services/svc-contextual-risk-assessor/compliance.latest.json) mirrors the latest governance and verification status for quick inspection

## Runtime documentation

The current scaffold creates these runtime artifacts for each `assessment_id`:

- `runs/checkpoints/<assessment_id>/` for stage working state
- `runs/checkpoints/<assessment_id>/intake/` for copied source documents accepted during Stage `0A`
- `runs/checkpoints/<assessment_id>/intake/manifest.json` for intake validation results
- `runs/logs/<assessment_id>/pipeline.log` for persistent run logging
- `runs/manifests/<assessment_id>.json` for the run manifest
- `runs/checkpoints/<assessment_id>/status.json` for stage status
- `runs/checkpoints/<assessment_id>/assumptions_log.md` for assumption tracking
- `runs/outputs/<assessment_id>/` as the future home for investor and portfolio deliverables
- `runs/manifests/compliance.latest.json` plus timestamped `compliance-*.json` snapshots for governance history

The current CLI executes workspace initialization plus Stage `0A` intake. Stages `0B` through `6` are still pending.

## Documentation priorities

The next high-value docs to add here are:

- workflow stage specifications
- bootstrap manifest and status schema notes
- artifact schemas and examples
- operator runbooks
- output interpretation guides

## Documentation rules

- keep this index aligned with the actual checked-in scaffold
- when new operator docs, workflow docs, or schema notes are added under `docs/`, link them here in the same change
- if the bootstrap CLI or run artifact layout changes, update this page along with the root README and AGENTS files
