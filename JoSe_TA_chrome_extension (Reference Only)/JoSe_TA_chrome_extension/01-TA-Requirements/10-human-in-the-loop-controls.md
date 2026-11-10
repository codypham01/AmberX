# 10 — Human-in-the-Loop Controls

## Purpose

JoSe is a decision-support tool, not a decision-making one. This area guarantees the recruiter retains full control over every AI output and that every override is captured for consistency and audit purposes.

## Actors

- TA Specialist (primary), TA Manager (reviews overrides for consistency/fairness)

## Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-HITL-001 | The recruiter shall be able to override an AI-computed Match Score for any candidate, with the override visibly distinguished from the original AI score (not silently replacing it). | P0 |
| FR-HITL-002 | The recruiter shall be able to manually adjust a candidate's score at the criterion level, not only the overall percentage. | P1 |
| FR-HITL-003 | The recruiter shall be able to add or remove criteria for a requisition after initial JD analysis. | P0 |
| FR-HITL-004 | The recruiter shall be able to change criterion weights at any time, triggering recalculation (FR-MATCH-004). | P0 |
| FR-HITL-005 | The recruiter shall be able to add free-text notes to any candidate, visible to other recruiters/managers with access to that requisition. | P0 |
| FR-HITL-006 | The recruiter shall be able to explicitly Shortlist or Reject a candidate. | P0 |
| FR-HITL-007 | The system shall require (or strongly prompt for) a rejection reason when a candidate is rejected, selected from a configurable reason list or free text. | P1 |
| FR-HITL-008 | The recruiter shall be able to request an AI recalculation on demand after making any of the above changes. | P0 |
| FR-HITL-009 | Every override, weight change, and shortlist/reject decision shall be logged with recruiter identity and timestamp for audit purposes. | P0 |
| FR-HITL-010 | Recruiter decisions and outcomes (shortlist, reject + reason, override) shall feed an **AI Feedback Loop** that informs future scoring for the same requisition (e.g. re-ranking remaining candidates in light of what the recruiter has already shortlisted/rejected). | P1 |

## The override loop

Per the end-to-end workflow ([11-end-to-end-workflow.md](11-end-to-end-workflow.md)), a recruiter decision is not necessarily terminal. When a recruiter chooses **Override** on a candidate (as opposed to a flat Shortlist/Reject), the system routes back into the matching engine: the recruiter adjusts criteria/weights (FR-HITL-003/004) → the engine recalculates (FR-MATCH-004) → updated scores and explanations are shown for re-review. This loop is the mechanism by which a recruiter corrects a criteria/weighting misconfiguration discovered while reviewing real candidates, rather than only being able to fix it retroactively per-candidate.

## Business Rules

- BR-HITL-01: An AI score and a recruiter-overridden score must both remain visible/retrievable — overriding must not delete the original AI output.
- BR-HITL-02: Rejection reasons feed the dashboard's Rejected breakdown (FR-DASH-001) and the AI Feedback Loop (FR-HITL-010).
- BR-HITL-03: No batch/bulk action (e.g. "reject all below 70%") may execute without an explicit recruiter confirmation step naming how many candidates will be affected.
- BR-HITL-04: The AI Feedback Loop may re-rank or re-highlight candidates but must never auto-shortlist or auto-reject based on inferred recruiter preference — it only informs what the recruiter sees next, per the guiding principle "AI proposes, recruiter disposes" ([00-overview-and-personas.md](00-overview-and-personas.md)).

## Dependencies

- Depends on: [04-jd-cv-matching-and-scoring.md](04-jd-cv-matching-and-scoring.md), [07-shortlist-ranking-and-comparison.md](07-shortlist-ranking-and-comparison.md).
- Related: [14-recruiter-copilot.md](14-recruiter-copilot.md) (surfaces feedback-loop-informed suggestions).
- Related NFR: audit logging, see [16-non-functional-requirements.md](16-non-functional-requirements.md).
