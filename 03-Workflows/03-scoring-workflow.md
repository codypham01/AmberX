# Workflow 3 — Scoring, Review & Decision

**Goal:** Turn Claude's evidence into a defensible number, band, confidence figure, and coverage figure — then let the recruiter review, compare, override, and decide.

**Claude involvement: none.** The score is computed entirely by the platform's scoring engine from stored evidence plus the stored configuration. This is what makes scores reproducible, auditable, and unchanged by model variation.

**Entry condition:** the candidate has a validated `ai_analysis` from [Workflow 2](02-cv-analysis-workflow.md).

**Spec references:** [03 Scoring engine](../02-BA-Specification/03-scoring-and-weighting-engine-spec.md) · [05 Explainability](../02-BA-Specification/05-explainability-and-ai-output-contract-spec.md) · [09 S-09/S-10/S-11](../02-BA-Specification/09-ux-ui-and-screen-spec.md)

---

## 1. Overview

```mermaid
flowchart TD
    A["Stored evidence from Workflow 2"] --> B["⚙️ Stage 1: Hard filter<br/>mandatory rules"]
    B --> C["⚙️ Stages 2-7<br/>skills · experience · industry · credentials · location/language · quality"]
    C --> D["⚙️ Weighted aggregation"]
    D --> E["⚙️ Apply mandatory effects"]
    E --> F["⚙️ Band · Confidence · Evidence Coverage"]
    F --> G["👤 Review breakdown, Why / Why-NOT"]
    G --> H{"👤 Decision"}
    H -->|Shortlist| I["Pipeline event: shortlisted"]
    H -->|Reject + reason| J["Pipeline event: rejected"]
    H -->|Override + reason| K["Override stored beside engine score"]
    H -->|Adjust configuration| L["criteria_version++ · scores marked stale"]
    L -.↩️ no new AI call.-> B
    I --> M["➡️ Workflow 4 analytics"]
    J --> M
    K --> M
```

---

## 2. The configuration being applied

Set in [Workflow 1](01-upload-and-anonymization-workflow.md) Stage A, frozen as a version, and stored as a snapshot on every score so a historical result stays explainable.

| Element | Example |
|---|---|
| Criteria and weights | Experience 30 · Technical 25 · Industry 15 · Education 10 · Certification 10 · Location 5 · Soft skills 5 = **100%** |
| Mandatory rules | "5+ years SAP" → score penalty 15% · "S/4HANA" → hard reject · "English" → warning only |
| Band thresholds | Excellent ≥ 90 · Strong ≥ 80 · Good ≥ 70 · Moderate ≥ 60 · Low below |
| Unknown-data policy | Per criterion: neutral partial (default) · zero · exclude and renormalize |

---

## 3. The scoring pipeline ⚙️

| Stage | What it does | Source |
|---|---|---|
| 1. **Hard filter** | Evaluates mandatory rules; produces status and per-rule findings | Deterministic fields + AI findings |
| 2. **Semantic skill matching** | Matches equivalent terms — "Asset Management" ≈ "EAM" | AI-assessed |
| 3. **Experience matching** | Depth, recency, relevance against required years | Hybrid |
| 4. **Industry matching** | Domain overlap | AI-assessed |
| 5. **Credentials** | Education level and certifications, including equivalence | Hybrid |
| 6. **Location & language** | Generalized location and stated language levels | Deterministic |
| 7. **Profile quality** *(optional)* | Progression coherence, tenure stability | Hybrid |

A candidate who fails a hard-reject rule is **still scored and still visible**, with the failure shown. Hiding a candidate is a recruiter action, never an engine action.

---

## 4. The calculation

### 4.1 Per criterion

| Match state | Raw score |
|---|---|
| `matched` | 100 |
| `partially_matched` | 40–80, with the reason recorded |
| `not_matched` | 0 (evidenced absence) |
| `unknown` | **50 by default** — missing data is not read as failure |

If a criterion requires evidence and the support is inference only, the raw score is capped (default 70) and the cap is shown in the breakdown.

### 4.2 Aggregate

```text
base_score = Σ (raw_score × weight) / 100
```

### 4.3 Mandatory effects

| Failure action | Effect |
|---|---|
| Warning only | No score change; finding displayed |
| Score penalty | `score × (1 − penalty%)` per failed rule |
| Hard reject | Score capped at the top of the Low band (default 59) |

A rule that cannot be evaluated for lack of data defaults to a **warning**, never a failure.

### 4.4 The three figures the user sees together

| Figure | Meaning |
|---|---|
| **Score + band** | The weighted result, labelled against configured thresholds |
| **Confidence** | How trustworthy the score is, from field completeness, parse quality, evidence directness, and source consistency |
| **Evidence coverage** | Share of criteria backed by evidence quoted from the CV rather than inferred |

These always render together. A 91 built on 60% coverage must never look like an 89 built on 96% coverage.

### 4.5 Worked example

```text
CAND-000412 · Senior SAP EAM Consultant · criteria_version 3

Relevant Experience   93 × 30%  = 27.90   ✔ evidence: "7 years SAP delivery, 3 projects"
Technical Skills      92 × 25%  = 23.00   ✔ evidence: "S/4HANA EAM implementation 2021-2024"
Industry Experience   87 × 15%  = 13.05   ✔ evidence: "manufacturing client"
Education             90 × 10%  =  9.00   ✔ evidence: "BSc Information Systems"
Certification         70 × 10%  =  7.00   ⚠ inferred only → capped at 70
Location              80 ×  5%  =  4.00   ✔ Ho Chi Minh City, Vietnam
Soft Skills           50 ×  5%  =  2.50   ? not stated → neutral
                                 ───────
base score                        86.45

Mandatory: 5+ yrs SAP  ✔ met      S/4HANA ✔ met      English ? unknown → warning

FINAL   86.45 / 100 · Strong Match · Confidence High (84) · Evidence Coverage 83%
        ⚠ English proficiency not confirmed — validate with candidate
```

---

## 5. Review 👤

| Step | Actor | Action |
|---|---|---|
| R1 | 👤 | Open the ranked list — score, band, confidence, coverage, mandatory status per row |
| R2 | 👤 | Sort and filter (score, criterion score, location, education, certification, mandatory status). Filters narrow the list; they never change a score |
| R3 | 👤 | Open a candidate's **score breakdown** — criterion, weight, raw score, contribution, match state, stage, and the quoted evidence |
| R4 | 👤 | Read **Why this candidate** — strengths, gaps, mandatory findings, recommendation |
| R5 | 👤 | Read **Why NOT** — equal prominence, one click away, never optional |
| R6 | 👤 | Compare 2–5 candidates side by side |
| R7 | 👤 | Open the original CV where permitted — audited every time |

### Reading provenance

| Label | Means | Effect |
|---|---|---|
| **CV-explicit** | Stated in the candidate's own document | Counts toward coverage; full credit possible |
| **AI-inferred** | Concluded by the model, with its basis stated | Excluded from coverage; capped where evidence is required |
| **Missing** | Not in the document | Neutral by default — something to validate, never a negative |

### Reading "Why NOT"

| Type | Example wording |
|---|---|
| `validation_needed` | "Notice period not stated — confirm with candidate" |
| `confirmed_concern` | "No regulated-industry experience found in profile" |

The system never concludes unsuitability from absent data. "Why NOT" items never change the score — they inform the person who decides.

---

## 6. Adjusting the configuration ↩️

Reviewing real candidates is where a misconfigured criterion becomes visible.

| Step | Actor | Action | Guard |
|---|---|---|---|
| C1 | 👤 | Change weights, add or remove a criterion, change a mandatory rule, or move a band threshold | ⛔ Weights must still total 100% |
| C2 | ⚙️ | Warn: "N candidates will be marked stale" | Shown before saving |
| C3 | ⚙️ | Increment `criteria_version`; mark affected scores stale | Stale scores stay visible with a persistent marker |
| C4 | 👤 | Trigger recalculation | |
| C5 | ⚙️ | Re-run the pipeline **from stored evidence** | 💰 **No AI call, no cost** — unless a brand-new criterion has no existing evidence, in which case only those candidates are re-analyzed |
| C6 | ⚙️ | Produce new scores, breakdowns, confidence, and coverage together | Old versions retained in history |
| C7 | ⚙️ | Log the change and the recalculation | Actor, timestamp, before and after |

Adjusting a band threshold changes labels only — never the underlying score.

---

## 7. Decisions 👤

| Decision | What happens | Required |
|---|---|---|
| **Shortlist** | Pipeline event recorded; candidate advances | — |
| **Reject** | Pipeline event recorded with a reason | Reason from a configurable list or free text |
| **Override score** | Stored **beside** the engine score, never replacing it; ranking uses it and marks the row | Reason mandatory |
| **Add note** | Visible to others with access to the requisition | — |
| **Bulk action** | Confirmation names the exact count and filter | Explicit confirmation |

| # | Rule |
|---|---|
| D-1 | No candidate is ever shortlisted, rejected, or hidden without a recorded human action |
| D-2 | An override never deletes the AI/engine value — both remain retrievable |
| D-3 | A decision taken on a stale score is permitted but records that fact and the version referenced |
| D-4 | Every decision is written to the audit log with actor and timestamp |
| D-5 | Rejection reasons feed both the dashboard breakdown and the improvement of future criteria |

---

## 8. Recording outcomes

Screening decisions alone do not produce recruitment analytics — outcomes do. This step is what makes [Workflow 4](04-timeframe-reporting-workflow.md) possible.

| Step | Actor | Action |
|---|---|---|
| O1 | 👤 | As the process advances, record: interviewed → offered → accepted → onboarded (or rejected / withdrawn) |
| O2 | ⚙️ | Store each as an append-only pipeline event with a business date distinct from the recording date |
| O3 | ⚙️ | *(Optional)* Import outcomes from an ATS with an external reference |
| O4 | ⚙️ | Feed the analytics engine |

**Without outcome data, the funnel stops at "shortlisted" and conversion, time-to-hire, and onboarding-rate reporting cannot be produced.** Missing outcomes are reported as "not recorded" — never inferred.

---

## 9. Exception handling

| Situation | Behavior |
|---|---|
| Every criterion resolves to `unknown` | Candidate is scored but flagged as effectively unassessable, with near-zero coverage; the user is pointed to the original CV |
| Candidate missing data for a mandatory rule | Warning by default, not a failure |
| Breakdown does not reconcile to the total | A defect, not a display tolerance — reconciliation is enforced to 0.01 |
| Two users change the configuration at once | Second save is rejected with a conflict notice; both attempts are audited |
| A prohibited attribute is proposed as a criterion | Rejected at save time and audited |
| Score requested before parsing completes | Blocked with "still processing" — never a partial score |

---

## 10. Fairness guarantees

| # | Guarantee |
|---|---|
| F-1 | Contact details, photograph, age, gender, marital status, religion, ethnicity, and health have no scoring pathway — the configuration cannot express them as criteria |
| F-2 | A redacted CV and its original produce the same score for the same professional content |
| F-3 | Two candidates with identical professional evidence and different identity data receive identical scores — regression-tested with paired profiles |
| F-4 | Score outcomes can be audited for correlation with protected characteristics, by an authorized reviewer, using data held outside the scoring path |
| F-5 | The same configuration applied twice to the same evidence yields the same number, every time |

---

## 11. Exit criteria

| # | Condition |
|---|---|
| X-1 | Every analyzed candidate has a score, band, confidence, and coverage figure |
| X-2 | Every score reconciles to its breakdown, with mandatory effects itemized |
| X-3 | Every criterion line carries evidence or an explicit unknown state |
| X-4 | The configuration snapshot and engine version are stored with each score |
| X-5 | Decisions are recorded with actor, timestamp, and reason where required |
| X-6 | Overrides preserve the original engine value |
| X-7 | Pipeline events exist for every decision, ready for reporting |

➡️ Continue to [Workflow 4 — Timeframe Reporting](04-timeframe-reporting-workflow.md).
