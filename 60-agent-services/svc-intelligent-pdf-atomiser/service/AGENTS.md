---
title: "AGENTS.md — PDF Intelligence Workflow"
path: "service/AGENTS.md"
---
# AGENTS.md — PDF Intelligence Workflow

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

## Purpose

This directory implements the PDF intelligence pipeline.

The workflow ingests a PDF, analyzes its structure, renders screenshots, extracts text and images, classifies the document, enriches image metadata, reconstructs markdown, verifies reconstruction accuracy, optionally rewrites image URLs to CDN paths, and packages all outputs.

This file defines the local operating contract for this workflow.

## Scope

This file applies to everything under:

```text
/service/
```

In this repository, `./service/` is the service root for the PDF intelligence pipeline.

It extends the root `AGENTS.md` with workflow-specific rules, artifacts, and stage contracts.

## Workflow role

This is a staged automation workflow.

It should contain:

- orchestration logic for the PDF pipeline
- stage implementations
- prompts specific to this workflow
- schemas for manifests and outputs
- tests and fixtures for supported PDF types
- packaging and export logic

It should not become:

- a generic OCR toolkit
- a shared utilities dumping ground
- a general image-processing service
- a storage location for one-off outputs
- an unrelated research sandbox

## Workflow summary

The pipeline has 12 explicit stages:

1. Input normalization
2. PDF ingestion and structure analysis
3. Screenshot generation
4. LLM text and image extraction
5. Document categorization
6. Detailed image processing
7. Image naming and standardization
8. Markdown reconstruction
9. Accuracy verification
10. CDN URL rewriting
11. Packaging and storage
12. Smart entity extraction

Do not collapse these stages into a monolith without preserving stage-level observability, manifests, and testability.

## Global conventions

- intermediate artifacts live in `runs/checkpoints/{job_id}/`
- final outputs live in `runs/outputs/{job_id}/` or configured storage
- persistent logs live in `runs/logs/{job_id}/pipeline.log`
- every stage writes `stage_{n}_manifest.json`
- the orchestrator must validate the previous stage manifest before running the next stage
- structured artifacts should be schema-backed
- image filenames must be deterministic
- markdown reconstruction must preserve structure as faithfully as practical
- no local OCR engine should be introduced unless explicitly requested

## Canonical state objects

The workflow should use explicit state objects:

- `input_pdf`
- `document_profile`
- `screenshots`
- `extracted_text`
- `raw_images`
- `image_index`
- `document_category`
- `image_metadata`
- `image_registry`
- `reconstructed_markdown`
- `accuracy_report`
- `cdn_markdown`
- `final_package`

If you introduce new state, document it and define the schema where appropriate.

## Stage contracts

### Stage 1 — PDF ingestion and structure analysis

Script:
- `agents/stage_1_ingest.py`

Input:
- `source.pdf`

Output:
- `stage_1_manifest.json`

Responsibilities:
- inspect PDF structure using a PDF-native library
- determine whether the document is text-native, scanned, mixed, or image-heavy
- detect whether embedded or extractable images are present
- record structural metadata for downstream routing

Minimum output fields:
- `has_extractable_images`
- `has_embedded_images`
- `is_scanned`
- `page_count`
- `file_size_kb`
- `pdf_version`

### Stage 2 — Screenshot generation

Script:
- `agents/stage_2_screenshots.py`

Input:
- `source.pdf`
- `stage_1_manifest.json`

Output:
- `screenshots/page_01.png` through `screenshots/page_NN.png`
- `stage_2_manifest.json`

Responsibilities:
- render one PNG per page
- preserve page order and page dimensions
- generate screenshots suitable for downstream multimodal extraction and verification

### Stage 3 — LLM text and image extraction

Script:
- `agents/stage_3_extract.py`

Input:
- screenshots
- source PDF
- stage 1 manifest

Output:
- `extracted/text_pages.json`
- `extracted/images/`
- `extracted/image_index.json`
- `stage_3_manifest.json`

Responsibilities:
- extract text while preserving structure as faithfully as practical
- identify all images on each page
- assign image type hints
- use direct PDF image extraction where possible
- otherwise crop from screenshots using extracted positions

Rules:
- do not use local OCR fallback
- if LLM JSON is malformed, attempt one repair pass before failing
- this stage may run per page in parallel

### Stage 4 — Document categorization

Script:
- `agents/stage_4_categorise.py`

Input:
- `extracted/text_pages.json`

Output:
- `categorisation.json`
- `stage_4_manifest.json`

Responsibilities:
- assign primary document type
- assign sub-categories
- detect major sections and page ranges
- capture issuing body if inferable
- record confidence

Minimum output fields:
- `primary_type`
- `sub_categories`
- `document_title`
- `issuing_body`
- `detected_sections`
- `confidence`

### Stage 5 — Detailed image processing

Script:
- `agents/stage_5_images.py`

Input:
- extracted images
- image index
- categorisation

Output:
- `image_metadata/{image_id}.json`
- `stage_5_manifest.json`

Responsibilities:
- generate image metadata
- describe title, description, keywords, type, page, and section
- for charts, diagrams, and tables, attempt structured data extraction where feasible

Rules:
- one metadata JSON per image
- this stage may run per image in parallel

### Stage 6 — Image naming and standardization

Script:
- `agents/stage_6_naming.py`

Input:
- image metadata
- categorisation
- extracted images

Output:
- `named_images/`
- `image_registry.json`
- `stage_6_manifest.json`

Responsibilities:
- rename images using the canonical naming pattern
- generate deterministic slugs
- write the canonical image registry for downstream use

Filename pattern:

```text
{doc_id}__page_{nn}__{type}__{section-slug}__{descriptor-slug}.{ext}
```

### Stage 7 — Markdown reconstruction

Script:
- `agents/stage_7_markdown.py`

Input:
- extracted text
- image registry
- image metadata
- categorisation
- screenshots

Output:
- `output.md`
- `stage_7_manifest.json`

Responsibilities:
- reconstruct the document as markdown
- preserve headings, lists, tables, and section order
- embed images at original or best-estimated positions
- use local image paths from the image registry

### Stage 8 — Accuracy verification

Script:
- `agents/stage_8_verify.py`

Input:
- `output.md`
- screenshots
- extracted text

Output:
- `accuracy_report.json`
- `accuracy_report.md`
- `stage_8_manifest.json`

Responsibilities:
- compare reconstructed markdown against screenshots
- score text fidelity, image placement, and structural preservation
- flag missing text, misplaced images, broken structure, and obvious hallucinations

Rules:
- produce both machine-readable and human-readable reports

### Stage 9 — CDN URL rewriting

Script:
- `agents/stage_9_cdn.py`

Input:
- `output.md`
- `image_registry.json`
- `config/cdn.json`

Output:
- `output_cdn.md`
- `stage_9_manifest.json`

Responsibilities:
- rewrite local image paths to CDN URLs when enabled
- leave markdown unchanged when disabled
- log substitutions in the stage manifest

### Stage 10 — Packaging and storage

Script:
- `agents/stage_10_package.py`

Input:
- outputs from stages 1–9
- `config/output.json`

Output:
- packaged result under configured output mode
- `pipeline_log.json`
- `stage_10_manifest.json`

Responsibilities:
- assemble the final artifact bundle
- include all required outputs
- emit a manifest of included files and stage outputs
- optionally zip the bundle
- optionally copy to directory storage
- clean temporary workspace only after successful completion

## Required final artifacts

The final package should include:

- original PDF
- `output.md`
- `output_cdn.md`
- `named_images/`
- `image_metadata/`
- `categorisation.json`
- `accuracy_report.md`
- `accuracy_report.json`
- `image_registry.json`
- `pipeline_log.json`

## Failure handling

- if a stage fails, do not continue silently
- write a failed or partial manifest with error details
- retry only transient failures according to config
- stop the pipeline if a stage cannot be repaired automatically
- downstream stages must not run against invalid or missing manifests
- low-confidence outputs must be recorded explicitly

## Idempotency and resume rules

- re-running a stage for the same `job_id` should safely refresh that stage’s outputs
- the orchestrator must validate the last successful manifest before resuming
- stale artifacts must not be assumed valid without manifest checks
- packaging must reflect the final validated state of the job

## Schemas

Structured outputs should be backed by schemas under:

```text
/schemas/
```

Recommended schema files:

- `stage_1_manifest.schema.json`
- `stage_2_manifest.schema.json`
- `stage_3_manifest.schema.json`
- `categorisation.schema.json`
- `image_metadata.schema.json`
- `image_registry.schema.json`
- `accuracy_report.schema.json`

If a schema changes, update:

- producers
- consumers
- tests
- fixtures
- this file if behavior changed

## Local repo layout

Preferred structure:

```text
/
├── service/
│   ├── AGENTS.md
│   ├── agents/
│   ├── workflows/
│   ├── state/
│   ├── core/
│   ├── adapters/
│   └── logging/
├── config/
├── schemas/
├── scripts/
├── tests/
└── runs/
    ├── checkpoints/
    ├── logs/
    ├── manifests/
    └── outputs/
```

## Testing expectations

This workflow should include:

- unit tests for each stage
- integration tests for the end-to-end pipeline
- representative PDF fixtures for:
  - text-native PDFs
  - scanned PDFs
  - mixed PDFs
  - PDFs with embedded extractable images
  - PDFs with charts, tables, or diagrams
- golden fixtures where practical for manifests, markdown, and metadata

When stage contracts change, update tests and fixtures.

## Repo boundaries

Keep in this workflow:

- orchestration logic
- stage implementations
- workflow-specific prompts
- workflow schemas
- workflow tests
- packaging logic

Move out of this workflow if it becomes:

- a reusable shared library
- a standalone service with its own lifecycle
- a general standard or specification
- a separate evaluation framework with independent ownership

## Completion checklist

Before finalizing a meaningful workflow change, confirm:

- stage boundaries are still clear
- stage inputs and outputs are still correct
- manifests remain valid
- schemas were updated if needed
- downstream dependencies still resolve
- tests were updated where needed
- markdown reconstruction still works
- accuracy verification still produces both outputs
- packaging still includes all required artifacts
- this file still matches the real workflow

## If the workflow structure changes

If you add, remove, split, or merge a stage:

- update this file
- update the local README
- update orchestration logic
- update manifests and schemas
- update tests and fixtures
- update final packaging logic
