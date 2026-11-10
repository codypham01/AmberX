# 12 — Success Metrics & KPIs Spec

## 1. Purpose

How the team will know the platform works — for the business, for the users, for the AI layer, and for the privacy posture it promises. Metric definitions here are canonical and must match the computation rules in [08](08-analytics-and-reporting-spec.md).

Each metric states what it measures, how it is computed, a directional target, and — importantly — how it can be gamed or misread.

## 2. Product outcome metrics

| Metric | Definition | Target | Misreading risk |
|---|---|---|---|
| **Time-to-shortlist** | Median hours from first CV upload to a confirmed shortlist for a requisition | Materially below the pre-platform baseline; establish the baseline before launch | Improves trivially if recruiters shortlist carelessly — always read with shortlist quality |
| **CVs screened per recruiter per week** | Count of candidates reaching `scored` | Upward trend without a fall in shortlist quality | Volume alone is not value |
| **Shortlist quality** | Share of shortlisted candidates who reach `interviewed` | Upward trend | Depends on hiring-manager behavior too |
| **Hire conversion** | `onboarded ÷ shortlisted` | Upward trend | Small denominators are noisy; report with counts |
| **Requisition cycle time** | Median days from requisition open to `accepted` | Downward trend | Influenced by market factors outside the platform |
| **Adoption** | Share of eligible requisitions run through the platform | > 80% within two quarters of rollout | Mandated use inflates it; pair with satisfaction |
| **Repeat use** | Share of recruiters using the platform weekly | > 90% of active recruiters | — |
| **Qualified per requisition (QPR)** | Median qualified candidates per requisition ([14](14-talent-supply-and-jd-effectiveness-spec.md) §5) | Upward trend per job category | Rises if the qualified band threshold is lowered — always read with the configured threshold |
| **JD Check fix rate** | Share of JC-1 (discriminatory wording) findings removed rather than kept with a reason | > 95% | A low rate is a compliance signal, not a UX one |
| **JD revision effect** | Change in Q14 between consecutive versions of JDs revised after a JD Check | Positive, measured within category | Small samples; association only |
| **Content-signal adoption** | Share of content signals with score-adjusted lift ≥ 1.25× that were reviewed (criterion added, re-weighted, or dismissed with a note) | Tracked, not targeted | Adding criteria to chase a noisy lift; read with n |
| **Posting metadata completeness** | Share of requisitions with `posted_at`, `work_mode`, and `intake_completeness` recorded | > 90% | Without it, supply analytics silently lose their inputs |

## 3. Scoring quality metrics

These validate that the scoring model actually predicts outcomes — the platform's central claim.

| Metric | Definition | Target |
|---|---|---|
| **Score-to-outcome correlation** | Correlation between `overall_score` and reaching `onboarded`, per job category | Positive and stable; a weak correlation is a product defect signal, not a data quirk |
| **Shortlist score distribution** | Score distribution of shortlisted candidates versus the full pool | Shortlists should skew materially higher; if not, recruiters are not trusting or not using the score |
| **Override rate** | `overrides ÷ scored candidates` | Tracked as a trend, not a target. A sustained high rate signals miscalibrated criteria or weights. A rate near zero over a long period may signal uncritical acceptance — both extremes warrant review |
| **Override direction** | Share of overrides raising versus lowering a score | A persistent one-way skew indicates systematic bias in the configuration |
| **Mandatory failure rate** | Candidates failing at least one mandatory rule ÷ screened | A very high rate indicates an over-restrictive JD, not a weak market |
| **Band stability** | Share of candidates changing band after a recalculation with unchanged criteria | Effectively zero — determinism check ([03](03-scoring-and-weighting-engine-spec.md) SPEC-SCORE-001) |
| **Reconciliation pass rate** | Share of scores where `Σ contributions` reconciles to the total within 0.01 | 100% — anything else is a release blocker |

## 4. Trust, explainability, and governance metrics

| Metric | Definition | Target |
|---|---|---|
| **Explanation engagement** | Share of shortlist/reject decisions where the user opened the breakdown or Why/Why-NOT first | High and stable — indicates explanations are used, not ignored |
| **Evidence coverage at shortlist** | Average `evidence_coverage_pct` of shortlisted candidates | Should trend upward as recruiters learn to weight well-evidenced candidates |
| **Explanation flag rate** | Share of explanations flagged inaccurate or unhelpful | Low and falling; tracked per prompt version and model |
| **Grounding failure rate** | Share of AI responses failing the grounding check | Low and falling; a spike after a model or prompt change blocks rollout |
| **Schema failure rate** | Share of AI responses failing schema validation | Near zero |
| **Refusal rate** | Share of AI requests ending in a refusal stop reason | Near zero; any sustained level requires prompt review |
| **Audit completeness** | Share of override/reject/merge/export/identity-view actions with a complete audit entry including actor, timestamp, and before/after | **Effectively 100%** — a compliance requirement, not an aspiration |
| **Fairness audit findings** | Detected correlation between score outcomes and any recorded protected characteristic | Zero tolerance; any finding is treated at S1 severity |
| **Paired-profile test pass rate** | Synthetic candidates identical except for identity attributes **or proxy CV signals** receiving identical scores | 100% |
| **Presentation-bias findings** | Proxy CV signals at ≤ 0.8× advancement at equal score ([15](15-cv-signals-and-hiring-outcome-spec.md) §7) | Zero open findings without a recorded review |

## 5. Privacy metrics

| Metric | Definition | Target |
|---|---|---|
| **PII leakage incidents (outbound)** | Confirmed instances of unredacted PII reaching the AI provider | **Zero.** Any occurrence is S1 |
| **PII detected in AI responses** | Responses where the second-pass scan found PII | Zero; any occurrence triggers a detection-rule review |
| **Privacy Gate block rate** | Candidates blocked ÷ candidates processed | Low and stable. A spike indicates a detection or document-format regression, not a candidate-quality change |
| **Redaction coverage** | Share of detected PII entities successfully actioned | 100% — by definition, since residual findings block the gate |
| **Log PII findings** | PII discovered by automated scanning of logs, traces, and metrics | Zero |
| **Identity access ratio** | Identity views ÷ candidates reviewed | Tracked for anomaly detection — a sudden spike may indicate bulk identity harvesting |
| **Erasure SLA compliance** | Erasure requests completed within the statutory window | 100% |

`SPEC-KPI-001` — Privacy metrics are **not** traded against product metrics. A change that improves throughput while raising PII leakage above zero is rejected regardless of its other benefits.

## 6. AI operations and cost metrics

| Metric | Definition | Target |
|---|---|---|
| **Cost per candidate analyzed** | Total provider spend ÷ candidates analyzed, by model | Downward through caching and batching, not through silent model downgrade |
| **Prompt cache hit rate** | `cache_read_input_tokens ÷ total input tokens` on batch workloads | High — a sustained zero on a batch is an incident ([04](04-claude-integration-spec.md) PC-4) |
| **Batch utilization** | Share of eligible analyses processed via the asynchronous batch pathway | High for large jobs — the primary cost lever after caching |
| **AI latency** | p50 / p95 per analysis | Within the targets in [10](10-system-architecture-and-data-flow-spec.md) §7 |
| **Retry rate** | Requests requiring at least one retry | Low; a spike indicates provider or payload issues |
| **Analysis success rate** | `scored ÷ (scored + ai_failed)` | > 99% |
| **Budget adherence** | Actual spend versus configured monthly budget | Within budget, with alerts firing before the hard stop |

## 7. Technical and reliability metrics

| Metric | Definition | Target |
|---|---|---|
| **Batch throughput** | CVs fully processed per minute | Meets the 300-CV design point ([10](10-system-architecture-and-data-flow-spec.md) §7) |
| **Parse success rate** | `parsed ÷ uploaded` | > 95% for text CVs; > 85% for scanned CVs |
| **Parse confidence distribution** | Share of fields above the manual-review threshold | Upward trend as parsing improves |
| **Needs-review rate** | Candidates requiring manual field confirmation | Downward trend; a high rate is a parsing-quality signal |
| **Availability** | Uptime of the screening path | Per the organization's SLO |
| **Recalculation latency** | Time from a weight change to updated scores for the affected pool | Fast enough to feel immediate for a few hundred candidates |
| **Data reconciliation** | Continuous check that dashboards match operational records | 100% pass |

## 8. User experience metrics

| Metric | Definition | Target |
|---|---|---|
| **Task completion rate** | Share of started requisitions reaching a shortlist | High; drop-off points identify UX problems |
| **Configuration abandonment** | Share of users abandoning the weighting screen | Low; a high rate indicates the 100% constraint is poorly supported |
| **Privacy preview usage** | Share of users who open the privacy preview at least once | Meaningful usage indicates the transparency promise is real and visible |
| **Time on candidate detail before a decision** | Median seconds | Neither near-zero (rubber-stamping) nor very long (the explanation is not doing its job) |
| **User satisfaction (CSAT/NPS)** | Periodic survey of recruiters | Trend upward; segment by persona |
| **Support ticket rate** | Tickets per active user per month | Downward; categorize by screen and stage |

## 9. Metrics by phase

| Phase | Primary metrics | Rationale |
|---|---|---|
| **P0 — MVP** | Privacy leakage (zero), audit completeness, reconciliation pass rate, time-to-shortlist, explanation engagement, analysis success rate, parse success rate | Prove the loop is correct, explainable, and safe before proving it is efficient |
| **P0.5 — JD Check** | JD Check fix rate, posting metadata completeness | Prove JDs leave the tool lawful and that P1 inputs are being captured |
| **P1 — Analytics** | Score-to-outcome correlation, shortlist quality, hire conversion, funnel completeness, cost per candidate, cache hit rate, QPR trend, JD revision effect, presentation-bias findings, content-signal adoption | Prove the scoring predicts reality and the economics work |
| **P2 — Intelligence** | Talent-pool match precision, predictive accuracy, recruiter benchmarking adoption, insight action rate | Prove the compounding value of accumulated data |

## 10. Measurement discipline

| # | Rule |
|---|---|
| M-1 | Baselines are captured **before** rollout; a metric with no baseline cannot demonstrate improvement |
| M-2 | Every rate is reported with its numerator and denominator |
| M-3 | Duration metrics report median and p90, never mean alone |
| M-4 | Metrics are segmented by requisition type, region, and recruiter before being read as platform-level truth |
| M-5 | A metric with a sample below the minimum threshold is labelled low-confidence, not hidden |
| M-6 | Model, prompt, engine, and privacy-rule versions are attached to quality metrics, so a regression can be attributed to a change |
| M-7 | Privacy, fairness, and audit metrics are hard gates on release; product metrics are not permitted to override them |

## 11. Review cadence

| Cadence | Audience | Contents |
|---|---|---|
| Daily (automated) | Engineering | Availability, error rates, AI success/refusal/grounding rates, privacy alerts, cost burn |
| Weekly | Product + Engineering | Adoption, throughput, parse quality, override rate, cache hit rate, ticket themes |
| Monthly | Product + TA leadership | Funnel and conversion, time-to-shortlist, shortlist quality, cost per candidate, satisfaction |
| Quarterly | Leadership + Compliance | Score-to-outcome correlation, fairness audit, privacy posture review, audit completeness, roadmap re-prioritization |
| On every model/prompt change | Product + Engineering | Evaluation-set results, score distribution shift, grounding and refusal rates ([04](04-claude-integration-spec.md) §10) |
