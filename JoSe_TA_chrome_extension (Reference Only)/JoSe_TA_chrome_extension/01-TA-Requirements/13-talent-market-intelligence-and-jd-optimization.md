# 13 — Talent Market Intelligence & JD Optimization

## Purpose

Recruiters often don't know, until weeks into a search, that a JD is unrealistic for the market. This area gives JoSe a way to estimate the addressable candidate pool for a JD up front, show where it thins out, and — when the JD is the bottleneck — suggest specific adjustments with an estimated impact on pool size.

## Actors

- TA Specialist (primary), TA Manager (reviews JD-adjustment suggestions for senior/critical roles)

## Positioning constraint

This feature estimates the pool **within connected and authorized sources only** — it must never claim or imply market-wide coverage the product doesn't have. See [02-candidate-sourcing-and-search.md](02-candidate-sourcing-and-search.md) — "Positioning: authorized and connected sources."

## Functional Requirements — Talent Market Map

| ID | Requirement | Priority |
|---|---|---|
| FR-MKT-001 | The system shall estimate, for a given JD, a funnel from the total addressable pool down to top-tier fits, e.g.: Potential Candidates 3,842 → Highly Relevant 214 → Strong Match 87 → Interview-worthy 31 → Top Tier 9. | P2 |
| FR-MKT-002 | The system shall show skill availability (how common/rare each required skill is within the addressable pool) so a recruiter can see which requirement is the actual bottleneck. | P2 |
| FR-MKT-003 | The system shall show talent pool concentration by location/industry where data allows. | P2 |
| FR-MKT-004 | Market-map figures shall be clearly labeled as estimates and shall state which connected sources they are derived from. | P0 |

## Functional Requirements — JD Optimization

| ID | Requirement | Priority |
|---|---|---|
| FR-JDOPT-001 | The system shall detect when a JD's must-have criteria are unusually restrictive relative to the estimated addressable pool (e.g. the Highly Relevant → Strong Match drop-off is unusually steep). | P2 |
| FR-JDOPT-002 | When a JD is flagged as too restrictive, the system shall propose specific, individually actionable changes (e.g. "reduce required experience from 8 to 5 years", "move 'PMP Certification' from Required to Preferred"). | P2 |
| FR-JDOPT-003 | Each proposed change shall show an estimated impact on the candidate pool size (e.g. "+140 potential candidates"). | P2 |
| FR-JDOPT-004 | Accepting a suggested change shall route back into JD weighting/criteria ([01-jd-analysis.md](01-jd-analysis.md)) for recruiter confirmation — it shall never silently change the JD's criteria. | P0 |
| FR-JDOPT-005 | The recruiter shall be able to dismiss a JD-optimization suggestion without it recurring for the same requisition. | P2 |

## Business Rules

- BR-MKT-01: Market-map and JD-optimization figures are advisory; they never block a recruiter from proceeding with a JD as originally written.
- BR-JDOPT-01: A JD-optimization suggestion must never remove a must-have criterion outright — it can only propose reclassifying it (must-have → nice-to-have) or adjusting its threshold, leaving the recruiter to decide.

## Dependencies

- Depends on: [01-jd-analysis.md](01-jd-analysis.md), [04-jd-cv-matching-and-scoring.md](04-jd-cv-matching-and-scoring.md), aggregated data across [12-candidate-aggregation-and-deduplication.md](12-candidate-aggregation-and-deduplication.md).
- Feeds back into: [01-jd-analysis.md](01-jd-analysis.md) (step 3 of the workflow, per the market-intelligence loop in [11-end-to-end-workflow.md](11-end-to-end-workflow.md)).
