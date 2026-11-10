# 05 — Explainability & "Why NOT?"

## Purpose

A match score is only useful if the recruiter can defend it to a hiring manager and trust it enough to act on it. This area covers both sides of that: why a candidate is a good fit, and why they might *not* be — so the recruiter makes a balanced call instead of chasing the highest number.

## Actors

- TA Specialist (primary), TA Manager (reviews explanations when auditing a shortlist)

## Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-EXPL-001 | The system shall display a "Why this candidate matches" explanation for every scored candidate. | P0 |
| FR-EXPL-002 | The system shall categorize each explanation point as **Strong Match**, **Potential Gap**, or **Risk/Concern**. | P0 |
| FR-EXPL-003 | Explanations shall cite concrete evidence (e.g. "4 years SAP EAM across 2 projects", "S/4HANA certification dated 2023") rather than generic statements. | P0 |
| FR-EXPL-004 | Every fact shown to the recruiter shall be labeled with its provenance: **CV-confirmed**, **Externally researched**, or **AI inference** — these must never be visually or textually blended. | P0 |
| FR-EXPL-005 | The system shall provide a **"Why should I NOT interview this candidate?"** view alongside the positive explanation, surfacing items such as: salary potentially above budget, long notice period, missing industry experience, or unverified English proficiency. | P1 |
| FR-EXPL-006 | AI inference shown to the recruiter shall include a stated confidence level or basis (e.g. "inferred from job title progression, not explicitly stated"). | P1 |
| FR-EXPL-007 | The recruiter shall be able to flag an explanation as inaccurate/unhelpful, feeding a quality-review queue (see [03-BA-Specs/04-ai-ml-and-explainability-spec.md](../03-BA-Specs/04-ai-ml-and-explainability-spec.md)). | P2 |
| FR-EXPL-008 | Every explanation shall show the Confidence Score and Evidence Coverage behind the score it is explaining (see [04-jd-cv-matching-and-scoring.md](04-jd-cv-matching-and-scoring.md)), so the recruiter can judge how much weight to put on the explanation itself. | P0 |

## "Why NOT" is a validation checklist, not a rejection verdict

Missing data is not the same as disqualifying data. "Why NOT" items must be framed as **areas requiring recruiter validation** (e.g. "Notice period: unknown — confirm with candidate", "Certification: not found in CV or public profile — may still hold it") rather than as conclusions that the candidate is unsuitable. The system must never state or imply "this candidate is not a fit" purely because a data point is absent.

## Business Rules

- BR-EXPL-01: An AI inference must never be displayed with the same visual weight/certainty as a CV-confirmed fact (e.g. distinct color/badge/icon is mandatory, not optional styling).
- BR-EXPL-02: The "Why NOT" view is never hidden or optional in the UI — it must be reachable with the same prominence as "Why this candidate matches" to actively counter automation bias.
- BR-EXPL-03: Every criterion contributing to the Overall Match Score (FR-MATCH-005) must have a corresponding line in the explanation — no silent/unexplained score contributions.
- BR-EXPL-04: A "Why NOT" item caused by missing data (as opposed to a confirmed negative fact) must be worded as something to validate, never as a negative conclusion about the candidate.

## Dependencies

- Depends on: [04-jd-cv-matching-and-scoring.md](04-jd-cv-matching-and-scoring.md), [06-candidate-research-and-verification.md](06-candidate-research-and-verification.md).
- Feeds: [08-candidate-summary-and-interview-prep.md](08-candidate-summary-and-interview-prep.md).
