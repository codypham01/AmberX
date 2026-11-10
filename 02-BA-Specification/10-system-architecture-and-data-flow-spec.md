# 10 — System Architecture & Data Flow Spec

## 1. Purpose

The runtime view: where each component sits, how work moves between them, what is synchronous versus asynchronous, and what the storage boundaries are. Component responsibilities are defined in [01](01-functional-architecture-overview.md); this file describes how they are deployed and how data physically flows.

## 2. Layered architecture

```text
┌──────────────────────────────────────────────────────────────────────┐
│  CLIENT                                                              │
│  Web application (desktop-first, responsive)                         │
│  Holds no credentials; receives only role-permitted data             │
└───────────────────────────┬──────────────────────────────────────────┘
                            │  HTTPS / JSON, session-scoped
┌───────────────────────────▼──────────────────────────────────────────┐
│  API & APPLICATION LAYER                                             │
│  AuthN/AuthZ · Requisition & Candidate APIs · Configuration ·        │
│  Reporting APIs · Job submission                                     │
└───┬───────────────┬───────────────┬───────────────┬──────────────────┘
    │               │               │               │
┌───▼──────┐  ┌─────▼──────┐  ┌─────▼──────┐  ┌─────▼──────────────┐
│ Document │  │ Privacy    │  │ Scoring    │  │ Analytics          │
│ Parser   │  │ Engine     │  │ Engine     │  │ Engine             │
│ JD / CV  │  │ detect +   │  │ determin-  │  │ aggregation over   │
│ + OCR    │  │ anonymize  │  │ istic      │  │ operational data   │
└───┬──────┘  └─────┬──────┘  └─────▲──────┘  └────────────────────┘
    │               │               │
    │        ┌──────▼───────┐       │
    │        │ PRIVACY GATE │       │
    │        │ (mandatory)  │       │
    │        └──────┬───────┘       │
    │               │ approval token│
    │        ┌──────▼───────────────┴──────┐
    │        │ Claude Connector            │
    │        │ prompt build · cache ·      │
    │        │ batch · retry · cost        │
    │        └──────┬──────────────────────┘
    │               │  TLS (egress restricted to this component)
    │        ┌──────▼──────────────────────┐
    │        │ Anthropic API (Claude)      │
    │        └──────┬──────────────────────┘
    │               │
    │        ┌──────▼──────────────────────┐
    │        │ AI Response Validator       │
    │        │ schema · PII · grounding    │
    │        └──────┬──────────────────────┘
    │               │
┌───▼───────────────▼──────────────────────────────────────────────────┐
│  STORAGE                                                             │
│  Object store (original files, encrypted, immutable)                 │
│  Operational DB (requisitions, candidates, scores, analyses, audit)  │
│  Identity store (C1 data, separate key, restricted access)           │
│  Analytics store (aggregates, no identity data)                      │
│  Queue / job store (batch orchestration state)                       │
│  Secret store / KMS (provider credentials, encryption keys)          │
└──────────────────────────────────────────────────────────────────────┘
```

## 3. End-to-end flow

```mermaid
flowchart TD
    U["Recruiter"] --> A["Upload JD"]
    A --> B["JD Parser<br/>extract attributes"]
    B --> C["Criteria & weights<br/>recruiter confirms"]
    C --> D{"Weights = 100%?"}
    D -->|no| C
    D -->|yes| E["Requisition active<br/>criteria_version pinned"]

    U --> F["Upload CV(s)"]
    F --> G["File validation<br/>type · size · malware"]
    G --> H["Text extraction<br/>+ OCR if scanned"]
    H --> I{"Parse confidence<br/>above threshold?"}
    I -->|no| J["needs_review<br/>recruiter confirms fields"]
    I -->|yes| K["Normalized candidate record"]
    J --> K

    K --> L["Duplicate detection"]
    L --> M{"Existing candidate?"}
    M -->|likely| N["Merge / Keep separate<br/>recruiter decides"]
    M -->|no| O["Create candidate"]
    N --> P["Canonical candidate record"]
    O --> P

    P --> Q["PII Detection"]
    Q --> R["Anonymization<br/>redact · mask · generalize · pseudonymize"]
    R --> S{"PRIVACY GATE<br/>residual blocking PII = 0?"}
    S -->|blocked| T["privacy_blocked<br/>reason recorded · batch continues"]
    S -->|approved| V["AI_CV + approval token"]

    V --> W["Claude Connector<br/>structured JD + AI_CV + criteria"]
    E --> W
    W --> X["Claude<br/>evidence + assessments"]
    X --> Y{"Validator<br/>schema · PII · grounding"}
    Y -->|fail| Z["retry once → ai_failed"]
    Y -->|pass| AA["Stored ai_analysis"]

    AA --> AB["SCORING ENGINE<br/>weights · mandatory rules · bands"]
    E --> AB
    AB --> AC["match_score + breakdown<br/>score · confidence · coverage"]
    AC --> AD["Explainability<br/>Why / Why-NOT"]
    AD --> AE["Ranked candidate list"]

    AE --> AF["Recruiter review"]
    AF --> AG{"Decision"}
    AG -->|shortlist| AH["pipeline_event: shortlisted"]
    AG -->|reject| AI["pipeline_event: rejected + reason"]
    AG -->|override| AJ["Override recorded<br/>original preserved"]
    AG -->|adjust config| AK["criteria_version++<br/>scores marked stale"]
    AK --> AB

    AH --> AL["Outcomes: interviewed → offered<br/>→ accepted → onboarded"]
    AI --> AM["Analytics Engine"]
    AL --> AM
    AJ --> AM
    AM --> AN["Dashboards · reviews · trends · reports"]
```

**Three loops make this a cycle rather than a line:**

| Loop | Path | Meaning |
|---|---|---|
| **Dedup loop** | Parse → duplicate detected → recruiter merges → scoring proceeds on one record | Prevents the same person being scored and ranked twice |
| **Configuration loop** | Review → adjust criteria/weights → recalculate → re-review | The recruiter discovers a misconfigured criterion by seeing real candidates |
| **Outcome loop** | Decisions and outcomes → analytics → future scoring configuration and JD design | The system learns at the organizational level, through people, not through silent model updates |

`SPEC-ARCH-004` — No path exists from AI output directly back into the pipeline without passing through a recorded human action. Every loop above is gated by a recruiter decision.

## 4. Synchronous versus asynchronous work

| Operation | Mode | Target |
|---|---|---|
| JD upload and parse | Synchronous | A few seconds; the recruiter is waiting |
| Single CV parse | Synchronous | A few seconds |
| Single candidate analysis + score | Synchronous | Seconds; fast mode may be enabled for this path |
| Batch upload acceptance | Synchronous | Immediate — returns `batch_job_id` |
| Batch parse / privacy / analysis / score | Asynchronous | Minutes; progress polled or streamed |
| Recalculation after weight change | Asynchronous for large pools, synchronous below a threshold | Feels immediate for a few hundred candidates |
| Report generation | Asynchronous when large | Download link on completion |
| Analytics aggregation | Scheduled + on-demand refresh | Freshness stated on the dashboard |

`SPEC-ARCH-005` — No user-facing request may block on a full batch. Batch submission returns immediately with a job handle.

## 5. Batch orchestration

| Aspect | Design |
|---|---|
| Job model | One `analysis_batch` with N candidate work items, each independently retryable |
| State | Per-item state persisted before and after every stage — the source of truth for progress and resume |
| Concurrency | Independently configurable for parsing (CPU/OCR-bound) and AI calls (provider-bound) |
| Ordering | No ordering guarantee; results correlate by `custom_id` ([04](04-claude-integration-spec.md) §6) |
| Backpressure | Provider throttling reduces AI concurrency automatically; parsing continues |
| Idempotency | Work items are keyed so a retry or restart never produces a duplicate analysis or duplicate charge |
| Pause / resume / cancel | Supported at job level; already-completed items are preserved |
| Completion | Only when every item is terminal; the job reports outcome counts including exceptions |
| Configuration pinning | The batch is pinned to the `criteria_version` at submission |

## 6. Storage boundaries

| Store | Contents | Access | Notes |
|---|---|---|---|
| Object store | Original JD and CV files | Server-side only; short-lived signed URLs for authorized downloads | Immutable; encrypted; versioned |
| Operational DB | Requisitions, criteria, candidates (professional), analyses, scores, decisions, audit | Application layer with role scoping | Primary transactional store |
| Identity store | C1 identity data | Separate key, restricted service access, every read audited | May be a separate schema/instance |
| Analytics store | Aggregates and read models, including talent-supply aggregates by candidate location ([14](14-talent-supply-and-jd-effectiveness-spec.md)) | Reporting layer | No identity data; derived only from operational records; generalized location only, cells below k suppressed |
| Reference data | `location_reference`, `market_benchmark`, exclusionary-wording lexicon | Admin-curated; read by Location Resolver, JD Check, analytics | Not candidate data; changes audited; never populated by crawling |
| Queue / job store | Batch state, work items, retries | Orchestrator | Durable; survives restarts |
| Secret store / KMS | Provider credentials, encryption keys | Runtime injection only | Rotatable without redeploy |
| Cache | Session data, dashboard aggregates, prompt-cache metadata | Application layer | Never caches identity data |

`SPEC-ARCH-006` — Only the Claude Connector has network egress to the AI provider. All other components are denied that egress at the network layer, so a bug elsewhere cannot become a data-exfiltration path.

## 7. Performance and scalability targets

| Metric | Target | Notes |
|---|---|---|
| JD parse | < 5 s p95 | Interactive |
| Single CV parse (text) | < 5 s p95 | |
| Single CV parse (scanned + OCR) | < 20 s p95 | OCR dominates |
| Anonymization per CV | < 2 s p95 | Must not be the batch bottleneck |
| Single candidate analysis (AI) | < 30 s p95 | Provider-dependent |
| Batch of 100 CVs, end to end | < 20 min p95 | With batch AI processing and default concurrency |
| Batch of 300 CVs, end to end | < 45 min p95 | The stated design point |
| Recalculation, 300 candidates | < 60 s | No AI calls involved ([03](03-scoring-and-weighting-engine-spec.md) §8) |
| Candidate list load (500 rows) | < 2 s p95 | Server-side pagination and sorting |
| Dashboard load | < 3 s p95 | Pre-aggregated read models |
| Concurrent batches per organization | ≥ 5 | Fair scheduling; one large batch cannot starve others |

### Intake limits (enforced before transfer begins)

| Limit | Default | Notes |
|---|---|---|
| Files per intake | 500 | Exceeding it offers a split into multiple batches, never a failure |
| Total intake size | 2 GB | Checked client-side against selection, enforced server-side |
| Single file size | 25 MB | Larger files are almost always scans; the message says so |
| Folder recursion depth | 5 | Deeper entries are reported as skipped in the manifest |
| Archive entries | 500 | Matches the per-intake file cap |
| Archive expansion ratio | 100:1 | Zip-bomb defense; exceeding it rejects the archive and logs a security event |
| Archive nesting | 1 level | Nested archives are rejected |

Scaling dimensions the architecture must absorb: number of recruiters, CVs per batch, batches per day, requisitions, historical records, and AI request volume. Parsing, privacy processing, and AI calling are all horizontally scalable stateless workers; state lives in the job store and database.

## 8. Reliability and degradation

| Failure | Degraded behavior | Still available |
|---|---|---|
| AI provider unavailable | New analyses queue and retry; batches pause resumably | Upload, parse, anonymization, existing scores, recalculation from stored evidence, analytics, reports |
| OCR service unavailable | Scanned CVs queue; text CVs proceed | Everything else |
| Object store unavailable | Uploads and original-file downloads fail | Existing parsed data, scores, analytics |
| Analytics store unavailable | Dashboards degrade | Screening flows unaffected |
| Identity store unavailable | Identity views and identity-bearing exports fail | Pseudonymous screening continues end to end |
| Partial batch failure | Failed items are isolated with reasons | The rest of the batch completes |

| # | Requirement |
|---|---|
| REL-1 | No failure may cause loss of an uploaded file or an already-computed score |
| REL-2 | Every failure is attributable to a stage and visible to the user in plain language |
| REL-3 | Retries never produce duplicate analyses or duplicate provider charges |
| REL-4 | Recovery from a restart resumes from persisted per-item state, not from the beginning |

## 9. Observability

| Signal | Contents |
|---|---|
| Logs | Structured, correlation-ID keyed, PII-free ([06](06-privacy-anonymization-engine-spec.md) §12) |
| Metrics | Stage latencies, queue depth, batch throughput, AI latency/retry/refusal/cache-hit rates, privacy block rate, validation failure rate, cost per candidate |
| Traces | End-to-end per candidate: upload → parse → privacy → AI → score |
| Alerts | Privacy block-rate spike, PII detected in AI response, schema/grounding failure spike, provider error rate, budget threshold, reconciliation mismatch |
| Dashboards (internal) | Pipeline health, cost per requisition, model performance drift |

## 10. Environments and deployment

| Environment | Data | Purpose |
|---|---|---|
| Development | Synthetic only | Feature work |
| Test / QA | Synthetic + anonymized fixtures | Automated and manual testing, including the AI evaluation set |
| Staging | Synthetic, production-shaped volume | Performance and release validation |
| Production | Real candidate data | Live use |

| # | Requirement |
|---|---|
| ENV-1 | Real candidate data never leaves production ([07](07-security-compliance-and-data-governance-spec.md) §9) |
| ENV-2 | The Privacy Gate is active in every environment that processes real data and cannot be disabled anywhere |
| ENV-3 | Model, prompt, engine, and privacy-rule versions are deployment artifacts recorded per analysis |
| ENV-4 | Schema migrations are backward compatible within a release window; historical analyses remain readable |
| ENV-5 | `organization.data_region` governs storage location; deployment topology must be able to honor it |

## 11. Extension points (future phases)

| Capability | Architectural hook |
|---|---|
| Talent pool matching (score a JD against the existing candidate database) | Candidate records already carry stored professional profiles and reusable `ai_cv` views |
| Multi-JD matching | `match_score` is keyed by `(requisition, candidate)`; scoring one candidate against many requisitions needs no schema change |
| ATS integration | `pipeline_event.source = ats_import` with `external_ref` already modelled |
| Predictive hiring analytics | Score-to-outcome correlation data is captured from day one |
| Talent supply, hiring difficulty, JD effectiveness ([14](14-talent-supply-and-jd-effectiveness-spec.md)) | `posted_at`, `posting_channels`, `work_mode`, `intake_completeness`, `intake_channel`, `location_id` and `jd_feature_snapshot` are captured from P0, so P1 analytics need no backfill |
| CV signals vs. hiring outcome ([15](15-cv-signals-and-hiring-outcome-spec.md)) | `cv_signal_snapshot` written at score time from P0; P1 report is SQL over it and `pipeline_event`, no AI call |
| Statistical JD-effectiveness models (P2) | Same captured fields; adds controls (seniority, salary band, season, channel) without schema change |
| Automated shortlist proposals | Must remain a *proposal* surface; PRO-3 forbids autonomous rejection |
