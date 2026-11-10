# 04 — AI/ML & Explainability Spec

## Purpose

How JoSe's AI components (JD parsing, CV parsing, semantic matching, summary/explanation generation) are expected to behave, and the guardrails that keep every output explainable and provenance-labeled.

## AI capabilities inventory

| Capability | Model type (indicative) | Output must include |
|---|---|---|
| JD entity extraction | LLM-based structured extraction | Field + confidence per extracted item |
| CV entity extraction / OCR | LLM + OCR pipeline | Field + confidence per extracted item; OCR fallback for image CVs |
| Semantic skill matching | Embedding similarity | Matched term pair + similarity score |
| Natural-language search parsing | LLM-based intent/slot extraction | Structured criteria shown to recruiter before executing (FR-SRC-005) |
| Match explanation generation | LLM, grounded in Match Score breakdown data | Explanation text must cite only fields present in the breakdown — no free-floating claims |
| Candidate summary generation | LLM, grounded in profile + score + research data | Must not contradict the score breakdown (FR-SUM-003) |
| Interview question generation | LLM, grounded in JD + candidate gaps | Each question traceable to a specific gap/claim (FR-SUM-004) |
| JD optimization suggestions | LLM + market-map statistics | Each suggestion paired with a quantified pool-impact estimate |

## The provenance contract

Every fact surfaced to a recruiter carries exactly one of three labels, enforced at the data layer (not just UI styling):

| Label | Meaning | Example |
|---|---|---|
| **CV-confirmed** | Extracted directly from the candidate's own CV text | "6 years SAP EAM experience" (stated on CV) |
| **Externally researched** | Found via research on public professional sources | "Certification found on public profile, dated 2023" |
| **AI inference** | Derived/inferred by the model, not explicitly stated anywhere | "Likely senior-level based on title progression" |

This label is a field on the underlying data object (see `Explanation.points[].provenance` and `skills[].provenance` in [02-data-model-spec.md](02-data-model-spec.md)), not a rendering choice — so it can never be silently dropped by a UI change.

## Grounding requirement (anti-hallucination control)

Explanation, summary, and interview-question generation must be **grounded**: the generating model is given the structured Match Score breakdown, candidate profile, and research data as context, and is constrained (via prompt design and, where feasible, output validation) to only reference facts present in that context. Any generated claim that cannot be traced back to a specific field in the input data is a defect, not an acceptable "creative" output.

## Confidence & uncertainty language

AI-inference points must state their basis in plain language (FR-EXPL-006), e.g. "inferred from job title progression, not explicitly stated" rather than presenting inference with unqualified certainty.

## Human feedback loop for AI quality

- Recruiters can flag an explanation as inaccurate (FR-EXPL-007) — flagged items go to a review queue, not directly back into the model without human review.
- Recruiter decisions (shortlist/reject/override) feed the in-requisition AI Feedback Loop ([01-TA-Requirements/10-human-in-the-loop-controls.md](../01-TA-Requirements/10-human-in-the-loop-controls.md)) for re-ranking — this is a re-ranking signal only, never a mechanism that silently retrains a shared model on one recruiter's decisions without governance review.

## Fairness constraints on AI processing

Per [01-TA-Requirements/16-non-functional-requirements.md](../01-TA-Requirements/16-non-functional-requirements.md) NFR-FAIR-001/002: extraction and scoring pipelines must not use or proxy for protected characteristics, and score outcomes must be auditable for correlation with such characteristics.

## What "explainable" means operationally

A score is explainable if and only if, for every percentage point of `overall_match_pct`, there is a traceable path: **Criterion → Weight → Evidence (with provenance) → Score contribution → (optionally) Ranking-engine stage**. This is a testable invariant, not a UX nicety — see acceptance criteria in [02-BA-User-Stories-AC/epic-04-matching-and-scoring.md](../02-BA-User-Stories-AC/epic-04-matching-and-scoring.md) (US-MATCH-003 AC3).
