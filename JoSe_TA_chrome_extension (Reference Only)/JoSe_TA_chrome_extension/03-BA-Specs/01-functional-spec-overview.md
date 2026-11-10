# 01 — Functional Spec Overview

## Purpose

A single map from business requirement to system behavior, for engineers scoping build work. This file does not repeat every requirement (those live in [01-TA-Requirements](../01-TA-Requirements)); it states how the pieces fit together as a system.

## System components (functional view)

| Component | Responsibility | Requirement source |
|---|---|---|
| JD Intake & Analysis | Upload/paste JD → extract structured criteria → recruiter confirms weighting | [01-jd-analysis.md](../01-TA-Requirements/01-jd-analysis.md) |
| Sourcing Connector Layer | Query authorized/connected sources, return raw candidate hits | [02-candidate-sourcing-and-search.md](../01-TA-Requirements/02-candidate-sourcing-and-search.md), [04-Integration-Requirements](../04-Integration-Requirements) |
| CV Parser | Turn raw CV files/hits into normalized candidate records | [03-cv-parsing-and-normalization.md](../01-TA-Requirements/03-cv-parsing-and-normalization.md) |
| Deduplication & Aggregation | Detect cross-source duplicates, merge into Unified Candidate Profile | [12-candidate-aggregation-and-deduplication.md](../01-TA-Requirements/12-candidate-aggregation-and-deduplication.md) |
| Research Module | Enrich a profile with public professional data, flag inconsistencies | [06-candidate-research-and-verification.md](../01-TA-Requirements/06-candidate-research-and-verification.md) |
| Scoring/Ranking Engine | Six-stage pipeline producing Match %, Confidence, Evidence Coverage | [04-jd-cv-matching-and-scoring.md](../01-TA-Requirements/04-jd-cv-matching-and-scoring.md), [03-scoring-and-weighting-engine-spec.md](03-scoring-and-weighting-engine-spec.md) |
| Explainability Module | Produces Why/Why-NOT breakdowns from scoring engine output | [05-explainability-and-why-not.md](../01-TA-Requirements/05-explainability-and-why-not.md) |
| Summary & Interview Prep | One-page summary + tailored interview questions | [08-candidate-summary-and-interview-prep.md](../01-TA-Requirements/08-candidate-summary-and-interview-prep.md) |
| Batch Orchestrator | Runs the full pipeline over large CV sets | [09-batch-processing-and-dashboard.md](../01-TA-Requirements/09-batch-processing-and-dashboard.md) |
| Dashboard & Analytics | Aggregated reporting over requisition/candidate data | [09-batch-processing-and-dashboard.md](../01-TA-Requirements/09-batch-processing-and-dashboard.md) |
| Human-in-the-Loop Controller | Override, notes, shortlist/reject, audit log, feedback loop | [10-human-in-the-loop-controls.md](../01-TA-Requirements/10-human-in-the-loop-controls.md) |
| Talent Market Intelligence | Pool-size estimation, JD optimization suggestions | [13-talent-market-intelligence-and-jd-optimization.md](../01-TA-Requirements/13-talent-market-intelligence-and-jd-optimization.md) |
| Recruiter Copilot | Proactive next-best-action surfacing | [14-recruiter-copilot.md](../01-TA-Requirements/14-recruiter-copilot.md) |

## Data flow (functional summary)

```
JD Intake → Criteria/Weighting → Sourcing Connector Layer → CV Parser
   → Deduplication → Research → Scoring/Ranking Engine → Explainability
   → Summary & Interview Prep → Dashboard / Human-in-the-Loop → (loops back to Criteria/Weighting)
```

Full technical/architecture rendering with the complete branching/loop structure: [10-system-architecture-and-data-flow.md](10-system-architecture-and-data-flow.md).

## Cross-cutting rules that apply to every component

- No component may present a number (score, count, percentage) derived from AI processing without a way to see how it was derived — see [04-ai-ml-and-explainability-spec.md](04-ai-ml-and-explainability-spec.md).
- No component may take an irreversible action (reject, merge, disconnect) without recruiter confirmation, per [01-TA-Requirements/10-human-in-the-loop-controls.md](../01-TA-Requirements/10-human-in-the-loop-controls.md).
- No component may access an external platform outside the authorized-integration model in [04-Integration-Requirements/00-integration-overview-and-principles.md](../04-Integration-Requirements/00-integration-overview-and-principles.md).

## Out of scope for this spec

Field-level data schemas live in [02-data-model-spec.md](02-data-model-spec.md); UI screen-by-screen detail lives in [05-ux-ui-and-screen-spec.md](05-ux-ui-and-screen-spec.md).
