# 09 — Batch Processing & Recruiter Dashboard

## Purpose

For high-volume requisitions, a recruiter needs to process hundreds of CVs at once and see the health of their pipeline at a glance, rather than working candidate-by-candidate.

## Actors

- TA Specialist (primary), TA Manager (consumes dashboard/funnel view)

## Functional Requirements

### Batch Processing (source checklist §10)

| ID | Requirement | Priority |
|---|---|---|
| FR-BATCH-001 | The system shall support uploading and processing hundreds of CVs in a single batch. | P0 |
| FR-BATCH-002 | Batch processing shall automatically perform: CV parsing, deduplication, JD matching, ranking, summary generation, and manual-review flagging for low-confidence records. | P0 |
| FR-BATCH-003 | The system shall show batch progress and a funnel result, e.g.: 300 CVs uploaded → 218 Qualified → 87 Relevant → 32 Strong Match → Top 10 Shortlisted. | P1 |
| FR-BATCH-004 | The system shall allow a batch job to be paused, resumed, or canceled without losing already-processed candidates. | P2 |
| FR-BATCH-005 | The system shall notify the recruiter when a large batch completes, without requiring them to keep the tab in the foreground. | P2 |

### Recruiter Dashboard (source checklist §11)

| ID | Requirement | Priority |
|---|---|---|
| FR-DASH-001 | The dashboard shall display, per requisition: total candidates, Qualified count, Rejected count, Match % distribution, Average Experience, Skill Distribution, Location Distribution, Seniority Distribution, and Source Distribution. | P1 |
| FR-DASH-002 | The dashboard shall visualize the funnel: Total Candidates → Qualified → Relevant → Strong Match → Shortlisted. | P1 |
| FR-DASH-003 | The dashboard shall be filterable by requisition, date range, and recruiter (for TA Managers viewing team activity). | P2 |
| FR-DASH-004 | Dashboard figures shall always be derived from the same underlying scored data the recruiter sees in candidate lists — no separate/divergent counting logic. | P0 |
| FR-DASH-005 | The dashboard shall include a **Talent Pool** panel summarizing the addressable candidate pool per requisition (see [12-talent-market-intelligence-and-jd-optimization.md](12-talent-market-intelligence-and-jd-optimization.md)). | P2 |
| FR-DASH-006 | The dashboard shall include **Skill Analytics** (which skills are most/least represented in the current pipeline vs. what the JD asks for) and **Sourcing Analytics** (which connected source is producing the strongest candidates). | P2 |

## Business Rules

- BR-BATCH-01: A candidate flagged "needs manual review" during batch parsing must not be auto-included or auto-excluded from Qualified/Strong Match counts until reviewed.
- BR-DASH-01: Dashboard is read/reporting only — it does not itself trigger shortlist/reject actions (those remain in [10-human-in-the-loop-controls.md](10-human-in-the-loop-controls.md)).

## Dependencies

- Depends on: [03-cv-parsing-and-normalization.md](03-cv-parsing-and-normalization.md), [04-jd-cv-matching-and-scoring.md](04-jd-cv-matching-and-scoring.md).
