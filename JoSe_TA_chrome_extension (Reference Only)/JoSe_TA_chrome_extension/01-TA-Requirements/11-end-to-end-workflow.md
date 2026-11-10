# 11 — End-to-End Workflow

## Purpose

Ties every feature area into the single journey a recruiter actually follows for one requisition, from JD upload to interview-ready shortlist.

## The 12-step flow

| Step | Action | Owner | Requirement area |
|---|---|---|---|
| 1 | Upload JD | Recruiter | [01-jd-analysis.md](01-jd-analysis.md) |
| 2 | AI analyzes JD (extracts criteria) | JoSe | [01-jd-analysis.md](01-jd-analysis.md) |
| 3 | Recruiter confirms/edits weighting | Recruiter | [01-jd-analysis.md](01-jd-analysis.md) |
| 4 | Search / upload candidates | Recruiter + JoSe | [02-candidate-sourcing-and-search.md](02-candidate-sourcing-and-search.md) |
| 5 | AI parses CVs | JoSe | [03-cv-parsing-and-normalization.md](03-cv-parsing-and-normalization.md) |
| 6 | JD ↔ CV matching | JoSe | [04-jd-cv-matching-and-scoring.md](04-jd-cv-matching-and-scoring.md) |
| 7 | Score candidates | JoSe | [04-jd-cv-matching-and-scoring.md](04-jd-cv-matching-and-scoring.md) |
| 8 | AI summary per candidate | JoSe | [08-candidate-summary-and-interview-prep.md](08-candidate-summary-and-interview-prep.md) |
| 9 | External research | JoSe (recruiter-triggered) | [06-candidate-research-and-verification.md](06-candidate-research-and-verification.md) |
| 10 | Candidate comparison | Recruiter + JoSe | [07-shortlist-ranking-and-comparison.md](07-shortlist-ranking-and-comparison.md) |
| 11 | Shortlist | Recruiter | [10-human-in-the-loop-controls.md](10-human-in-the-loop-controls.md) |
| 12 | Interview questions | JoSe | [08-candidate-summary-and-interview-prep.md](08-candidate-summary-and-interview-prep.md) |

## Requirement

| ID | Requirement | Priority |
|---|---|---|
| FR-FLOW-001 | The system shall support a recruiter completing all 12 steps for a single requisition without leaving the extension or losing context between steps. | P0 |
| FR-FLOW-002 | The system shall allow a recruiter to resume a requisition at any step after closing the browser/extension. | P1 |
| FR-FLOW-003 | The system shall allow steps 4–12 to repeat incrementally as new candidates arrive for an already-scored requisition (a requisition is a living pipeline, not a one-shot batch). | P1 |

## The flow is a loop, not a line

The 12 steps above are the headline journey, but three feedback loops make the real workflow closer to a cycle than a straight line. The full technical flow (rendered as a diagram) lives in [03-BA-Specs/10-system-architecture-and-data-flow.md](../03-BA-Specs/10-system-architecture-and-data-flow.md); functionally, the three loops are:

1. **Dedup/merge loop** (between steps 5 and 6): after parsing, every new candidate is checked against the existing pool — if it's a likely match for someone already known, the recruiter is offered **Merge** or **Keep Separate** before scoring proceeds (see [12-candidate-aggregation-and-deduplication.md](12-candidate-aggregation-and-deduplication.md)).
2. **Override loop** (out of step 11): if a recruiter's decision on a candidate is "Override" rather than a flat Shortlist/Reject, the system routes back to criteria/weight adjustment and re-scoring rather than ending the flow (see [10-human-in-the-loop-controls.md](10-human-in-the-loop-controls.md) — "The override loop").
3. **Market-intelligence loop** (parallel to steps 6–7): the system continuously estimates the addressable candidate pool for the JD; if the JD looks too restrictive relative to what the market can supply, the recruiter is offered an AI-suggested JD adjustment that feeds back into step 3 (weighting) — see [13-talent-market-intelligence-and-jd-optimization.md](13-talent-market-intelligence-and-jd-optimization.md).

| ID | Requirement | Priority |
|---|---|---|
| FR-FLOW-004 | The system shall support all three loops above without forcing the recruiter to restart the requisition from step 1. | P1 |
| FR-FLOW-005 | Every loop-back (dedup merge decision, override, JD adjustment) shall be visibly logged as part of the requisition's history, distinguishable from a first-pass action. | P2 |

## Notes for design

This workflow is the backbone for the primary navigation of the extension UI (see [03-BA-Specs/05-ux-ui-and-screen-spec.md](../03-BA-Specs/05-ux-ui-and-screen-spec.md)) — each step should be reachable as a distinct, revisitable screen/state rather than a strictly linear wizard, since real recruiting work is iterative (new candidates keep arriving after step 11, and the loops above mean steps 3, 6, and 7 get revisited).
