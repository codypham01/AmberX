# 02 — BA Specification

**Product:** TA Candidate Scoring & Analytics Tool
**Document set:** Business Analyst / product specification — the "how it behaves and how it is built"
**Audience:** Product Owner, Engineering/Tech Lead, Data, Security & Legal, QA
**Status:** Draft v1.0
**Traces to:** [`01-User-Requirements/TA_Candidate_Scoring_Analytics_Tool_Requirements.md`](../01-User-Requirements/TA_Candidate_Scoring_Analytics_Tool_Requirements.md)

---

## What this folder is

The requirements documents state **what** the platform must do. This folder states **how the system behaves** to satisfy them: entities and fields, formulas, engine pipelines, AI request/response contracts, privacy controls, screen inventory, failure modes, and measurable success criteria.

It is deliberately implementation-shaped but not implementation-bound: no framework, hosting, or language decisions are made here except where a requirement forces one (for example, the Privacy Gate must be a server-side, non-bypassable component — that is a requirement, not a preference).

## File map

| # | File | Answers |
|---|---|---|
| 00 | [00-product-vision-and-scope.md](00-product-vision-and-scope.md) | What are we building, for whom, what is explicitly out of scope |
| 01 | [01-functional-architecture-overview.md](01-functional-architecture-overview.md) | What components exist and what each one owns |
| 02 | [02-data-model-spec.md](02-data-model-spec.md) | What entities, fields, and relationships the system stores |
| 03 | [03-scoring-and-weighting-engine-spec.md](03-scoring-and-weighting-engine-spec.md) | Exactly how a score, band, confidence, and coverage are computed |
| 04 | [04-claude-integration-spec.md](04-claude-integration-spec.md) | How the platform calls Claude: models, schemas, caching, batching, retries |
| 05 | [05-explainability-and-ai-output-contract-spec.md](05-explainability-and-ai-output-contract-spec.md) | Provenance, grounding, Why/Why-NOT, anti-hallucination controls |
| 06 | [06-privacy-anonymization-engine-spec.md](06-privacy-anonymization-engine-spec.md) | PII detection, redaction, Privacy Gate, pseudonymization, re-identification |
| 07 | [07-security-compliance-and-data-governance-spec.md](07-security-compliance-and-data-governance-spec.md) | Data classification, RBAC, retention, audit, legal posture |
| 08 | [08-analytics-and-reporting-spec.md](08-analytics-and-reporting-spec.md) | Metric definitions, funnel semantics, aggregation rules, exports |
| 09 | [09-ux-ui-and-screen-spec.md](09-ux-ui-and-screen-spec.md) | Screen inventory, states, and the UI invariants that are non-negotiable |
| 10 | [10-system-architecture-and-data-flow-spec.md](10-system-architecture-and-data-flow-spec.md) | End-to-end flow, deployment view, storage boundaries, async processing |
| 11 | [11-error-handling-and-edge-cases-spec.md](11-error-handling-and-edge-cases-spec.md) | Every failure mode worth designing for, and the required behavior |
| 12 | [12-success-metrics-and-kpis-spec.md](12-success-metrics-and-kpis-spec.md) | How we know it works — product, trust, and technical KPIs |
| 13 | [13-glossary.md](13-glossary.md) | Shared vocabulary across product, engineering, TA, and compliance |
| 14 | [14-talent-supply-and-jd-effectiveness-spec.md](14-talent-supply-and-jd-effectiveness-spec.md) | Where candidates come from by location, how hard a job is to fill, whether supply is rising, how JD wording relates to results, and the pre-posting JD Check |
| 15 | [15-cv-signals-and-hiring-outcome-spec.md](15-cv-signals-and-hiring-outcome-spec.md) | Which CV signals (content, presentation) go with interview and offer at equal score, and a fairness check on proxy signals (gaps, photo, employer brand); never feeds scores |

## Reading paths

| Role | Read in this order |
|---|---|
| Product Owner | 00 → 08 → 14 → 15 → 12 → 09 |
| Tech Lead / Architect | 01 → 10 → 02 → 03 → 04 → 06 |
| Backend engineer | 02 → 03 → 04 → 06 → 11 |
| Frontend engineer | 09 → 02 → 05 → 11 |
| Security / Legal / DPO | 06 → 07 → 05 → 14 §9, §11 → 15 §7, §9 |
| QA | 11 → 03 → 05 → 09 |

## Four architectural decisions that everything else depends on

These are settled. Changing any of them invalidates large parts of this folder.

| # | Decision | Consequence |
|---|---|---|
| **AD-1** | **The scoring engine, not the AI model, computes the final score.** Claude extracts and assesses evidence; the platform applies weights, mandatory rules, and bands deterministically. | Scores are reproducible and auditable; the same evidence with the same configuration always yields the same number. See [03](03-scoring-and-weighting-engine-spec.md). |
| **AD-2** | **The Privacy Gate sits between parsing and AI processing, server-side, and cannot be bypassed.** No CV content reaches Claude until anonymization is validated. | The AI layer only ever receives an anonymized `AI_CV` keyed by a pseudonymous Candidate ID. See [06](06-privacy-anonymization-engine-spec.md). |
| **AD-3** | **Every AI output is a validated structured object, never free text parsed by hand.** Claude responses are constrained by JSON Schema and validated before use. | Malformed or hallucinated outputs are a caught error, not corrupted data. See [04](04-claude-integration-spec.md), [05](05-explainability-and-ai-output-contract-spec.md). |
| **AD-4** | **Provenance is a stored field, not a UI style.** Every fact carries `cv_explicit` / `ai_inferred` / `missing`. | A UI change can never silently present an inference as a confirmed fact. See [05](05-explainability-and-ai-output-contract-spec.md). |

## Conventions used in this folder

| Convention | Meaning |
|---|---|
| `SPEC-<AREA>-###` | A specification statement that engineering must satisfy |
| `snake_case` | Field and enum naming convention for all stored data and API payloads |
| ISO 8601 / UTC | All timestamps stored and transmitted in UTC, rendered in the user's timezone |
| Money/rates | Percentages stored as decimals 0–100 (not 0–1), rounded for display only |
| "must" / "must not" | A hard requirement; a violation is a defect |
| "should" | A strong default; deviation requires a recorded design decision |
