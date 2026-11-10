# BA User Stories & Acceptance Criteria — Epics Overview

## Purpose

This folder translates [01-TA-Requirements](../01-TA-Requirements) into dev-ready user stories with Given/When/Then acceptance criteria. Every story cites the functional requirement(s) it satisfies, so a requirement, its story, and its test criteria stay traceable to each other.

## Format used in every epic file

```
### US-<AREA>-<###> — <short title>
As a <persona>
I want <capability>
So that <business value>

Satisfies: FR-xxx-###, FR-xxx-###
Priority: P0 / P1 / P2

Acceptance Criteria:
- AC1 — Given <context>, when <action>, then <outcome>
- AC2 — Given <context>, when <action>, then <outcome>
```

## Epic map

| Epic | File | Maps to TA Requirement | Priority mix |
|---|---|---|---|
| 01 | [epic-01-jd-analysis.md](epic-01-jd-analysis.md) | [01-jd-analysis.md](../01-TA-Requirements/01-jd-analysis.md) | P0 |
| 02 | [epic-02-candidate-sourcing-and-search.md](epic-02-candidate-sourcing-and-search.md) | [02-candidate-sourcing-and-search.md](../01-TA-Requirements/02-candidate-sourcing-and-search.md) | P0–P2 |
| 03 | [epic-03-cv-parsing-and-normalization.md](epic-03-cv-parsing-and-normalization.md) | [03-cv-parsing-and-normalization.md](../01-TA-Requirements/03-cv-parsing-and-normalization.md) | P0–P1 |
| 04 | [epic-04-matching-and-scoring.md](epic-04-matching-and-scoring.md) | [04-jd-cv-matching-and-scoring.md](../01-TA-Requirements/04-jd-cv-matching-and-scoring.md) | P0–P1 |
| 05 | [epic-05-explainability-and-why-not.md](epic-05-explainability-and-why-not.md) | [05-explainability-and-why-not.md](../01-TA-Requirements/05-explainability-and-why-not.md) | P0–P1 |
| 06 | [epic-06-candidate-research.md](epic-06-candidate-research.md) | [06-candidate-research-and-verification.md](../01-TA-Requirements/06-candidate-research-and-verification.md) | P0–P1 |
| 07 | [epic-07-shortlist-ranking-and-comparison.md](epic-07-shortlist-ranking-and-comparison.md) | [07-shortlist-ranking-and-comparison.md](../01-TA-Requirements/07-shortlist-ranking-and-comparison.md) | P0–P2 |
| 08 | [epic-08-candidate-summary-and-interview-prep.md](epic-08-candidate-summary-and-interview-prep.md) | [08-candidate-summary-and-interview-prep.md](../01-TA-Requirements/08-candidate-summary-and-interview-prep.md) | P0–P1 |
| 09 | [epic-09-batch-processing.md](epic-09-batch-processing.md) | [09-batch-processing-and-dashboard.md](../01-TA-Requirements/09-batch-processing-and-dashboard.md) (batch half) | P0–P2 |
| 10 | [epic-10-recruiter-dashboard.md](epic-10-recruiter-dashboard.md) | [09-batch-processing-and-dashboard.md](../01-TA-Requirements/09-batch-processing-and-dashboard.md) (dashboard half) | P1–P2 |
| 11 | [epic-11-human-in-the-loop.md](epic-11-human-in-the-loop.md) | [10-human-in-the-loop-controls.md](../01-TA-Requirements/10-human-in-the-loop-controls.md) | P0–P1 |
| 12 | [epic-12-candidate-aggregation-and-dedup.md](epic-12-candidate-aggregation-and-dedup.md) | [12-candidate-aggregation-and-deduplication.md](../01-TA-Requirements/12-candidate-aggregation-and-deduplication.md) | P1–P2 |
| 13 | [epic-13-talent-market-intelligence-and-jd-optimization.md](epic-13-talent-market-intelligence-and-jd-optimization.md) | [13-talent-market-intelligence-and-jd-optimization.md](../01-TA-Requirements/13-talent-market-intelligence-and-jd-optimization.md) | P2 |
| 14 | [epic-14-recruiter-copilot.md](epic-14-recruiter-copilot.md) | [14-recruiter-copilot.md](../01-TA-Requirements/14-recruiter-copilot.md) | P2 |
| 15 | [epic-15-extension-setup-and-account-connection.md](epic-15-extension-setup-and-account-connection.md) | [04-Integration-Requirements](../04-Integration-Requirements) (extension-side UX) | P0–P1 |

## Story ID convention

`US-<AREA>-<###>` where `<AREA>` matches the FR prefix it primarily satisfies (JD, SRC, CV, MATCH, EXPL, RSCH, RANK, CMP, SUM, BATCH, DASH, HITL, DEDUP, MKT, JDOPT, COPILOT, SETUP). IDs are stable across revisions — never renumber a shipped story.
