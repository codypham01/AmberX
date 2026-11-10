# 01 — User Requirements

**Product:** TA Candidate Scoring & Analytics Tool
**Document set:** User / business requirements — the "what and why", in business language
**Status:** Baseline approved as the requirement of record

---

## Contents

| File | What it is |
|---|---|
| [TA_Candidate_Scoring_Analytics_Tool_Requirements.md](TA_Candidate_Scoring_Analytics_Tool_Requirements.md) | **The requirement of record.** Full product & functional requirements: FR-001–FR-019, privacy/PII requirements (§38–66), NFRs, role matrix, business metrics, MVP scope, FR-020–FR-022 talent supply, hiring difficulty and JD effectiveness (§71–73), and FR-023–FR-024 CV signals, hiring outcome and presentation-bias check (§74–75), all added 2026-11-09 |
| TA_Candidate_Scoring_Analytics_Tool_Requirements.pdf | PDF rendering of the same document. **Stale since 2026-11-09:** it does not include §71–73, the Phase 2 additions in §68, or the place-of-origin category in §45. Regenerate before sharing |
| [00-overview-and-personas.md](00-overview-and-personas.md) | Companion: personas, guiding principles, and the positioning statements the specification is built on |

## How this folder relates to the specification

| This folder answers | [`../02-BA-Specification`](../02-BA-Specification) answers |
|---|---|
| What must the product do, and why | How the system behaves to do it |
| Who uses it and what they need | What entities, formulas, contracts, and screens deliver that |
| What is in and out of scope | What the failure modes, controls, and measurable targets are |

The specification does not restate these requirements — it traces to them. Where the specification adds something the requirement document does not state (Confidence Score and Evidence Coverage, provenance labelling, the deduplication area, the "Why NOT" framing, fairness and localization NFRs), that addition is called out in the relevant spec file.

## Guiding principles

These govern every requirement and every specification decision. A design that conflicts with one of them is a defect, not a trade-off.

1. **AI proposes, the recruiter disposes** — no AI output shortlists, rejects, or hides a candidate without a human action.
2. **Privacy before intelligence** — no candidate content reaches the AI layer until the Privacy Gate has confirmed anonymization.
3. **Every score must be explainable** — criterion → weight → evidence → contribution, with confidence and evidence coverage.
4. **Provenance is labelled, never blended** — CV-explicit, AI-inferred, or missing.
5. **Configurability over hard-coding** — criteria, weights, rules, bands, and privacy rules are data.
6. **Missing data means "validate", not "reject."**
7. **The scoring engine owns the score, not the AI model.**
8. **Personal characteristics never influence a score.**

Full detail: [00-overview-and-personas.md](00-overview-and-personas.md).

## ID conventions used across both folders

| Prefix | Meaning |
|---|---|
| `FR-###` | Functional requirement (requirement document) |
| `NFR-###` | Non-functional requirement |
| `BR-PII-###` | Critical privacy business rule |
| `AC-PII-###` | Privacy acceptance criterion |
| `SPEC-<AREA>-###` | Specification statement engineering must satisfy ([`../02-BA-Specification`](../02-BA-Specification)) |
| `INV-<AREA>-##` | Data invariant that must always hold |
