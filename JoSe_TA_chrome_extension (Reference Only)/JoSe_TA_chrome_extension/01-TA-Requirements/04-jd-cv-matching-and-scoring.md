# 04 — JD ↔ CV Matching & Scoring (Core Feature)

## Purpose

This is JoSe's core value proposition: turning a JD's weighted criteria and a candidate's normalized profile into a single, trustworthy, explainable match percentage — never a black-box number.

## Actors

- TA Specialist (primary), TA Manager (consumes scores/thresholds)

## Ranking Engine — six matching stages

Scoring is not a single pass; it is a pipeline of six stages, run in order, each narrowing or refining the pool before the next:

| Stage | Name | What it does |
|---|---|---|
| 1 | Hard Filter | Eliminates candidates failing non-negotiable constraints: location, minimum experience, must-have skills, language, availability. |
| 2 | Semantic Matching | Matches conceptually equivalent terms (e.g. "Asset Management" ≈ "Enterprise Asset Management" ≈ "EAM") rather than requiring exact keyword matches. |
| 3 | Experience Matching | Scores depth/recency/relevance of experience against required years and seniority. |
| 4 | Industry Matching | Scores industry/domain fit (e.g. manufacturing vs. services background). |
| 5 | Career Fit | Scores trajectory fit — is this a lateral move, a step up, or a step down for the candidate, and does that matter for the role. |
| 6 | Candidate Quality | Scores overall profile signal quality independent of this specific JD (e.g. career progression coherence, tenure stability). |

Full technical design of this pipeline lives in [03-BA-Specs/03-scoring-and-weighting-engine-spec.md](../03-BA-Specs/03-scoring-and-weighting-engine-spec.md); this file defines the functional/business requirements the pipeline must satisfy.

## Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-MATCH-001 | The system shall compute an **Overall Match Score** (0–100%) for each candidate against a specific JD. | P0 |
| FR-MATCH-002 | The match score shall be computed strictly from the JD's configured criteria and weights (see [01-jd-analysis.md](01-jd-analysis.md)) — never a fixed/undisclosed formula. | P0 |
| FR-MATCH-003 | The recruiter shall be able to set match-band thresholds, defaulting to: 90–100% Strong Match, 80–89% Good Match, 70–79% Potential, <70% Low Match. | P0 |
| FR-MATCH-004 | The system shall recalculate scores in real time (or on-demand with a visible "recalculate" action) whenever criteria or weights change. | P0 |
| FR-MATCH-005 | The system shall provide a per-criterion score breakdown for every candidate: **Criterion → Weight → Evidence → Score contribution.** | P0 |
| FR-MATCH-006 | The system shall never present a match percentage without an accompanying explanation of how it was derived (hard dependency on [05-explainability-and-why-not.md](05-explainability-and-why-not.md)). | P0 |
| FR-MATCH-007 | The system shall distinguish, per criterion, whether the evidence used was found directly in the CV, or is missing/inferred (feeds explainability provenance labeling). | P0 |
| FR-MATCH-008 | The system shall support re-scoring a candidate against a *different* JD without re-parsing the CV. | P1 |
| FR-MATCH-009 | The system shall allow a recruiter to manually override or annotate a computed score (see [10-human-in-the-loop-controls.md](10-human-in-the-loop-controls.md)). | P0 |
| FR-MATCH-010 | Alongside the Overall Match Score, the system shall compute and display a **Confidence Score** and an **Evidence Coverage** percentage, so the recruiter can tell a well-supported score from a thin one. | P0 |
| FR-MATCH-011 | The system shall run scoring as the six-stage pipeline above (Hard Filter → Semantic → Experience → Industry → Career Fit → Candidate Quality), and the per-criterion breakdown (FR-MATCH-005) shall be traceable to the stage that produced it. | P1 |

## Confidence Score & Evidence Coverage

A Match % alone can mislead: two candidates can show similar percentages while one score rests on rich, verifiable evidence and the other on thin or inferred data. JoSe must never let those look equivalent.

- **Confidence Score** — how much JoSe trusts the score it computed, given data completeness and consistency.
- **Evidence Coverage** — the proportion of scored criteria that are backed by explicit, CV-confirmed or verified evidence (vs. missing or inferred).

**Example:** Candidate A — 91% Match but 60% Evidence Coverage; Candidate B — 89% Match but 96% Evidence Coverage. A recruiter comparing only the headline percentage would rank A above B; seeing coverage alongside the score, they can correctly judge B as the more reliably-assessed candidate for a like-for-like decision.

| ID | Requirement | Priority |
|---|---|---|
| FR-MATCH-012 | Evidence Coverage shall be shown wherever Match % is shown — never as a headline number in isolation. | P0 |
| FR-MATCH-013 | Ranking/sorting by Match % alone shall be discouraged in the UI in favor of a combined view (Match % + Confidence + Coverage) — see [07-shortlist-ranking-and-comparison.md](07-shortlist-ranking-and-comparison.md). | P1 |

## Business Rules

- BR-MATCH-01: A missing must-have criterion should visibly cap or penalize the overall score rather than being averaged away by strong nice-to-have criteria.
- BR-MATCH-02: Score bands (Strong/Good/Potential/Low) are recruiter-configurable per JD/requisition, not hard-coded globally.
- BR-MATCH-03: Any change to JD weights invalidates cached scores for that JD and requires recalculation before scores are shown as current (a "stale score" indicator must be shown until recalculated).
- BR-MATCH-04: Low Evidence Coverage must never be silently treated as a low score — a thin-evidence candidate is "unverified," not automatically "unqualified"; the recruiter decides, informed by the coverage figure.

## Dependencies

- Depends on: [01-jd-analysis.md](01-jd-analysis.md), [03-cv-parsing-and-normalization.md](03-cv-parsing-and-normalization.md).
- Feeds: [05-explainability-and-why-not.md](05-explainability-and-why-not.md), [07-shortlist-ranking-and-comparison.md](07-shortlist-ranking-and-comparison.md).
