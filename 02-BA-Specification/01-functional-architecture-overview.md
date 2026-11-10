# 01 — Functional Architecture Overview

## 1. Purpose

A single map of the system's components, what each owns, what it must never do, and how a request travels between them. Field-level schemas live in [02](02-data-model-spec.md); the deployment and runtime view lives in [10](10-system-architecture-and-data-flow-spec.md).

## 2. Component inventory

| # | Component | Owns | Must never |
|---|---|---|---|
| C1 | **Identity & Access** | Authentication, roles, permission enforcement, session management | Grant access to original CV data based on client-side role claims |
| C2 | **Document Intake** | Single / multi-file / folder / archive intake, recursive traversal and filtering, archive expansion within limits, virus and type validation, size and count caps, checksum dedup, immutable original-file storage | Modify or overwrite an original uploaded file; expand an archive outside its limits; skip a file without reporting it |
| C3 | **JD Parser** | Text extraction from JD files, structured JD attribute extraction, criteria proposal | Auto-apply criteria without recruiter confirmation |
| C4 | **CV Parser** | Text/OCR extraction, structured candidate record production, parse-confidence scoring | Silently guess a field below the confidence threshold |
| C5 | **PII Detection Engine** | Detecting PII entities in parsed content (regex, NER, layout, rules, AI-assisted) | Persist detected raw PII values into logs |
| C6 | **Anonymization Engine** | Applying redaction / masking / field replacement / generalization; producing the `AI_CV` | Emit an `AI_CV` containing an unresolved PII entity |
| C7 | **Privacy Gate** | Validating that an `AI_CV` is safe; issuing or refusing an AI-processing approval | Be bypassable by any caller, flag, or configuration |
| C8 | **Claude Connector** | Building requests, calling the Anthropic API, caching, batching, retry, cost accounting | Send any payload not accompanied by a valid Privacy Gate approval |
| C9 | **AI Response Validator** | Schema validation of model output, second-pass PII scan, grounding checks | Store or display an unvalidated model response |
| C10 | **Scoring Engine** | Applying weights, mandatory rules, and bands; computing score, confidence, coverage | Delegate the final score value to the model |
| C11 | **Explainability Module** | Assembling breakdown, evidence, provenance, Why / Why-NOT views | Present an inference with the same status as a confirmed fact |
| C12 | **Deduplication Service** | Detecting duplicate candidates, proposing merges, maintaining the unified profile | Auto-merge below the configured confidence threshold |
| C13 | **Decision & Audit Service** | Overrides, notes, shortlist/reject, configuration changes, immutable audit log | Delete or rewrite an audit entry |
| C14 | **Batch Orchestrator** | Job lifecycle for multi-CV processing: queueing, concurrency, progress, resume | Mark a job complete while any CV is in an indeterminate state |
| C15 | **Analytics Engine** | Funnel/conversion/specialization/regional/period aggregations | Compute a metric from a source other than the operational records |
| C16 | **Reporting & Export** | Candidate reports, TA performance reports, PDF/Excel/CSV generation | Export PII to a user whose role cannot view it |
| C17 | **Configuration Service** | Scoring templates, bands, mandatory-rule types, privacy policy, AI settings | Allow a prohibited privacy setting (see [06](06-privacy-anonymization-engine-spec.md) §"Non-configurable") |
| C18 | **Notification Service** | Batch completion, long-job status, failure alerts | Include candidate PII in a notification payload |
| C19 | **Location Resolver** | Mapping generalized city/country strings to `location_reference` (aliases, legacy units after the 2025 VN merger), location review queue ([14](14-talent-supply-and-jd-effectiveness-spec.md) §4.1) | Call an AI model to guess a location, or store district/street-level data |
| C20 | **JD Check** | JD feature snapshot, rule-based checks JC-1 … JC-7, market-context assembly ([14](14-talent-supply-and-jd-effectiveness-spec.md) §9) | Block or rewrite a JD; send a JD to Claude before a PII scan |
| C21 | **Talent Supply Analytics** (part of C15) | Supply map, Hiring Difficulty Index, supply trend, JD effectiveness, curated external benchmarks ([14](14-talent-supply-and-jd-effectiveness-spec.md) §5–§10) | Feed any figure back into a candidate score; blend external benchmarks into own-data metrics |
| C22 | **CV Signal Analytics** (part of C15) | Deterministic CV signal snapshot at score time; raw and score-adjusted lift vs. interview / offer; presentation-bias check on proxy signals ([15](15-cv-signals-and-hiring-outcome-spec.md)) | Change any score, band or rank; show a per-candidate CV quality score; call an AI model; read identity data |

> **C1 / P0 scope note:** single account (`admin` role) — server-side authorization (`AC-1`) and audit-on-access (`AC-5`) are built from P0 day one; role/team-scoping (`AC-2`) activates in **P1.5 — Multi-user** ([00](00-product-vision-and-scope.md) §8.1) when there's a second account to scope against.

## 3. Component interaction map

```mermaid
flowchart TD
    U["User<br/>(Recruiter / TA / HR / Manager / Admin)"] --> C1["C1 Identity & Access"]
    C1 --> C2["C2 Document Intake"]

    C2 --> C3["C3 JD Parser"]
    C2 --> C4["C4 CV Parser"]

    C3 --> CFG["C17 Configuration<br/>criteria + weights + mandatory rules"]
    C4 --> C5["C5 PII Detection"]
    C5 --> C6["C6 Anonymization"]
    C6 --> C7["C7 Privacy Gate"]

    C7 -->|approved| C8["C8 Claude Connector"]
    C7 -->|blocked| BLOCK["Processing blocked<br/>reason recorded"]

    C8 --> C9["C9 AI Response Validator"]
    C9 --> C10["C10 Scoring Engine"]
    CFG --> C10
    C4 --> C12["C12 Deduplication"]
    C12 --> C10

    C10 --> C11["C11 Explainability"]
    C11 --> UI["Candidate results<br/>score / breakdown / why / why-not"]

    UI --> C13["C13 Decision & Audit"]
    C13 -->|override → recalculate| C10
    C13 --> C15["C15 Analytics Engine"]

    C14["C14 Batch Orchestrator"] -.orchestrates.-> C4
    C14 -.orchestrates.-> C7
    C14 -.orchestrates.-> C8
    C14 -.orchestrates.-> C10
    C14 --> C18["C18 Notifications"]

    C15 --> C16["C16 Reporting & Export"]
```

## 4. The two mandatory gates

Two points in the flow are **gates**, not steps. A gate refuses to pass work forward when its condition is unmet, and the refusal is a recorded, user-visible state — never a silent fallthrough.

| Gate | Condition to pass | On failure |
|---|---|---|
| **Privacy Gate** (C7) | The `AI_CV` contains zero unresolved PII entities of a blocking category, and every configured redaction rule was applied successfully | AI processing is blocked for that candidate; the candidate is marked `privacy_blocked` with the failing categories; the batch continues with other candidates |
| **AI Response Validator** (C9) | The response validates against the expected schema **and** contains no detected PII **and** every cited evidence string is traceable to the supplied input | Response is rejected; one bounded retry is attempted; on repeat failure the candidate is marked `ai_failed` and no partial data is stored |

`SPEC-ARCH-001` — The Claude Connector must reject any call whose request context lacks a valid, unexpired Privacy Gate approval token for every candidate payload it contains.

`SPEC-ARCH-002` — Neither gate may be disabled by configuration, feature flag, environment variable, or admin setting in any environment that processes real candidate data.

## 5. Request flows

### 5.1 Score a single candidate (interactive)

| Step | Component | Action | Failure behavior |
|---|---|---|---|
| 1 | C1 | Authorize user for the requisition | 403, no data leaked in the message |
| 2 | C2 | Store original CV immutably, return `raw_candidate_id` | Reject unsupported/corrupt file with a specific reason |
| 3 | C4 | Extract text (OCR if needed), produce structured record with per-field confidence | Low-confidence fields flagged `needs_review`, not guessed |
| 4 | C12 | Check for existing candidate match | Duplicate proposal surfaced; scoring proceeds on the chosen record |
| 5 | C5 → C6 | Detect and remove PII, produce `AI_CV` | Unresolvable entity → blocking category → step 6 refuses |
| 6 | C7 | Validate and issue approval token | Blocked: candidate marked `privacy_blocked`, user informed |
| 7 | C8 | Call Claude with structured JD + `AI_CV` + criteria | Retry policy per [04](04-claude-integration-spec.md); on exhaustion, `ai_failed` |
| 8 | C9 | Validate schema, re-scan for PII, verify grounding | Reject and retry once; then `ai_failed` |
| 9 | C10 | Compute per-criterion scores, mandatory outcome, overall, confidence, coverage, band | Deterministic; no external dependency |
| 10 | C11 | Assemble breakdown, evidence, Why / Why-NOT | — |
| 11 | C13 | Log the analysis event with the configuration version used | — |

### 5.2 Score a batch (asynchronous)

Steps 2–10 are identical per candidate; the difference is orchestration:

| Aspect | Behavior |
|---|---|
| Submission | The batch is accepted and a `batch_job_id` returned immediately; processing is asynchronous |
| Configuration pinning | The batch is pinned to the `criteria_version` active at submission; later configuration changes do not alter an in-flight batch |
| Concurrency | Parser and AI concurrency are independently configurable; AI calls should use the provider's batch pathway for cost efficiency ([04](04-claude-integration-spec.md) §6) |
| Progress | Per-candidate state is queryable at all times; aggregate progress is derived from candidate states, never tracked separately |
| Partial failure | A candidate failing at any step does not fail the job; it terminates in `privacy_blocked`, `parse_failed`, or `ai_failed` and remains visible with its reason |
| Completion | The job completes only when every candidate is in a terminal state; the completion notification includes the outcome counts |
| Resume | An interrupted job resumes from per-candidate state; already-completed candidates are never reprocessed or double-charged |

### 5.3 Recalculation after a configuration change

| Step | Action |
|---|---|
| 1 | A criteria/weight/mandatory-rule/band change increments `criteria_version` on the requisition |
| 2 | Every existing `match_score` for that requisition with a lower version is marked `is_stale = true` |
| 3 | Stale scores remain visible with a persistent stale indicator — they are not hidden or zeroed |
| 4 | Recalculation re-runs the Scoring Engine (C10) from the stored AI evidence — **no new AI call is required** unless the criteria set introduced a criterion with no existing evidence |
| 5 | If new evidence is required, only the affected candidates are re-sent to Claude |
| 6 | The change and the recalculation are both recorded in the audit log |

`SPEC-ARCH-003` — Recalculation must not re-run AI analysis when the existing evidence set already covers every configured criterion. Weight changes are a scoring-engine operation, not an AI operation.

## 6. Cross-cutting rules

Every component is bound by these; they are testable invariants, not guidelines.

| # | Rule |
|---|---|
| X-1 | No component may output a score, percentage, or ranking derived from AI processing without an accompanying, retrievable derivation. |
| X-2 | No component may take an irreversible action (reject, merge, delete, export outside the org) without an explicit user confirmation naming the exact effect. |
| X-3 | No component may write a raw PII value to a log, metric label, trace attribute, error message, or notification. Reference candidates by `candidate_id`. |
| X-4 | No component may treat a missing value as a negative signal unless a mandatory rule explicitly configures that behavior. |
| X-5 | Every state-changing operation records actor, timestamp, before value, and after value. |
| X-6 | Every AI-derived field carries provenance and is distinguishable from platform-computed fields at the data layer. |
| X-7 | Any component that reads candidate data must apply the caller's role scope; there is no "internal" bypass path for user-initiated requests. |

## 7. Interface boundaries

| Boundary | Contract | Notes |
|---|---|---|
| Client ↔ API | REST/JSON over HTTPS, role-scoped, paginated list endpoints | The client never receives PII a role cannot view — filtering is server-side |
| API ↔ Claude | Anthropic Messages API with structured output ([04](04-claude-integration-spec.md)) | Only anonymized content; API credentials never reach the client |
| API ↔ Object storage | Original files, immutable, encrypted, signed short-lived URLs for authorized download | Original CV access is a permissioned, audited action |
| API ↔ Analytics store | Read models derived from operational data | Analytics never becomes a second source of truth ([08](08-analytics-and-reporting-spec.md)) |
| Import ↔ ATS (P1) | Outcome events (interview, offer, accepted, onboarded) with an external reference | Optional; manual outcome entry must remain possible |

## 8. Traceability

| Requirement area | Primary components |
|---|---|
| JD upload & parsing (FR-001) | C2, C3, C17 |
| CV upload & parsing (FR-002, FR-003) | C2, C4, C14 |
| Scoring configuration & mandatory rules (FR-004, FR-005) | C17, C10 |
| Candidate scoring & breakdown (FR-006, FR-007) | C10, C11 |
| AI candidate analysis (FR-008) | C8, C9, C11 |
| Ranking, comparison, summary (FR-009 – FR-011) | C10, C11, C16 |
| Recruitment analytics (FR-012 – FR-018) | C13, C15, C16 |
| Talent supply, hiring difficulty, JD effectiveness (FR-020 – FR-022) | C19, C20, C21, C16 |
| CV signals & hiring outcome, presentation-bias check (FR-023 – FR-024) | C22, C16 |
| Claude integration (FR-019) | C8, C9 |
| Privacy & anonymization (§38–66) | C5, C6, C7, C9, C13 |
| Audit trail (§33) | C13 |
| Roles & permissions (§35) | C1, C17 |
