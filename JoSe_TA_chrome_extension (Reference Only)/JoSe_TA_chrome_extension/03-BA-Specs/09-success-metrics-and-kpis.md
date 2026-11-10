# 09 — Success Metrics & KPIs

## Purpose

How the team will know JoSe is working — for the product itself and for the recruiters using it.

## Product-level (adoption & efficacy)

| Metric | Definition | Target (directional, to refine with real baseline) |
|---|---|---|
| Time-to-shortlist | Hours/days from JD upload to a confirmed Top 10 shortlist | Reduce vs. pre-JoSe baseline by a meaningful, measurable margin |
| Explanation reliance | % of shortlist decisions where the recruiter opened the score breakdown/explanation before deciding | High usage indicates explainability is trusted, not ignored |
| Override rate | % of AI scores a recruiter overrides | Track trend, not a single target — a very high rate signals scoring miscalibration; a near-zero rate over time may signal recruiters aren't engaging critically |
| Evidence Coverage at shortlist | Average Evidence Coverage % of candidates a recruiter actually shortlists | Should trend high — a sign recruiters are weighting well-evidenced candidates appropriately, informed by the metric itself |
| Hiring manager acceptance rate | % of shortlisted candidates a hiring manager proceeds to interview | Indicator of shortlist quality |
| Batch processing throughput | CVs processed per minute in batch mode | Must comfortably support 300+ CV batches (NFR-PERF-002) without degrading UX |
| Dedup precision/recall | % of true duplicates correctly merged vs. false-positive merge prompts | High recall on true duplicates, low false-positive rate to avoid prompt fatigue |
| JD-optimization acceptance rate | % of suggested JD adjustments a recruiter accepts | Signals whether suggestions are actually useful, not noise |

## Trust & governance metrics

| Metric | Definition | Why it matters |
|---|---|---|
| Explanation flag rate | % of AI explanations flagged inaccurate (FR-EXPL-007) | Quality signal for the explainability module |
| Audit log completeness | % of override/reject/merge actions with a captured reason/before-after value | Should be effectively 100% — this is a compliance requirement, not just a metric |
| Fairness audit findings | Any correlation detected between scoring outcomes and protected characteristics (NFR-FAIR-002) | Zero tolerance target |

## Technical/reliability metrics

| Metric | Definition | Target |
|---|---|---|
| Source connection uptime | % of time a connected source is in Active (not Expired/Degraded) state during business hours | High; degraded connections should be rare and quickly surfaced |
| Recalculation latency | Time from a weight change to updated scores for the affected pool | Fast enough to feel "real time" per NFR-PERF-003 |
| Parse confidence distribution | Share of CV fields parsed above the manual-review threshold | Should trend upward as parsing improves |

## How this maps back to MVP scope

P0 features are scored primarily on the **Product-level** and **Trust & governance** metrics above (the core loop must work and be trustworthy before scale matters). P1/P2 features (sourcing integrations, market intelligence, Copilot) add the **Technical/reliability** and integration-specific metrics once the core loop is validated — see [01-TA-Requirements/15-mvp-prioritization-and-roadmap.md](../01-TA-Requirements/15-mvp-prioritization-and-roadmap.md).
