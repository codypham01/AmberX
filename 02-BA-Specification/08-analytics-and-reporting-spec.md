# 08 — Analytics & Reporting Spec

## 1. Purpose

Defines every metric the platform reports: its exact formula, its source data, its dimensions, and the rules that keep analytics reconcilable with the operational records they are derived from.

**Governing rule `SPEC-ANLY-001`:** Every analytic figure is derived from `pipeline_event`, `match_score`, `candidate_decision`, and `requisition` records. Analytics never maintains its own counters, and no metric may be computed from a source that the candidate list itself does not use.

## 2. The pipeline funnel

### 2.1 Stage definitions

Ambiguous stage definitions are the most common cause of untrustworthy recruitment analytics. These definitions are canonical.

| Stage | Definition — the event occurs when… | Source |
|---|---|---|
| `cv_received` | A CV is successfully uploaded and stored against a requisition | System, on intake |
| `screened` | The candidate reaches a terminal analysis state (`scored`) | System, on scoring completion |
| `shortlisted` | A user explicitly marks the candidate as shortlisted | Manual decision |
| `interviewed` | An interview is recorded as having taken place | Manual or ATS import |
| `offered` | An offer is recorded as extended | Manual or ATS import |
| `accepted` | The candidate accepts the offer | Manual or ATS import |
| `onboarded` | The candidate starts employment | Manual or ATS import |
| `rejected` | A user rejects the candidate (reason captured) | Manual decision |
| `withdrawn` | The candidate withdraws | Manual or ATS import |

| # | Rule |
|---|---|
| FN-1 | Stages are recorded as append-only events with a business `occurred_at` distinct from `recorded_at` |
| FN-2 | A candidate may occupy at most one active stage per requisition; the funnel counts the furthest stage reached, not the current stage, so retrospective totals do not shrink |
| FN-3 | `rejected` and `withdrawn` are terminal exits recorded alongside the furthest stage reached — a candidate rejected after interview still counts in `interviewed` |
| FN-4 | Candidates in `parse_failed`, `privacy_blocked`, or `ai_failed` count in `cv_received` but **not** in `screened`, and are reported separately as processing exceptions |
| FN-5 | A candidate considered for two requisitions produces independent funnel rows; company-level totals count candidate-requisition pairs, and unique-candidate counts are reported separately where relevant |

### 2.2 Funnel and conversion metrics

| Metric | Formula |
|---|---|
| CVs received | `COUNT(pipeline_event WHERE stage = cv_received)` |
| Screened | `COUNT(… stage = screened)` |
| Shortlisted | `COUNT(… stage = shortlisted)` |
| Interviewed | `COUNT(… stage = interviewed)` |
| Offers | `COUNT(… stage = offered)` |
| Accepted | `COUNT(… stage = accepted)` |
| Onboarded | `COUNT(… stage = onboarded)` |
| Screening rate | `screened ÷ cv_received × 100` |
| Shortlist rate | `shortlisted ÷ screened × 100` |
| Interview conversion | `interviewed ÷ shortlisted × 100` |
| Offer conversion | `offered ÷ interviewed × 100` |
| Offer acceptance rate | `accepted ÷ offered × 100` |
| **Onboarding rate** | `onboarded ÷ accepted × 100` |
| End-to-end hire rate | `onboarded ÷ cv_received × 100` |

`SPEC-ANLY-002` — "Onboarding rate" is ambiguous in common usage. The platform defines it as `onboarded ÷ accepted`, and **must label every displayed rate with its denominator** (e.g. "Onboarding rate (of accepted offers): 80%"). A second metric, `onboarded ÷ offered`, may be shown but must be labelled distinctly.

## 3. Time-based metrics

All durations are computed from `occurred_at` values, in calendar days unless the organization configures business days.

| Metric | Formula | Notes |
|---|---|---|
| Time-to-screen | `screened.occurred_at − cv_received.occurred_at` | Measures platform/recruiter responsiveness |
| Time-to-shortlist | `shortlisted.occurred_at − cv_received.occurred_at` | Core efficiency KPI |
| Time-to-interview | `interviewed.occurred_at − shortlisted.occurred_at` | |
| Time-to-offer | `offered.occurred_at − interviewed.occurred_at` | |
| **Time-to-hire** | `accepted.occurred_at − requisition.opened_at` | Requisition-level, not candidate-level |
| Time-to-onboard | `onboarded.occurred_at − accepted.occurred_at` | Reflects notice periods more than recruiter performance |

| # | Rule |
|---|---|
| T-1 | Durations report **median and p90**, not only mean — recruitment distributions are strongly right-skewed and a mean misleads |
| T-2 | In-flight candidates are excluded from completed-duration metrics and reported separately as "open, aged N days" |
| T-3 | Any duration metric displayed alongside a sample size below the configured minimum (default 5) is marked as low-sample |

## 4. Quality metrics

| Metric | Formula | Purpose |
|---|---|---|
| Average candidate score | `AVG(match_score.overall_score)` over the scope | Pool quality |
| Score distribution | Count per band | Shape of the pool, not just its average |
| Average evidence coverage | `AVG(evidence_coverage_pct)` | Data quality of the pool |
| Average confidence | `AVG(confidence_score)` | Trustworthiness of the scores |
| Shortlisted average score | `AVG(overall_score WHERE stage reached shortlisted)` | Does the recruiter follow the scoring? |
| Score-to-outcome correlation | Correlation between `overall_score` and reaching `onboarded` | **Validates whether the scoring model predicts real outcomes** |
| Override rate | `overrides ÷ scored candidates × 100` | Trend metric: very high suggests miscalibration; near-zero over time may suggest uncritical acceptance |
| Mandatory failure rate | `candidates with mandatory_status ≠ passed ÷ screened` | Signals over-restrictive JD criteria |

`SPEC-ANLY-003` — Score-to-outcome correlation is the platform's own accuracy check. It must be reportable per job category and per period, and a sustained weak correlation is a product signal, not a data curiosity.

## 5. Recruiter specialization analytics

Answers "what does this recruiter actually recruit, and where do they succeed?"

| Metric | Formula |
|---|---|
| Specialization share | `requisitions (or candidates) in category C ÷ total for that recruiter × 100`, ranked descending |
| Most frequently recruited positions | `COUNT(requisition) GROUP BY title_normalized` |
| Most successful positions | `onboarded ÷ cv_received GROUP BY job_category`, filtered to a minimum volume |
| Candidates processed | `COUNT(DISTINCT candidate per requisition)` |
| Interview / offer / onboarding conversion | Per §2.2, scoped to the recruiter |
| Success index | Onboarding rate for the category ÷ organization average for the same category | Comparative performance, controlled for role difficulty |

| # | Rule |
|---|---|
| RS-1 | Job category is derived from a normalized taxonomy (`requisition.job_category`), not from raw free-text titles |
| RS-2 | A recruiter's specialization is reported only above a minimum sample size; below it, the panel states "insufficient data" instead of a misleading percentage |
| RS-3 | Categories below a display threshold are grouped as "Other" so the top categories remain readable |
| RS-4 | Specialization percentages sum to 100% within a scope; rounding is reconciled on the largest bucket |

**Illustrative output:**

```text
Recruiter: John          Top specializations        Conversion (this category)
                         IT / Technology   46%      Interview 38% · Offer 21% · Onboard 82%
                         SAP               28%      Interview 44% · Offer 26% · Onboard 91%
                         Engineering       14%
                         Finance            8%
                         Other              4%
```

## 6. Regional hiring analytics

This section uses the **job-location lens** (where the jobs are). The **candidate-location lens** (where candidates for a job live), the Hiring Difficulty Index, supply trend, and JD effectiveness are specified in [14](14-talent-supply-and-jd-effectiveness-spec.md). The two lenses are never mixed in one figure; every regional panel states which lens it uses.

| Dimension | Source | Notes |
|---|---|---|
| Country | `requisition.location_country` (job lens); candidate generalized country appears only in [14](14-talent-supply-and-jd-effectiveness-spec.md) views | Never derived from street-level data |
| City | `requisition.location_city`, resolved through `location_reference` | Aliases and legacy units (2025 VN merger) resolved per [14](14-talent-supply-and-jd-effectiveness-spec.md) §4.1 |
| Region | Configured country→region mapping | e.g. SEA, APAC |
| Recruitment market | Organization-defined grouping | Optional |

| Metric | Formula |
|---|---|
| Onboarding rate by region | `onboarded ÷ accepted` grouped by region |
| Supply by region (job lens) | `cv_received` grouped by the **requisition's** region — "how many CVs did our jobs in region R receive" |
| Quality by region | `AVG(overall_score)` grouped by region |
| Efficiency by region | Median time-to-hire grouped by region |

`SPEC-ANLY-004` — Regional analytics use only generalized location data (city/country). Street-level or postal-code data must never reach the analytics store, and regional aggregates below the minimum cell size are suppressed to prevent re-identification.

## 7. Period reviews

### 7.1 Monthly review

| Section | Contents |
|---|---|
| Volume | CVs processed, candidates screened, shortlisted, interviewed, offers, onboarded |
| Rates | Shortlist rate, interview conversion, offer acceptance, onboarding rate |
| Quality | Average score, band distribution, average evidence coverage |
| Efficiency | Median time-to-screen, time-to-shortlist, time-to-hire |
| Comparison | Each metric versus the previous month and the same month last year, with absolute and percentage-point deltas |

`SPEC-ANLY-005` — Period comparisons must state the delta in **percentage points** for rates (August 72% → September 80% = **+8 pp**), never as a percentage of a percentage. This is a frequent and consequential reporting error.

### 7.2 Annual review

Adds: best-performing months, best-performing regions, most successful job categories, highest-performing recruiters (with volume context), average candidate score trend, average time-to-hire trend, offer acceptance trend, onboarding rate trend, and total hiring outcomes.

### 7.3 Personal review

A recruiter's own scope: candidates processed, shortlisted, interviews, offers, onboarded, onboarding rate, top specialization, best-performing region, average candidate score, median time-to-shortlist, override rate, plus each metric against the team median.

`SPEC-ANLY-006` — Personal review comparisons against peers must use medians and must be visible to the recruiter themselves. The platform must not surface individual comparative rankings to peers; manager-level views are role-gated.

> **P0 scope note** ([00](00-product-vision-and-scope.md) §8.1): with a single account there are no peers to compare against — personal review renders the operator's own trend over time instead of a peer median, and peer/manager comparison activates in **P1.5 — Multi-user**. The rule above is not relaxed; it simply has no second party to protect yet.

## 8. Trend analysis

| Requirement | Rule |
|---|---|
| Metrics | Candidates processed, candidate quality, shortlist/interview/offer/acceptance/onboarding rates, average score, time-to-hire |
| Granularity | Daily, weekly, monthly, quarterly, yearly |
| Baseline | Trends display the comparison baseline explicitly (prior period, same period last year, or rolling average) |
| Sample sizes | Every point carries its sample size; low-sample points are visually marked |
| Seasonality | Year-over-year comparison is available for any monthly metric |

## 9. Filtering model

All analytics share one filter set, applied consistently across every panel:

| Filter | Values |
|---|---|
| Date range | Absolute or relative (last 30 days, this quarter, YTD); applied to `occurred_at` |
| Recruiter / owner | One or many; scoped by the viewer's permissions |
| Department | From requisition |
| Position / title | Normalized title |
| Job category | Normalized taxonomy |
| Industry | From requisition |
| Region / country / city | Generalized location; the panel states whether it is the job or the candidate lens ([14](14-talent-supply-and-jd-effectiveness-spec.md) §3) |
| Channel | `requisition.posting_channels` / `raw_candidate.intake_channel` |
| Work mode | `requisition.work_mode` |
| Candidate status | Pipeline stage or processing state |
| Score range | Band or numeric range |
| Requisition status | Draft / active / on hold / closed |

| # | Rule |
|---|---|
| FL-1 | Filters compose with AND; multi-value selections within one filter compose with OR |
| FL-2 | Active filters are always visible; a dashboard must never show filtered numbers that appear unfiltered |
| FL-3 | Filters are encoded in the URL/state so a filtered view is shareable and reproducible |
| FL-4 | Every export records the filters that produced it |
| FL-5 | A user's permission scope is applied **before** filters; a filter can never widen access |

## 10. Dashboard specification

### 10.1 KPI cards

Candidates processed · Shortlisted · Interviewed · Offers · Onboarded · Onboarding rate

Each card shows the current value, the comparison delta, and the period.

### 10.2 Panels

| Panel | Visualization | Notes |
|---|---|---|
| Candidate pipeline | Funnel | Absolute counts plus stage-to-stage conversion |
| Hiring trend | Line | Selected metric over the chosen granularity |
| Onboarding trend | Line | Rate with its denominator labelled |
| Regional performance | Bar or map | Suppressed below the minimum cell size |
| Job category performance | Bar | Volume plus success rate together |
| Recruiter performance | Table | Role-gated; volume shown alongside every rate |
| Score distribution | Histogram | Band boundaries marked |
| Top candidates | Table | Candidate, position, score, coverage, band, status |
| Processing exceptions | Table | `parse_failed`, `privacy_blocked`, `ai_failed` with reasons |
| Talent supply | Table or map by candidate location | Per job category; qualified vs. all; suppressed below k ([14](14-talent-supply-and-jd-effectiveness-spec.md) §5). Full view on S-24 |
| CV signals | Table: signal × outcome | Raw and score-adjusted lift with n; never raw alone ([15](15-cv-signals-and-hiring-outcome-spec.md) §5–§6). Full view on S-26 |
| Hiring difficulty & trend | Table | HDI with its four components and the supply-trend label ([14](14-talent-supply-and-jd-effectiveness-spec.md) §6–§7) |

`SPEC-ANLY-007` — A rate is never displayed without its underlying counts available (on the card or on hover). "82% onboarding rate" from 11 accepted offers must not read the same as 82% from 400.

`SPEC-ANLY-008` — The dashboard is read-only. Shortlist, reject, and override actions live in the candidate views, so a bulk decision can never be triggered from an aggregate view.

## 11. Reporting and export

### 11.1 Candidate report

| Section | Contents |
|---|---|
| Header | Requisition, position, report date, configuration version |
| Candidate | `candidate_id`, plus identity fields **only if** the requesting role permits |
| Score | Overall score, band, confidence level, evidence coverage |
| Breakdown | Per criterion: weight, raw score, contribution, match state, stage |
| Evidence | Quoted evidence with provenance labels |
| Analysis | Strengths, gaps, missing requirements, Why-NOT items |
| Recommendation | Advisory recommendation with rationale |
| Provenance key | Legend explaining `cv_explicit` / `ai_inferred` / `missing` |
| Footer | Model ID, prompt version, engine version, generation timestamp |

### 11.2 Batch summary report

Position, candidates analyzed, band distribution, processing exceptions, top candidates, common strengths, common gaps, average score, average evidence coverage, configuration used.

### 11.3 TA performance report

Recruiter, period, candidates processed, shortlisted, interviews, offers, onboarded, onboarding rate, top specialization, top region, median time-to-shortlist, comparison against team median.

### 11.3a Talent supply report

Job category, period, lens, supply map (all vs. qualified), relocatable supply, Hiring Difficulty Index with components and sample sizes, supply trend (intensity and raw volume), JD effectiveness table where data is sufficient, external benchmarks in a separate sourced block, suppression notes ([14](14-talent-supply-and-jd-effectiveness-spec.md)).

### 11.3b CV signals report

Job category, period, outcome (interview rate, offer rate = offered ÷ interviewed, acceptance), content and presentation signals with raw lift, score-adjusted lift and n side by side, "insufficient data" cells, association-not-causation notice. The fairness variant (admin / TA manager) adds proxy signals per human stage and lists fairness findings ([15](15-cv-signals-and-hiring-outcome-spec.md)).

### 11.4 Export rules

| # | Rule |
|---|---|
| EX-1 | Formats: PDF (presentation), Excel (analysis), CSV (raw data), plus the on-screen view |
| EX-2 | Export content is generated according to the requesting user's permissions — never generated in full and then filtered |
| EX-3 | Every export is audited: actor, scope, filters, row count, format, timestamp |
| EX-4 | Bulk export is a separate permission from single-candidate export |
| EX-5 | Every export carries a footer stating the configuration version, filters, generation time, and a confidentiality notice |
| EX-6 | Scores in exports always appear with confidence and evidence coverage |
| EX-7 | An export containing identity data is watermarked with the recipient's user identity and the generation timestamp |

## 12. Data quality and reconciliation

| # | Rule |
|---|---|
| DQ-1 | Every dashboard figure must reconcile exactly with the operational records when the same filters are applied; an automated reconciliation test runs continuously |
| DQ-2 | Metrics from a scope containing fewer than the minimum sample are labelled low-confidence rather than hidden |
| DQ-3 | Missing outcome data (e.g. no `onboarded` event recorded) is reported as "not recorded", never inferred or interpolated |
| DQ-4 | Late-arriving events (recorded after the period closed) restate the affected period; restatements are visible, not silent |
| DQ-5 | The analytics store contains no C1 identity data ([07](07-security-compliance-and-data-governance-spec.md) §2) |
| DQ-6 | After a candidate erasure, aggregates remain correct while becoming non-attributable |
