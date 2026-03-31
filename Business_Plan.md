# Advanced Analytica
## Business Plan: The Intelligent Business Operating Model

**Confidential — Advanced Analytica Limited**
**Version 2.0 | March 2026**

---

## Executive Summary

Advanced Analytica has developed a proprietary consulting methodology and supporting toolset that compresses what traditionally takes four to six months and costs upwards of £250,000 into a six-week engagement delivered at a third of the cost.

The offering is built around the **Intelligent Business Operating Model (IBOM)** — a six-stage lifecycle framework for transforming an organisation's unstructured domain knowledge into a structured, machine-readable vocabulary that powers AI-driven entity extraction, categorisation, and knowledge graph systems.

At the heart of the IBOM is the **Core Definition Engine (CDE)** — Advanced Analytica's publicly published canonical vocabulary framework and the authoritative reference layer for building **Master Domain Vocabularies** across specific domains and industry sectors.

Client engagements typically begin with Brand as the first domain implementation, because brand underpins every business function. From there, the engagement expands into whichever specialist domains the client requires — Marketing, Legal, HR, Risk, and others.

Each engagement produces a **Client Extension Vocabulary (CEV)**: a private, proprietary vocabulary built from the client's own documents using Advanced Analytica's intelligent processing pipeline, derived from and linked back to the relevant **Master Domain Vocabulary** within the CDE.

The result is a client-owned, LLM-ready knowledge infrastructure — published on a private documentation site, version-controlled in a private GitHub repository, and backed by domain-specific AI agents exposed through a Model Context Protocol (MCP) server.

**Key financial indicators (Year 1 target):**

| Metric | Value |
|---|---|
| Revenue per engagement | £80,000 – £110,000 |
| Engagements per consultant per year | 5 – 6 |
| Year 1 revenue (1 consultant) | £400,000 – £660,000 |
| Year 2 revenue (3 consultants) | £1,200,000 – £1,980,000 |
| Comparable Big Four cost | £250,000 – £450,000 per engagement |
| Client saving vs. Big Four | ~67% |

Advanced Analytica is positioned to lead a new category: **AI-assisted consultancy**, that combines proprietary tooling, published open standards, and deep domain expertise to deliver enterprise-grade AI infrastructure at mid-market speed and cost.

---

## The Problem

Organisations hold vast amounts of domain knowledge locked inside unstructured documents — brand guidelines, policy manuals, product specifications, regulatory frameworks, compliance documentation etc. This knowledge is inaccessible to AI systems without significant manual effort to structure, codify, and link it.

The current approaches to solving this problem are broken in three ways:

**1. Traditional consulting is too slow and too expensive.**
Big Four and specialist consultancies charge £2,000–£3,000 per day for senior knowledge architects. A full knowledge engineering engagement runs four to six months and costs £250,000–£450,000. Most organisations cannot afford this, and those that can wait months for a result.

**2. Off-the-shelf AI tools are too generic.**
General-purpose LLMs and "upload-and-go" tools have no understanding of proprietary domain terminology. They do not know what a specific brand's primary colour means in the context of that brand's identity system, or what "primary endpoint" means in the context of a specific clinical trial. Without a domain-specific vocabulary, extraction is unreliable, inconsistent, and untrustworthy.

**3. There is no published standard for domain-specific vocabularies.**
There is no open, machine-readable framework that organisations can use to structure their domain knowledge in a way that LLMs can reliably reference, traverse, and reason about. The Data Privacy Vocabulary (DPV) and Schema.org exist for their specific domains. Nothing equivalent exists for brand, business operations, or the hundreds of other specialist domains that need this infrastructure.

**The result**: most organisations cannot benefit from AI-powered knowledge extraction at the domain level because the foundational vocabulary layer does not exist, and building it manually is prohibitively expensive.

---

## The Solution

### The Intelligent Business Operating Model

Advanced Analytica's Intelligent Business Operating Model is a six-stage lifecycle framework that takes an organisation from raw documents to a fully operational AI knowledge infrastructure.

```
Stage 1: Business Case
Stage 2: Data Understanding
Stage 3: Knowledge Engineering        ← feedback loop with Stage 2
Stage 4: Knowledge Storage
Stage 5: Agent Building
Stage 6: Agents & MCP Integration
```

The lifecycle is iterative. Stages 2 and 3 operate in a feedback loop. As knowledge is engineered, new understanding of the data emerges, which refines the vocabulary. Once validated, the pipeline is automated: new document versions are ingested, processed, and used to update the knowledge graph with minimal manual intervention.

---

### Stage 1: Business Case

Scoping the engagement. Understanding the client's domain, their documents, their use cases, and the AI outcomes they need. Defining the business case and success criteria.

---

### Stage 2: Data Understanding

Auditing the client's documents. Understanding structure, quality, language patterns, and terminology. Identifying the core entities, properties, and relationships that exist in the data. This stage feeds directly into Stage 3 and is revisited iteratively.

---

### Stage 3: Knowledge Engineering

The core of the IBOM. Advanced Analytica's intelligent processing pipeline ingests the client's documents — typically PDF brand guidelines, policy documents, regulations, or domain manuals — and uses LLM intelligence to extract, categorise, and structure terminology into a **Client Extension Vocabulary (CEV)**.

Every CEV engagement begins with the **Brand Definition Vocabulary (BDV)** as the starting domain, establishing brand concepts, entities, and relationships first. From there, the vocabulary expands into additional domains — Marketing, HR, Risk, R&D, Legal — as the client's needs grow. All domain vocabularies are structured under the **Core Definition Engine (CDE)** framework.

The CEV is structured according to a schema pattern derived from the Data Privacy Vocabulary (DPV) standard:

- **Concepts** — top-level domain entities (e.g. Typography, Logo, Colour Palette)
- **Classes** — properties belonging to each concept (e.g. Primary Font, Brand Red, Clear Space)
- **Relationships** — how concepts and classes link to each other
- **Provenance** — every CEV entry links back to the canonical **Master Domain Vocabulary** within the CDE

This stage, which would take four to eight weeks at a traditional consultancy, is compressed to **five working days** using Advanced Analytica's proprietary tooling built in an integrated development environment.

---

### Stage 4: Knowledge Storage

The validated CEV is stored in a **knowledge graph** using a graph query language designed for property graph databases. The knowledge graph captures entities, relationships, and constraints in a form that AI agents can query, traverse, and reason about. This is the client's proprietary data asset — version-controlled in a private and secure repository and documented on a private site that links back to the public CDE.

---

### Stage 5: Agent Building

Domain-specific AI agents are built and calibrated against the client's CEV and knowledge graph. Agents handle entity recognition, extraction, categorisation, linking, and output — producing structured JSON and atomised matrix files from unstructured source documents. Agents are tuned to the client's specific language, terminology, and usage patterns.

---

### Stage 6: Agents & MCP Integration

An **MCP (Model Context Protocol) server** is built and deployed on top of the client's agents. This exposes the client's domain knowledge infrastructure as a standardised interface that can be plugged into any LLM system of their choice — Claude, GPT-4, Gemini, or proprietary models. The client's chosen AI systems can now query their domain vocabulary in real time during live conversation with AI.

---

### The Vocabulary Infrastructure

**Core Definition Engine (CDE) — Advanced Analytica's public layer**

Published openly on MkDocs, structured according to Data Privacy Vocabulary (DPV) conventions, and freely available as an open standard. The CDE is the umbrella framework covering all domains. Advanced Analytica's first published implementation is the **Brand Definition Vocabulary (BDV)**, which defines canonical brand concepts, entities, and relationships. Additional Master Domain Vocabularies — covering business integrity, agronomy, HR, and others — are under development as the framework matures. Like Schema.org, the CDE is publicly accessible, citable, and designed for machine consumption.

**Client Extension Vocabulary (CEV) — The client's private layer**

Each client's CEV is derived from the relevant Master Domain Vocabulary within the CDE, customised to their specific terminology and usage patterns, and privately held. Advanced Analytica retains a copy in a private GitHub repository. The client owns their vocabulary; Advanced Analytica holds the master reference. Engagements typically begin with the Brand Definition Vocabulary as the first domain, then extend outward as needed.

> **The CDE is the hook. The CEV is the contract.**

---

## Competitive Landscape

No direct competitors have been identified offering this specific combination of capabilities in the UK market.

| Competitor Type | Examples | Gap |
|---|---|---|
| Big Four consultancies | EY, Deloitte, KPMG, PwC | Offer AI strategy and knowledge management, but no proprietary vocabulary tooling. Six months, £250k+. |
| AI consultancies | Bell Integration, Chilliapple, iwantmore.ai | Generalist AI implementation. Not domain-vocabulary specialists. |
| Knowledge management firms | Knoco, Capita | KM strategy and tooling, but not LLM-ready vocabulary infrastructure. |
| Knowledge graph platforms | Metaphacts, Neo4j | Technology platforms, not consultancy services. Require significant in-house expertise. |
| Open standards bodies | W3C, Schema.org, DPV | Standards, not services. No implementation consultancy. |

**Advanced Analytica's defensible advantages:**

- Proprietary tooling built and owned in-house — not replicable without significant investment
- Published CDE framework establishes thought leadership and creates network effects across all domains
- DPV-structured approach is academically grounded and standards-aligned
- Five-day knowledge engineering delivery is a structural cost advantage
- Private CEV and private GitHub retention protects IP from large enterprise appropriation
- MCP integration capability is a forward-looking differentiator as LLM ecosystems mature

---

## Business Model & Pricing

### Engagement Structure

Each engagement follows the six-stage IBOM lifecycle and is delivered over six weeks.

| Stage | Duration | Deliverable |
|---|---|---|
| Business Understanding | 2–3 days | Scoping document, use case brief |
| Data Understanding | 3–5 days | Document audit, terminology inventory |
| Knowledge Engineering | 5 days | Client Extension Vocabulary (CEV) |
| Knowledge Storage | 5–7 days | Knowledge graph, Cypher queries, pipeline |
| Agent Building | 5–7 days | Domain-specific AI agents |
| MCP Integration | 3–5 days | MCP server, LLM integration |

### Pricing

| Engagement Size | Client Type | Fee Range |
|---|---|---|
| Standard | SME, focused domain (e.g. brand guidelines) | £80,000 – £110,000 |
| Extended | Mid-market, broader domain | £110,000 – £160,000 |
| Enterprise | Large organisation, multi-domain | £160,000 – £220,000 |

### Comparable Big Four Cost

A Big Four firm delivering the equivalent work would charge:

| Stage | Big Four Cost |
|---|---|
| Business Understanding | £20,000 – £30,000 |
| Data Understanding | £30,000 – £45,000 |
| Knowledge Engineering | £80,000 – £160,000 |
| Knowledge Storage | £30,000 – £60,000 |
| Agent Building | £40,000 – £80,000 |
| MCP Integration | £20,000 – £40,000 |
| **Total** | **£220,000 – £415,000** |

Advanced Analytica delivers the same outcome at **£80,000 – £110,000** — approximately one third of the cost.

### Ongoing Revenue

Each engagement can generate ongoing revenue through:

- Vocabulary maintenance and extension (annual retainer)
- Additional domain vocabulary builds
- Agent updates and retraining as client documents evolve
- MCP server hosting and monitoring

---

## Go-to-Market Strategy

### Target Segments

**Primary: Mid-market brands with complex brand governance needs**
Organisations with established brand guidelines, multiple markets, and inconsistent application of brand standards. They need AI-powered brand compliance tools but cannot afford Big Four fees.

**Secondary: Regulated industries with domain-specific terminology**
Legal, financial services, healthcare, agronomy. High-value documents, high cost of mis-extraction, strong appetite for structured knowledge infrastructure.

**Tertiary: Enterprise organisations seeking AI implementation at scale**
Larger organisations that have AI strategies in place but lack the domain vocabulary layer to make them effective.

### Go-to-Market Motion

1. **Publish the CDE publicly** — establish thought leadership and create an inbound signal. Organisations searching for domain vocabulary standards will find Advanced Analytica. The BDV is the first published Master Domain Vocabulary under the CDE umbrella.

2. **Content and community** — publish articles on knowledge engineering, DPV-structured vocabularies, and LLM extraction on LinkedIn and relevant forums. Position the IBOM as a methodology, not just a service.

3. **Pilot engagements** — land two to three pilot clients in Year 1 to build case studies. Prioritise clients with clear before/after evidence (extraction accuracy, compliance rates, time saved).

4. **Referral and network** — the brand and marketing agency community is well-networked. One successful CEV build leads to referrals across the agency's client base.

5. **Partnership** — identify MkDocs, Neo4j, and MCP ecosystem partners for co-marketing and integration referrals.

### Positioning Statement

> Advanced Analytica builds the AI knowledge infrastructure that makes your domain intelligible to machines. In six weeks, for a third of the cost.

---

## Financial Projections

### Assumptions

- Year 1: 1 senior consultant (founder-led)
- Year 2: 3 consultants
- Year 3: 6 consultants
- Average engagement fee: £95,000 (midpoint of £80,000–£110,000)
- Engagements per consultant per year: 5–6
- Tooling costs: largely sunk (already built)

### Revenue Projections

| Year | Consultants | Engagements | Revenue (Low) | Revenue (High) |
|---|---|---|---|---|
| Year 1 | 1 | 5–6 | £400,000 | £660,000 |
| Year 2 | 3 | 15–18 | £1,200,000 | £1,980,000 |
| Year 3 | 6 | 30–36 | £2,400,000 | £3,960,000 |

### Cost Structure

| Cost | Year 1 | Year 2 | Year 3 |
|---|---|---|---|
| Salaries (consultants) | £80,000 | £240,000 | £480,000 |
| Tooling & infrastructure | £10,000 | £15,000 | £25,000 |
| Marketing & content | £15,000 | £25,000 | £40,000 |
| Legal & compliance | £5,000 | £8,000 | £10,000 |
| Overheads | £10,000 | £20,000 | £35,000 |
| **Total costs** | **£120,000** | **£308,000** | **£590,000** |

### Profitability

| Year | Revenue (Mid) | Costs | Operating Profit | Margin |
|---|---|---|---|---|
| Year 1 | £530,000 | £120,000 | £410,000 | 77% |
| Year 2 | £1,590,000 | £308,000 | £1,282,000 | 81% |
| Year 3 | £3,180,000 | £590,000 | £2,590,000 | 81% |

Strong margins are achievable because the tooling is already built. The primary cost is consultant time. As the team grows, margins remain high because each consultant operates with the same tooling leverage.

---

## Execution Plan

### Next 90 Days

**Month 1: Foundation**
- Publish the Core Definition Engine (CDE) on MkDocs — starting with the Brand Definition Vocabulary (BDV) as the first Master Domain Vocabulary
- Publish the CEV schema documentation
- Set up private GitHub repository structure for client CEV storage
- Finalise the IBOM methodology documentation
- Identify three target pilot clients

**Month 2: Pipeline**
- Begin outreach to pilot client targets
- Publish first thought leadership content (LinkedIn, blog) positioning the IBOM and CDE framework
- Refine the intelligent processing pipeline against a sample domain document
- Validate the six-stage delivery timeline against a real document set

**Month 3: First Engagement**
- Land first paid engagement
- Deliver Stages 1–3 (Business Understanding, Data Understanding, Knowledge Engineering) within the five-day knowledge engineering target
- Produce first client CEV and MkDocs documentation site
- Document case study metrics for future marketing

### 12-Month Milestones

| Milestone | Target |
|---|---|
| CDE (BDV) published publicly | Month 1 |
| First paid engagement signed | Month 3 |
| First full IBOM delivery completed | Month 4 |
| First case study published | Month 5 |
| Second engagement signed | Month 4–5 |
| First consultant hired | Month 6–8 |
| Five engagements completed | Month 12 |
| Year 1 revenue target achieved | Month 12 |

---

## Summary

Advanced Analytica has built something genuinely differentiated: a proprietary methodology, a published open standard, and an intelligent toolset that together compress enterprise-grade AI knowledge engineering from six months to six weeks, at a third of the cost.

The Intelligent Business Operating Model is not a theory. The tooling exists. The framework is designed. The Core Definition Engine is being published — starting with the Brand Definition Vocabulary as the first Master Domain Vocabulary. The first engagements are ready to begin.

The market is large, underserved, and moving fast. Organisations across every domain need this infrastructure. Advanced Analytica is positioned to lead this space.

---

*© 2026 Advanced Analytica Limited. All rights reserved. Confidential