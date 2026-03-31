---
title: "Workflow Agents"
path: "service/agents/README.md"
---

# Workflow Agents

Copyright: © 2026 Advanced Analytica Ltd. UK Company Registered No: 08793655. All rights reserved.

This folder contains the stage agents that make up the `svc-intelligent-pdf-atomiser` pipeline.

The workflow is orchestrated in order by [orchestrator.py](/Users/jbb/AI-Services/60-agent-services/svc-intelligent-pdf-atomiser/service/workflows/orchestrator.py). Each agent is responsible for one stage, writes a stage manifest, and produces artifacts that later agents depend on.

## How The Pipeline Flows

1. The pipeline starts with one input PDF and a `job_id`.
2. Each stage reads artifacts from the job checkpoint workspace under `runs/checkpoints/{job_id}/`.
3. Each stage writes outputs back into that governed checkpoint area.
4. A stage must finish successfully before the next one can run.
5. Later stages package, validate, and enrich the outputs from earlier ones.

## Agent By Agent

### Stage 0: Normalise

File: [stage_0_normalise.py](/Users/jbb/AI-Services/60-agent-services/svc-intelligent-pdf-atomiser/service/agents/stage_0_normalise.py)

What it does:
- normalises the input into a canonical workspace PDF path
- copies PDF inputs into `normalised/input.pdf`
- reserves the pre-ingest boundary for future non-PDF converters

Main outputs:
- `normalisation.json`
- `normalised/input.pdf`
- `stage_0_manifest.json`

Why it matters:
- gives the pipeline one stable input contract
- lets later stages read the normalized PDF instead of depending directly on the original source path

### Stage 1: Ingest

File: [stage_1_ingest.py](/Users/jbb/AI-Services/60-agent-services/svc-intelligent-pdf-atomiser/service/agents/stage_1_ingest.py)

What it does:
- inspects the source PDF
- records basic document metadata
- determines core document signals such as page count and text/image characteristics

Main outputs:
- `document_profile.json`
- `stage_1_manifest.json`

Why it matters:
- this is the foundation stage
- every later stage assumes the document was accepted and profiled here

### Stage 2: Screenshots

File: [stage_2_screenshots.py](/Users/jbb/AI-Services/60-agent-services/svc-intelligent-pdf-atomiser/service/agents/stage_2_screenshots.py)

What it does:
- renders one screenshot per page
- verifies that the expected page images exist

Main outputs:
- `screenshots/page_XX.png`
- `stage_2_manifest.json`

Why it matters:
- stage 3 uses these page images for LLM-first extraction

### Stage 3: Extract

File: [stage_3_extract.py](/Users/jbb/AI-Services/60-agent-services/svc-intelligent-pdf-atomiser/service/agents/stage_3_extract.py)

What it does:
- extracts page text, layout, and visual hints
- prefers OpenAI vision extraction when configured
- falls back to native PDF extraction when needed

Main outputs:
- `extracted/text_pages.json`
- `extracted/llm_pages/page_XX.json`
- `extracted/llm_pages/page_XX.response.json`
- `extracted/image_index.json`
- `stage_3_manifest.json`

Why it matters:
- this is the core atomisation step
- later stages rely on this extracted page structure

### Stage 4: Categorise

File: [stage_4_categorise.py](/Users/jbb/AI-Services/60-agent-services/svc-intelligent-pdf-atomiser/service/agents/stage_4_categorise.py)

What it does:
- classifies the document by primary job and document type
- uses rule-based categorisation first
- can refine broad categories with a smaller LLM pass

Main outputs:
- `categorisation.json`
- `classification/openai_categorisation.response.json` when used
- `stage_4_manifest.json`

Why it matters:
- categorisation controls downstream behavior
- stage 11 especially depends on the selected domain

### Stage 5: Images

File: [stage_5_images.py](/Users/jbb/AI-Services/60-agent-services/svc-intelligent-pdf-atomiser/service/agents/stage_5_images.py)

What it does:
- enriches the extracted image inventory
- generates metadata for image assets

Main outputs:
- `image_metadata/image_XXX.json`
- supporting image workspace artifacts
- `stage_5_manifest.json`

Why it matters:
- prepares images for naming, packaging, and downstream linking

### Stage 6: Naming

File: [stage_6_naming.py](/Users/jbb/AI-Services/60-agent-services/svc-intelligent-pdf-atomiser/service/agents/stage_6_naming.py)

What it does:
- assigns clean, stable filenames to extracted images
- builds a registry for image references

Main outputs:
- `image_registry.json`
- `named_images/...`
- `stage_6_manifest.json`

Why it matters:
- later markdown and package outputs depend on stable image names

### Stage 7: Markdown

File: [stage_7_markdown.py](/Users/jbb/AI-Services/60-agent-services/svc-intelligent-pdf-atomiser/service/agents/stage_7_markdown.py)

What it does:
- reconstructs the document into markdown
- uses extracted text and page structure
- inserts references to named images

Main outputs:
- `output.md`
- `stage_7_manifest.json`

Why it matters:
- this is the main human-readable atomised output

### Stage 8: Verify

File: [stage_8_verify.py](/Users/jbb/AI-Services/60-agent-services/svc-intelligent-pdf-atomiser/service/agents/stage_8_verify.py)

What it does:
- scores text, structure, and image placement quality
- validates the stage-11 brand graph when present
- aggregates token usage and estimated OpenAI cost

Main outputs:
- `accuracy_report.json`
- `accuracy_report.md`
- `stage_8_manifest.json`

Why it matters:
- provides the end-of-run QA signal
- gives cost and graph quality visibility

### Stage 9: CDN

File: [stage_9_cdn.py](/Users/jbb/AI-Services/60-agent-services/svc-intelligent-pdf-atomiser/service/agents/stage_9_cdn.py)

What it does:
- rewrites local image references to CDN paths when configured

Main outputs:
- `output_cdn.md`
- `stage_9_manifest.json`

Why it matters:
- prepares markdown for hosted or externally served assets

### Stage 10: Package

File: [stage_10_package.py](/Users/jbb/AI-Services/60-agent-services/svc-intelligent-pdf-atomiser/service/agents/stage_10_package.py)

What it does:
- gathers the main artifacts into an output package
- writes a zip bundle

Main outputs:
- `runs/outputs/{job_id}/package/...`
- `runs/outputs/{job_id}/{job_id}.zip`
- `stage_10_manifest.json`

Why it matters:
- creates the delivery-ready bundle

### Stage 11: Smart Entity Extraction

File: [stage_11_see.py](/Users/jbb/AI-Services/60-agent-services/svc-intelligent-pdf-atomiser/service/agents/stage_11_see.py)

What it does:
- extracts domain-aware entities from the atomised document
- uses OpenAI when available, with per-chunk fallback to heuristics
- builds brand-linked JSON-LD for `brand-book` documents

Main outputs:
- `entities.json`
- `brand_graph.jsonld` for brand documents
- `entity_extraction/openai_entities_XXX.parsed.json`
- `entity_extraction/openai_entities_XXX.response.json`
- `stage_11_manifest.json`

Why it matters:
- turns the document from reconstructed content into structured knowledge
- powers BrandoSchema-aligned brand graphs and future domain graphs

## Stage Dependencies

- Stage 0 must succeed before stage 1.
- Stage 1 must succeed before stage 2.
- Stage 2 must succeed before stage 3.
- Stage 3 feeds stages 4, 5, 7, and 11.
- Stage 4 provides the domain decision used by stage 11.
- Stage 5 and stage 6 prepare image outputs used in stage 7 and packaging.
- Stage 7 produces the markdown checked by stage 8 and rewritten by stage 9.
- Stage 10 packages the document outputs.
- Stage 11 enriches the package with structured entities and graph outputs.

## Operational Notes

- The orchestrator can run a subset of stages with `start_stage` and `end_stage`.
- `resume=True` skips already successful stages.
- Each stage writes a manifest so failures and partial runs are traceable.
- Stage 11 can be the most expensive stage after page extraction, especially on large brand books.
