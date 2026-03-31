---
title: "Service AGENTS.md"
path: "service/AGENTS.md"
---
# Service AGENTS.md

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This file narrows the root repo contract for code under `service/`.

## Directory meanings

- `service/workflows/` orchestrates the end-to-end assessment flow
- `service/state/` manages filesystem state, manifests, and resumability helpers
- `service/models/` defines typed runtime and artifact models
- `service/logging/` centralizes logging setup
- `service/agents/` will hold stage-agent implementations as they are added
- `service/prompts/` will hold durable prompt contracts
- `service/adapters/` will hold provider integrations
- `service/core/` will hold reusable business logic that should not depend on orchestration
- `service/api/` is reserved for a future service boundary if needed

## Current implementation rule

Until the full workflow exists, keep the checked-in code focused on scaffold-safe utilities:

- runtime configuration loading
- path construction
- run workspace bootstrapping
- logging setup
- manifest writing

Do not add stage-specific agent logic outside the governed directory meanings above.
