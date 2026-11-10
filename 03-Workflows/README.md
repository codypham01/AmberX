# 03 — Workflows

**Product:** TA Candidate Scoring & Analytics Tool
**Purpose:** Step-by-step operational walkthroughs — what the **user** does, what the **platform** does, and what **Claude** does, from the first click to the final output.

These are the "how it actually runs" companions to [`../01-User-Requirements`](../01-User-Requirements) (what it must do) and [`../02-BA-Specification`](../02-BA-Specification) (how it is built).

---

## The six workflows

| # | Workflow | Covers | Claude's involvement |
|---|---|---|---|
| 1 | [Upload & Anonymization](01-upload-and-anonymization-workflow.md) | JD upload, CV upload (single / mass / folder / archive), PII detection, redaction, Privacy Gate, leak prevention | **None.** Claude is not called anywhere in this workflow |
| 2 | [CV Analysis](02-cv-analysis-workflow.md) | Single and mass analysis of CVs against a JD | **Yes** — evidence extraction and assessment only |
| 3 | [Scoring](03-scoring-workflow.md) | Criteria/weights, score computation, breakdown, review, override, recalculation | **None.** The score is computed by the platform |
| 4 | [Timeframe Reporting](04-timeframe-reporting-workflow.md) | Daily, weekly, monthly, annual reports | **Optional** — narration of figures it did not compute |
| 5 | [Talent Supply & JD Check](05-talent-supply-and-jd-check-workflow.md) | Pre-posting JD Check, posting metadata, supply map by candidate location, hiring difficulty, supply trend, JD effectiveness | **Optional** — a JD wording suggestion only, after a PII scan of the JD; never candidate data |
| 6 | [CV Signals & Hiring Outcome](06-cv-signals-and-outcome-workflow.md) | CV signal snapshot at score time, raw and score-adjusted lift vs. interview / offer, presentation-bias check on proxy signals | **None** |

## The three actors

Every step in these documents is assigned to exactly one actor. The separation is the product's core safety argument, not a formatting choice.

| Actor | Does | Never does |
|---|---|---|
| **User** | Uploads, configures, reviews, decides, exports | Is never bypassed on a decision that affects a candidate |
| **Platform** | Parses, detects PII, anonymizes, gates, computes scores, aggregates analytics, audits | Never sends anything to Claude without a Privacy Gate approval |
| **Claude** | Reads an anonymized profile against a JD, returns evidence and assessments per criterion | Never sees identity data, never computes the score, never makes a decision, never sees a raw CV file |

## What Claude does and does not receive

This is the single most important thing to understand before reading the workflows.

| Claude receives | Claude never receives |
|---|---|
| A pseudonymous ID (`CAND-000412`) | Name, email, phone, address, social URLs |
| Skills, experience, career history, education, certifications, languages | Photograph, date of birth, age, gender, marital status |
| City and country only | Street address, postal code, GPS |
| The structured JD and its criteria list | Government IDs, financial data — under any configuration |
| A task instruction | The criterion weights, or the original CV file |

## Reading order

New to the product: 1 → 2 → 3 → 4, in order. They form one continuous journey — a JD and a folder of CVs go in at the start of workflow 1, and a quarterly performance report comes out at the end of workflow 4. Workflow 5 wraps around that journey: its Part A (JD Check) runs at JD upload, before workflow 1's CV intake; its Part B reads the history that workflows 1–4 accumulate. Workflow 6 also reads that history, from the CV side.

| If you are | Start with |
|---|---|
| A recruiter learning the tool | [1](01-upload-and-anonymization-workflow.md) then [2](02-cv-analysis-workflow.md) |
| Security / legal reviewing the privacy claim | [1](01-upload-and-anonymization-workflow.md) §5–§8 |
| An engineer implementing | All six, alongside [`../02-BA-Specification`](../02-BA-Specification) |
| A TA manager | [3](03-scoring-workflow.md) §7, [4](04-timeframe-reporting-workflow.md), [5](05-talent-supply-and-jd-check-workflow.md) and [6](06-cv-signals-and-outcome-workflow.md) |
| Writing or reviewing a JD | [5](05-talent-supply-and-jd-check-workflow.md) §3 |

## Notation

| Symbol | Meaning |
|---|---|
| 👤 | User step |
| ⚙️ | Platform step (deterministic code — no AI) |
| 🤖 | Claude step |
| 🔒 | Privacy control point |
| ⛔ | Gate: work stops here if the condition is unmet |
| ↩️ | Loop back to an earlier step |

## Note on scope

Workflow 4 covers **daily and weekly** reporting in addition to monthly and annual. The source requirements document ([FR-015 – FR-017](../01-User-Requirements/TA_Candidate_Scoring_Analytics_Tool_Requirements.md)) specifies monthly, annual, and personal reviews only. Daily and weekly cadences are documented here as the operational extension of the same aggregation engine — no new data is required for them, only a different period filter. They should be reflected back into the requirements document when it is next revised.

Workflow 5 traces to FR-020 – FR-022 (requirements §71–73, added 2026-11-09) and to [spec 14](../02-BA-Specification/14-talent-supply-and-jd-effectiveness-spec.md). Workflow 6 traces to FR-023 – FR-024 (§74–75) and to [spec 15](../02-BA-Specification/15-cv-signals-and-hiring-outcome-spec.md).
