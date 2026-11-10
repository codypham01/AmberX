# Workflow 4 — Timeframe Reporting (Daily · Weekly · Monthly · Annual)

**Goal:** Turn accumulated screening and outcome data into period reports that stand up to scrutiny — for a recruiter's own day, a team's week, a function's month, and the organization's year.

**Claude involvement: optional and narrow.** Every number is computed by the platform's analytics engine from operational records. Claude may be used only to *narrate* figures it did not compute, and only under grounding rules (§7). If Claude is unavailable, every report still works.

**Entry condition:** candidates have been scored ([Workflow 3](03-scoring-workflow.md)) and outcomes recorded as pipeline events.

**Spec references:** [08 Analytics & reporting](../02-BA-Specification/08-analytics-and-reporting-spec.md) · [07 §3 Access control](../02-BA-Specification/07-security-compliance-and-data-governance-spec.md)

> **P0/P1 scope note** ([00](../02-BA-Specification/00-product-vision-and-scope.md) §8.1): this workflow describes the target state once multiple roles exist. In the single-user MVP, "a recruiter's own day," "a team's week," "a function's month," and "the organization's year" are all the same one account — every report renders, just with one implicit audience. The `Audience` rows in §4 below (Recruiter, TA Manager, HR, Head of TA, executives...) activate as distinct views in **P1.5 — Multi-user**.

---

## 1. Overview

```mermaid
flowchart LR
    A["Screening activity<br/>Workflows 1-3"] --> B["⚙️ Pipeline events<br/>append-only"]
    A2["👤 Outcome recording<br/>interview · offer · accepted · onboarded"] --> B
    B --> C["⚙️ Analytics engine<br/>deterministic aggregation"]
    C --> D["👤 Choose period<br/>daily · weekly · monthly · annual"]
    D --> E["👤 Apply filters<br/>scoped by permission"]
    E --> F["⚙️ Compute metrics<br/>+ comparison baseline"]
    F --> G["🤖 Optional narration<br/>grounded in the figures"]
    F --> H["👤 Review dashboard"]
    G --> H
    H --> I["👤 Export: PDF · Excel · CSV"]
    I --> J["⚙️ Audit the export"]
```

---

## 2. Prerequisite — the data must exist

Reporting is only as good as what was recorded. The platform generates some events automatically; others require a person.

| Event | Source | Automatic? |
|---|---|---|
| CV received | Upload | ✅ |
| Screened | Scoring completion | ✅ |
| Shortlisted | Recruiter decision | 👤 |
| Rejected (+ reason) | Recruiter decision | 👤 |
| Interviewed | Recruiter entry or ATS import | 👤 |
| Offered | Recruiter entry or ATS import | 👤 |
| Accepted | Recruiter entry or ATS import | 👤 |
| Onboarded | Recruiter entry or ATS import | 👤 |

**Consequence to state plainly:** without recorded outcomes, the funnel ends at "shortlisted". Interview conversion, offer acceptance, onboarding rate, and time-to-hire cannot be produced. Missing outcomes are always reported as "not recorded" — never estimated, never interpolated.

---

## 3. Canonical definitions

Ambiguous definitions are the main reason recruitment reports are distrusted. These are fixed.

| Metric | Formula |
|---|---|
| Screening rate | screened ÷ CVs received |
| Shortlist rate | shortlisted ÷ screened |
| Interview conversion | interviewed ÷ shortlisted |
| Offer conversion | offered ÷ interviewed |
| Offer acceptance rate | accepted ÷ offered |
| **Onboarding rate** | onboarded ÷ **accepted** |
| End-to-end hire rate | onboarded ÷ CVs received |
| Time-to-screen | screened − CV received |
| Time-to-shortlist | shortlisted − CV received |
| **Time-to-hire** | accepted − requisition opened *(requisition level, not candidate level)* |

| # | Reporting rule |
|---|---|
| M-1 | Every rate is labelled with its denominator — "Onboarding rate (of accepted offers): 80%" |
| M-2 | Every rate is displayed with its underlying counts. "82%" from 11 offers must not read like 82% from 400 |
| M-3 | Durations report **median and p90**, never the mean alone — recruitment distributions are strongly right-skewed |
| M-4 | Period-over-period changes for rates are stated in **percentage points** — 72% → 80% is **+8 pp**, not +11% |
| M-5 | Samples below the minimum threshold are marked low-confidence, not hidden |
| M-6 | Candidates in `parse_failed`, `privacy_blocked`, or `ai_failed` count as received but not screened, and are reported in their own bucket |
| M-7 | The funnel counts the **furthest stage reached**, so a candidate rejected after interview still counts as interviewed and totals never shrink retroactively |

---

## 4. The four cadences

Same engine, same definitions, different period and audience.

### 4.1 Daily — "what needs my attention today"

| Aspect | Detail |
|---|---|
| Audience | Recruiter (own work) |
| Purpose | Operational triage, not performance measurement |
| Contents | CVs received and screened today · candidates awaiting review · new Excellent/Strong matches · processing exceptions (blocked, failed, needs review) · interviews scheduled · aging candidates unreviewed 3+ days |
| Comparison | Yesterday, and the trailing 7-day average |
| Caution | Daily volumes are small and noisy — **rates are not shown at daily granularity**, only counts and queues |

| Step | Actor | Action |
|---|---|---|
| D1 | 👤 | Open the dashboard; period defaults to today |
| D2 | ⚙️ | Compute counts and queues from operational records |
| D3 | 👤 | Act on the queues — review pending candidates, retry exceptions |

### 4.2 Weekly — "how did the week go"

| Aspect | Detail |
|---|---|
| Audience | Recruiter and TA Manager (team) |
| Purpose | Throughput and bottleneck detection |
| Contents | Weekly funnel · shortlist rate · interview conversion · average candidate score and evidence coverage · median time-to-screen and time-to-shortlist · exception rate · per-recruiter volume (manager view) |
| Comparison | Prior week and trailing 4-week average |
| Caution | Rates shown with counts; low-sample weeks flagged |

| Step | Actor | Action |
|---|---|---|
| W1 | 👤 | Select the weekly period; optionally filter by recruiter, requisition, or category |
| W2 | ⚙️ | Aggregate; attach the comparison baseline |
| W3 | 👤 | Identify the bottleneck stage — the largest conversion drop |
| W4 | 👤 | Act: adjust criteria ([Workflow 3](03-scoring-workflow.md) §6), source more CVs, or escalate a stalled requisition |

### 4.3 Monthly — "the performance review cadence"

| Aspect | Detail |
|---|---|
| Audience | TA Manager, HR, Head of TA |
| Purpose | Performance management and reporting upward |
| Contents | Full funnel with all conversions · quality (average score, band distribution, average coverage) · efficiency (median time-to-screen, shortlist, hire) · recruiter specialization by category · regional performance · rejection-reason breakdown |
| Comparison | Prior month **and** the same month last year |

| Step | Actor | Action |
|---|---|---|
| M1 | 👤 | Select the month and scope |
| M2 | ⚙️ | Compute all metrics with both comparison baselines |
| M3 | ⚙️ | Suppress any regional or category cell below the minimum size to prevent re-identification |
| M4 | 👤 | Review specialization and regional panels |
| M5 | 👤 | Export for the management pack |

**Example:**

```text
September 2026 · All recruiters

CVs processed           450    (Aug 388)   +62
Screened                441    (Aug 380)
Shortlisted              86    → 19.5% of screened   (Aug 18.1%)  +1.4 pp
Interviewed              42    → 48.8% of shortlisted
Offers                   15    → 35.7% of interviewed
Accepted                 12    → 80.0% of offers
Onboarded                12    → 100% of accepted     (Aug 91.7%)  +8.3 pp

Median time-to-shortlist   2.1 days   (Aug 3.4)
Median time-to-hire       31 days     (Aug 38)
Average candidate score   71.4        Average evidence coverage 86%
Exceptions                 9 (2.0%)   blocked 4 · parse failed 3 · ai failed 2
```

### 4.4 Annual — "did the function perform"

| Aspect | Detail |
|---|---|
| Audience | Head of TA, HR leadership, executives |
| Purpose | Strategic review, planning, and validation of the scoring model itself |
| Contents | Yearly totals and rates · best-performing months, regions, job categories · recruiter performance with volume context · quality and efficiency trends · **score-to-outcome correlation** |
| Comparison | Prior year, with each month plotted for seasonality |

| Step | Actor | Action |
|---|---|---|
| A1 | 👤 | Select the year and organizational scope |
| A2 | ⚙️ | Aggregate; compute trends and rankings |
| A3 | ⚙️ | Compute score-to-outcome correlation per job category |
| A4 | 👤 | Review whether the scoring model actually predicted hiring success |
| A5 | 👤 | Feed conclusions into next year's scoring templates and JD standards |

**Score-to-outcome correlation is the platform's own accuracy check.** If high-scoring candidates are not disproportionately the ones who get hired and stay, the scoring configuration is wrong — that is a product finding, not a data curiosity.

### 4.5 Personal review (any cadence)

A recruiter's own scope: candidates processed, shortlisted, interviews, offers, onboarded, onboarding rate, top specialization, best region, average candidate score, median time-to-shortlist, override rate — each against the **team median**.

Comparisons use medians and are visible to the recruiter themselves. Individual comparative rankings are not surfaced to peers; manager views are role-gated.

---

## 5. Running a report

| Step | Actor | Action | Guard |
|---|---|---|---|
| R1 | 👤 | Open the dashboard or reports screen | |
| R2 | ⚙️ | Apply the user's permission scope | 🔒 Scope is applied **before** filters — a filter can never widen access |
| R3 | 👤 | Choose the period: daily / weekly / monthly / annual, or a custom range | |
| R4 | 👤 | Apply filters: recruiter, department, position, job category, industry, region, country, city, candidate status, score range, requisition status | Filters compose with AND; multi-select within a filter is OR |
| R5 | ⚙️ | Aggregate from operational records | 🔒 The analytics store holds no identity data |
| R6 | ⚙️ | Attach the comparison baseline and sample sizes | |
| R7 | 👤 | Read the KPI cards, funnel, and trend panels | Active filters are always visible — never a filtered number that looks unfiltered |
| R8 | 👤 | Drill into any figure to reach the underlying candidate list | Reconciliation is guaranteed |

| Permission | Sees |
|---|---|
| Recruiter | Own candidates and own performance |
| TA / Head of TA | Team-level data |
| HR / Head of TA | Company-level data |
| Any role without identity permission | Full metrics with candidates shown as `CAND-xxxxxx` |

The dashboard is **read-only**. Shortlist, reject, and override actions live in the candidate views, so no bulk decision can be triggered from an aggregate.

---

## 6. Export

| Step | Actor | Action | Guard |
|---|---|---|---|
| E1 | 👤 | Choose PDF (presentation), Excel (analysis), or CSV (raw) | |
| E2 | ⚙️ | Generate **according to the requesting role** | 🔒 Never generated in full then filtered afterwards |
| E3 | ⚙️ | Stamp the footer: configuration version, filters applied, generation time, confidentiality notice | |
| E4 | ⚙️ | Watermark identity-bearing exports with recipient and timestamp | |
| E5 | ⚙️ | Write an audit entry: actor, scope, filters, row count, format | |
| E6 | 👤 | Distribute internally | Bulk export is a separate permission from single-candidate export |

Candidate-level exports always carry score **with** confidence and evidence coverage, and the provenance key — the same invariant as on screen.

---

## 7. Optional AI narration 🤖

Claude may write the commentary that accompanies a report. It may never produce the numbers.

| # | Rule |
|---|---|
| N-1 | Claude receives only **aggregated, non-identifying figures** — never candidate records, never identity data |
| N-2 | Claude may not compute, estimate, or restate a number differently from the engine |
| N-3 | Every statement must trace to a supplied figure; ungrounded claims are a defect |
| N-4 | Claude must not assert causation from correlation ("onboarding rose because…") — it describes what moved, not why |
| N-5 | Narration is clearly labelled as AI-generated and is editable before sharing |
| N-6 | If narration is unavailable, every report remains complete — commentary is additive, never load-bearing |

**Acceptable:** *"Shortlist rate rose 1.4 pp to 19.5% while CV volume grew 16%. Median time-to-shortlist fell from 3.4 to 2.1 days. Offer acceptance held at 80% on a small base of 15 offers."*

**Not acceptable:** inventing a cause, projecting next month, comparing recruiters judgmentally, or naming a candidate.

---

## 8. Data quality guarantees

| # | Guarantee |
|---|---|
| Q-1 | Every dashboard figure reconciles exactly with the candidate records under the same filters — checked continuously; a mismatch is the highest-severity defect |
| Q-2 | Late-arriving events restate the affected period **visibly**; silent restatement is prohibited |
| Q-3 | A zero denominator shows "n/a" with counts, never 0% |
| Q-4 | Regional and category cells below the minimum size are suppressed to prevent re-identification |
| Q-5 | After a candidate erasure, aggregates remain correct while becoming non-attributable |
| Q-6 | The analytics store never contains identity data |

---

## 9. Review cadence in practice

| When | Who | What they do with it |
|---|---|---|
| Daily | Recruiter | Clear the review queue, retry exceptions, chase aging candidates |
| Weekly | Recruiter + TA Manager | Find the bottleneck stage; adjust criteria or sourcing |
| Monthly | TA Manager, HR | Performance review; spot over-restrictive JDs via mandatory-failure rate |
| Quarterly | Head of TA, Compliance | Fairness audit, privacy posture, score-to-outcome correlation |
| Annually | Leadership | Strategy, headcount planning, scoring-template revision |

---

## 10. Exit criteria

| # | Condition |
|---|---|
| X-1 | The report reflects the selected period, filters, and the user's permission scope |
| X-2 | Every rate carries its denominator and counts; every duration reports median and p90 |
| X-3 | Period comparisons express rate changes in percentage points |
| X-4 | Low-sample and suppressed figures are marked, not hidden |
| X-5 | Every figure reconciles to the underlying records |
| X-6 | No identity data appears in any aggregate, and role-filtered exports are audited |
| X-7 | Any AI narration is labelled, grounded, and editable |

↩️ Findings here feed back into [Workflow 3](03-scoring-workflow.md) — scoring templates, JD criteria, and band thresholds are revised on the evidence these reports produce.
