# 07 — Shortlist, Ranking & Comparison

## Purpose

Once candidates are scored, the recruiter needs to narrow a large pool down to a defensible shortlist — by ranking, filtering, and comparing candidates side by side.

## Actors

- TA Specialist (primary), TA Manager (reviews the final shortlist/comparison)

## Functional Requirements

### Ranking & Filtering (source checklist §7)

| ID | Requirement | Priority |
|---|---|---|
| FR-RANK-001 | The system shall rank candidates by Match % within a requisition. | P0 |
| FR-RANK-002 | The system shall support filtering the ranked list by: location, salary expectation, availability/notice period, must-have skills, missing skills, seniority, and years of experience. | P1 |
| FR-RANK-003 | The system shall automatically surface a "Top N" subset (e.g. Top 10) from the full candidate pool for a requisition. | P0 |
| FR-RANK-004 | Ranking and filtering shall be combinable and shall update instantly without a full page reload. | P1 |

### Comparison (source checklist §8)

| ID | Requirement | Priority |
|---|---|---|
| FR-CMP-001 | The system shall allow the recruiter to select multiple candidates and view them side by side in a single comparison table. | P1 |
| FR-CMP-002 | The comparison table shall include, at minimum: Overall Match, Key Skills, Relevant Experience, Industry, Language, Seniority, and Main Gaps. | P1 |
| FR-CMP-003 | The system shall generate an AI recommendation for which compared candidate is the best fit, with a stated reason, while leaving the final choice to the recruiter. | P1 |
| FR-CMP-004 | The recruiter shall be able to remove/add candidates to an in-progress comparison without restarting it. | P2 |

## Business Rules

- BR-RANK-01: Filters narrow the *ranked* list; they never change the underlying Match Score.
- BR-CMP-01: An AI "best fit" recommendation in comparison view must be traceable to the same explainability data as individual candidate scores ([05-explainability-and-why-not.md](05-explainability-and-why-not.md)) — it cannot introduce new unexplained reasoning.

## Dependencies

- Depends on: [04-jd-cv-matching-and-scoring.md](04-jd-cv-matching-and-scoring.md).
- Feeds: [08-candidate-summary-and-interview-prep.md](08-candidate-summary-and-interview-prep.md), [10-human-in-the-loop-controls.md](10-human-in-the-loop-controls.md).
