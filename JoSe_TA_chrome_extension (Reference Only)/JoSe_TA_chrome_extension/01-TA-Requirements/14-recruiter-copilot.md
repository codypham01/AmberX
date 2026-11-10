# 14 — Recruiter Copilot (Next-Best-Action)

## Purpose

Everything else in this folder is JoSe reacting to a recruiter action (a JD upload, a search, a review). The Recruiter Copilot is the one part of the product that proactively tells the recruiter what to do next — the fifth of JoSe's five core engines, alongside JD Intelligence, Talent Discovery, Candidate Intelligence, and Matching & Ranking (full architecture in [03-BA-Specs/10-system-architecture-and-data-flow.md](../03-BA-Specs/10-system-architecture-and-data-flow.md)).

## Actors

- TA Specialist (primary)

## Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-COPILOT-001 | The system shall surface proactive, dismissible suggestions on the recruiter's dashboard/requisition view, e.g. "40 new candidates match this JD since your last review", "12 candidates have been sitting unreviewed for 5+ days", "This JD's Strong Match rate is unusually low — review JD Optimization suggestions." | P2 |
| FR-COPILOT-002 | Suggestions shall always link directly to the relevant screen/action (e.g. clicking a suggestion opens the filtered candidate list, not just a notification). | P2 |
| FR-COPILOT-003 | The recruiter shall be able to dismiss a suggestion or a whole suggestion category, and the system shall respect that preference going forward. | P2 |
| FR-COPILOT-004 | Copilot suggestions shall be derived from existing product data (dashboard metrics, feedback loop, market intelligence) — it shall not introduce a separate, unexplained data source or scoring logic. | P0 |

## Example suggestions

- "3 candidates now have Strong Match ≥ 90% since you last opened this requisition."
- "You rejected 4 candidates for 'missing S/4HANA experience' this week — 6 more in the pool share that gap; want to filter them out automatically?" *(recruiter must confirm — see BR-COPILOT-01)*
- "This JD's addressable pool dropped 30% after your last weight change — review before continuing outreach."

## Business Rules

- BR-COPILOT-01: A suggestion may propose a bulk action (like pre-filtering candidates sharing a rejection reason) but must never execute it without explicit recruiter confirmation, per the human-in-the-loop principle ([10-human-in-the-loop-controls.md](10-human-in-the-loop-controls.md)).
- BR-COPILOT-02: Copilot is informational/advisory only; disabling it entirely must not remove or degrade any other feature in this folder.

## Dependencies

- Depends on: [09-batch-processing-and-dashboard.md](09-batch-processing-and-dashboard.md), [10-human-in-the-loop-controls.md](10-human-in-the-loop-controls.md) (feedback loop), [13-talent-market-intelligence-and-jd-optimization.md](13-talent-market-intelligence-and-jd-optimization.md).
- MVP status: this is a P2 (Advanced) capability — see [15-mvp-prioritization-and-roadmap.md](15-mvp-prioritization-and-roadmap.md).
