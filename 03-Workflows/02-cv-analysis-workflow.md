# Workflow 2 — CV Analysis (Single & Mass)

**Goal:** Have Claude read each anonymized candidate profile against the JD's criteria and return evidence-backed assessments — for one candidate interactively, or for hundreds in a batch.

**Claude involvement: yes — and only here.** Claude extracts evidence and assesses fit per criterion. It does not compute the score, does not rank, does not decide, and does not see identity data.

**Entry condition:** the candidate completed [Workflow 1](01-upload-and-anonymization-workflow.md) with a Privacy Gate approval. Without a valid token there is no path to an AI call.

**Spec references:** [04 Claude integration](../02-BA-Specification/04-claude-integration-spec.md) · [05 Explainability](../02-BA-Specification/05-explainability-and-ai-output-contract-spec.md) · [10 §5 Batch orchestration](../02-BA-Specification/10-system-architecture-and-data-flow-spec.md)

---

## 1. Overview

```mermaid
sequenceDiagram
    participant U as 👤 User
    participant P as ⚙️ Platform
    participant C as 🤖 Claude

    U->>P: Run analysis (1 candidate or a batch)
    P->>P: Verify Privacy Gate token per candidate
    Note over P: ⛔ No token → no call, ever
    P->>P: Build request: system prompt + structured JD + criteria + AI_CV
    P->>C: Anonymized payload (schema-constrained)
    C->>C: Assess each criterion, quote evidence
    C-->>P: Structured assessment (no score, no decision)
    P->>P: Validate: stop reason → schema → PII re-scan → grounding
    P->>P: Store ai_analysis, consume token
    P-->>U: Evidence ready → Workflow 3 computes the score
```

---

## 2. What is sent, and what comes back

### 2.1 The request

| Block | Contents | Cached |
|---|---|---|
| System prompt | Role, rules, provenance definitions, prohibitions | ✅ stable across all requests |
| Structured JD | Title, seniority, industry, city/country, required experience, skills, education, certifications, languages | ✅ stable per requisition |
| Criteria list | `criterion_id`, name, type, classification, expected value | ✅ stable per configuration version |
| Mandatory rules | Description and condition summary — report met / not met / unknown | ✅ stable |
| **Candidate `AI_CV`** | Pseudonymous ID, professional profile, redacted narrative | ❌ unique per candidate — placed **last** |
| Task instruction | Assess each criterion, quote evidence, state provenance and confidence | ✅ stable |

Two deliberate omissions:

| Omitted | Why |
|---|---|
| **Criterion weights** | Sending weights invites the model to pre-weight its judgment, which corrupts the separation between assessment and scoring, and would make weight changes require a new AI call |
| **The original CV file** | Files carry photographs, headers, and metadata. Only redacted structured text is transmitted |

### 2.2 The response

Claude returns a schema-constrained object:

| Field | Contents |
|---|---|
| `criterion_assessments[]` | Per criterion: match state, assessment, quoted evidence, provenance, confidence |
| `mandatory_findings[]` | Per rule: met / not met / unknown, with evidence |
| `strengths[]`, `weaknesses[]`, `missing_requirements[]` | Each with an evidence reference and provenance |
| `why_not_items[]` | Typed `validation_needed` or `confirmed_concern` |
| `recommendation` | `proceed` / `review` / `reject_suggested` — advisory only |
| `model_confidence` | The model's own certainty, distinct from the platform's Confidence Score |

The schema contains **no** score, percentage, rank, or decision field, and unknown fields are rejected.

### 2.3 The rules Claude operates under

| # | Rule given to the model |
|---|---|
| 1 | Use only the supplied JD and profile — never introduce outside facts |
| 2 | Quote the evidence relied on for every criterion |
| 3 | Label provenance: `cv_explicit`, `ai_inferred`, or `missing` |
| 4 | Missing information is not a negative finding — report it as missing, or as something to validate |
| 5 | Do not compute a score, percentage, rank, or hiring decision |
| 6 | Do not infer age, gender, race, religion, marital status, health, orientation, political affiliation, contact details, or address — the profile is anonymized |
| 7 | Evaluate only job-related qualifications |
| 8 | If the profile is too sparse to assess a criterion, return `unknown` rather than guessing |

---

## 3. Path A — Single candidate (interactive)

Use when one CV arrives, or when re-analyzing after a correction.

| Step | Actor | Action | Output / Guard |
|---|---|---|---|
| A1 | 👤 | Open the candidate and select **Analyze** | |
| A2 | ⚙️ | Verify the Privacy Gate token: valid, unexpired, content hash matches | ⛔ Invalid → re-run anonymization first; no call is made |
| A3 | ⚙️ | Check the request hash against recent analyses | Identical request within the retention window → reuse the stored result, no duplicate charge |
| A4 | ⚙️ | Assemble the request; set the schema, adaptive thinking, and effort level | |
| A5 | 🤖 | Assess each criterion against the profile; quote evidence; label provenance | Typically seconds |
| A6 | ⚙️ | **Validate — four checks in order** | See §5 |
| A7 | ⚙️ | Store `ai_analysis` with model ID, prompt version, token usage, latency; consume the token | |
| A8 | ⚙️ | Hand off to the Scoring Engine | ➡️ [Workflow 3](03-scoring-workflow.md) |
| A9 | 👤 | Review the result | Candidate state `scored` |

**User experience:** a single spinner is never acceptable — the candidate shows a named state (`ai_processing`) with elapsed time throughout.

---

## 4. Path B — Mass analysis (batch)

Use for any upload above the batch threshold (default 25 candidates). This is the normal path for folder and archive uploads.

### 4.1 Submission

| Step | Actor | Action | Output / Guard |
|---|---|---|---|
| B1 | 👤 | Select **Analyze all** on the requisition, or submit directly after upload | |
| B2 | ⚙️ | Show the pre-flight summary: candidate count, criteria version, estimated processing time and cost | Cost is estimated from a token count of the assembled prompts |
| B3 | 👤 | Confirm | ⛔ Nothing is charged or processed before confirmation |
| B4 | ⚙️ | Create the batch and **pin it to the current `criteria_version`** | Later configuration changes do not alter an in-flight batch |
| B5 | ⚙️ | Return a job handle immediately | The user may close the browser; processing continues server-side |

### 4.2 Processing

| Step | Actor | Action | Guard |
|---|---|---|---|
| B6 | ⚙️ | Queue one work item per candidate, each independently retryable | Per-item state persisted before and after every stage |
| B7 | ⚙️ | Filter to candidates holding a valid gate token | Blocked candidates never enter the AI queue |
| B8 | ⚙️ | Submit via the asynchronous batch pathway, one request per candidate keyed by `custom_id` | ~50% lower cost than interactive calls |
| B9 | 🤖 | Assess each candidate independently | Results return **in any order** |
| B10 | ⚙️ | Correlate results by `custom_id` only — never by position | A mis-correlation would attach one candidate's evidence to another |
| B11 | ⚙️ | Validate every response individually (§5) | A failure isolates to that candidate |
| B12 | ⚙️ | Score each validated candidate as it completes | Results appear progressively, not only at the end |
| B13 | ⚙️ | Update the live funnel | Uploaded → parsed → privacy-approved → analyzed → scored |

### 4.3 Monitoring and completion

| Step | Actor | Action |
|---|---|---|
| B14 | 👤 | Watch progress, or leave — the job runs server-side |
| B15 | ⚙️ | Complete only when **every** candidate is in a terminal state |
| B16 | ⚙️ | Notify with outcome counts — no candidate content in the notification |
| B17 | 👤 | Review the exceptions list and decide what to retry |

**Example completion:**

```text
Batch BATCH-0091 · Senior SAP EAM Consultant · completed with exceptions

287 CVs submitted
├── 279 scored
├──   4 privacy_blocked   (unredacted government ID: 3, photo extraction failed: 1)
├──   3 parse_failed      (image-only PDF, OCR unavailable)
└──   1 ai_failed         (schema validation failed twice)

Band distribution (279 scored)
Excellent  12 · Strong 41 · Good 88 · Moderate 94 · Low 44
```

### 4.4 Controls

| Control | Behavior |
|---|---|
| Pause | Stops new submissions; in-flight items finish; completed work is retained |
| Resume | Continues from persisted per-item state — no reprocessing, no double charge |
| Cancel | Confirms the exact effect on in-flight work before stopping |
| Add more CVs | Allowed at any time; new candidates join the current configuration version |

---

## 5. Validation — four checks, in order ⛔

Every response, from either path, passes all four before any part of it is stored.

| # | Check | What it catches | On failure |
|---|---|---|---|
| V1 | **Stop reason** | Refusal, or truncation at the output limit | Refusal → record category, mark `ai_failed`. Truncation → retry once with a higher limit |
| V2 | **Schema** | Malformed or unexpected structure | One corrective retry, then `schema_failed` — nothing partial stored |
| V3 | **PII re-scan** 🔒 | Any email, phone, URL, ID, or name-shaped string in the output | Redact the span, mark `pii_detected_redacted`, raise a **privacy incident** — it signals an upstream detection gap |
| V4 | **Grounding** | Quoted evidence that does not exist in the supplied profile | Strip the quote, downgrade that criterion to `unknown`; beyond the threshold → `grounding_failed` |

`SPEC` — A response failing V2 or V4 beyond threshold is never partially stored. The candidate ends in `ai_failed` with a reason, and the user can retry.

---

## 6. Reliability

| Situation | Behavior | User impact |
|---|---|---|
| Timeout or connection error | Retry with exponential backoff, bounded attempts | Transparent |
| Rate limited | Honor the provider's retry delay, reduce concurrency automatically | Job shows "throttled by provider" and keeps going |
| Provider outage | Batch pauses resumably; uploads, parsed data, anonymized profiles, and existing scores all preserved | Everything except new analysis stays usable |
| Model refuses a request | Recorded with its category and surfaced plainly | Candidate marked `ai_failed`; user may retry |
| Budget ceiling reached | Batch pauses in a resumable state | Admin raises the budget or resumes later |
| Duplicate request | Reused by request hash | No duplicate charge |
| Retry after token expiry | Anonymization and the gate re-run first | ⛔ A retry can never bypass the gate |

---

## 7. Cost control

| Lever | Effect |
|---|---|
| Prompt caching | The system prompt, JD, and criteria are identical across every candidate in a requisition — caching that prefix is the largest single saving. The candidate profile is placed last so it never invalidates the cache |
| Batch pathway | Roughly half the cost of interactive calls for the same work |
| Request deduplication | Identical analyses are never paid for twice |
| Recalculation without AI | Changing weights re-runs scoring only — no new AI call ([Workflow 3](03-scoring-workflow.md) §6) |
| Pre-flight estimate | The user sees estimated cost before confirming a batch |
| Budget alerts and stop | Thresholds warn; the hard stop pauses rather than fails |

---

## 8. Exit criteria

| # | Condition |
|---|---|
| X-1 | Every eligible candidate has a stored, fully validated `ai_analysis` |
| X-2 | Every assessment carries quoted evidence and a provenance label |
| X-3 | No stored output contains PII |
| X-4 | Every evidence quote is traceable to the profile that was sent |
| X-5 | Model ID, prompt version, and token usage are recorded for every analysis |
| X-6 | Failed and blocked candidates are visible with reasons |
| X-7 | Approval tokens are consumed and cannot be replayed |

➡️ Continue to [Workflow 3 — Scoring](03-scoring-workflow.md).
