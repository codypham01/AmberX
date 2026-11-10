# Workflow 6 — CV Signals & Hiring Outcome

**Goal:** Show, from the organization's own history, which ways of writing a CV go with candidates who reach interview and offer, and which go with candidates who don't. Separate what the score already explains from what people may be reacting to in the CV's presentation, and flag signals that should not matter, such as gaps, photos, or employer brand.

**Claude involvement: none.** Signals are computed by deterministic platform code from data that already exists after [Workflow 2](02-cv-analysis-workflow.md) and [Workflow 3](03-scoring-workflow.md). This workflow makes no extra AI call and adds no AI cost.

**Entry condition:** scored candidates with recorded outcomes (`pipeline_event` reaching interview / offer, [Workflow 4](04-timeframe-reporting-workflow.md) §2) in one job category.

**Spec references:** [15 CV signals & hiring outcome](../02-BA-Specification/15-cv-signals-and-hiring-outcome-spec.md) · [03 Scoring](../02-BA-Specification/03-scoring-and-weighting-engine-spec.md) · [08 Analytics](../02-BA-Specification/08-analytics-and-reporting-spec.md) · research context: [`05-Product-Strategy/04`](../05-Product-Strategy/04-cv-signals-and-offer-reference.md) (VI) / [EN](../05-Product-Strategy/04-cv-signals-and-offer-reference_EN.md)

> **Scope note:** signal capture runs from P0 (step 1). The report (steps 3–7) is **P1**. Offers are rare, so at single-user volume an offer-rate view per category usually needs 6–12 months of history. Until then the panels say "insufficient data".

---

## 1. Overview

```mermaid
flowchart LR
    S1["⚙️ Scoring completes<br/>(Workflow 3)"] --> S2["⚙️ cv_signal_snapshot<br/>content · presentation · proxy"]
    S2 --> S3["⚙️ Join outcomes<br/>pipeline_event"]
    S3 --> S4["⚙️ Raw lift"]
    S4 --> S5["⚙️ Score-adjusted lift<br/>within score bands"]
    S5 --> S6["👤 S-26 CV Signals<br/>content & presentation"]
    S5 --> S7["👤 Fairness panel<br/>proxy signals (admin)"]
    S6 --> S8["👤 Decide: adjust criteria manually<br/>(Workflow 3, versioned)"]
    S7 --> S9["👤 Review interview practice"]
```

---

## 2. Step by step

| # | Actor | Step | Detail |
|---|---|---|---|
| 1 | ⚙️ | Write `cv_signal_snapshot` | At score time, one row per candidate × requisition × criteria version. Content signals (evidence coverage, explicit criteria share, quantified achievements, title match, JD skill overlap, skills in context, recency), presentation signals (summary, length, structure, parse quality, language match, date consistency), proxy signals (gap, gap explained, photo detected, employer / institution tier) stored apart (spec 15 §3) |
| 2 | ⚙️ | Wait for outcomes | Open pipelines are excluded until closed or 60 days without movement (spec 15 §4.2) |
| 3 | ⚙️ | Raw lift | Interview rate, offer rate (`offered ÷ interviewed`), acceptance, with vs without each signal; Wilson intervals |
| 4 | ⚙️ | Score-adjusted lift | The same comparison inside each score band, weighted; bands with < 10 per group skipped (spec 15 §6) |
| 5 | ⚙️ | Apply minimums | ≥ 30 candidates per group and ≥ 10 positive outcomes, else "insufficient data"; k = 5 suppression |
| 6 | 👤 | Review S-26 | Content and presentation signals with raw lift, score-adjusted lift, and n side by side; never raw lift alone |
| 7 | 👤 | Review fairness panel (admin / TA manager) | Proxy signals at each human stage; a proxy signal ≤ 0.8× at equal score is a fairness finding (`cv_signal_fairness_flagged`) |
| 8 | 👤 | Act | Content signal with lift beyond the score → consider a criterion or weight change through Workflow 3 (versioned, audited). Presentation or proxy signal → review interview criteria. Nothing changes automatically |

### What the recruiter sees (example; format only, not data)

```text
CV signals — SAP EAM / Asset Management · offer rate (offered ÷ interviewed)
Source: your organization's recruiting data · 2026-01 → 2026-10

Content                         With   Without   Raw    At equal score   n
≥ 3 quantified achievements     31%    14%       2.2×   1.3×  ← beyond score   64 / 112
Skills shown in project context 27%    15%       1.8×   1.1×             80 / 96
Title matches the job           26%    17%       1.5×   1.0×             70 / 106

Presentation
Has a professional summary      22%    20%       1.1×   1.0×             120 / 56
5+ pages                        —      —         Insufficient data (n = 9)

ℹ "At equal score" compares candidates in the same score band. A difference here is
  an association, not proof of cause, and it does not change any candidate's score.
```

---

## 3. Guardrails (what this workflow will never do)

| # | Never |
|---|---|
| G-1 | Change a score, band, rank, or tie-break from a CV signal (spec 15 `SPEC-CVS-007`) |
| G-2 | Show a per-candidate "CV quality score" (`SPEC-CVS-008`) |
| G-3 | Show raw lift without score-adjusted lift and sample size |
| G-4 | Present proxy signals (gaps, photo, employer / school brand) as advice, or outside the fairness panel |
| G-5 | Compute any signal from name, gender, age, marital status, ethnicity, religion, health, place of origin, or identity data |
| G-6 | Send CV-writing feedback to candidates |
| G-7 | Word a result as cause ("CVs like X will get offers") |

---

## 4. Exit criteria

| Done when |
|---|
| Each signal row for the category renders with raw lift, score-adjusted lift, and n, or states "insufficient data" explicitly |
| Every proxy-signal finding at ≤ 0.8× is visible on the fairness panel and recorded in the audit log |
