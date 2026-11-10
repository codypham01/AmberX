# 07 — Security, Compliance & Data Governance Spec

## 1. Purpose

Turns the platform's privacy and security requirements into concrete controls: how data is classified, who may see what, how long it is kept, what is logged, and which legal obligations apply to processing candidate data with an AI provider.

## 2. Data classification

| Class | Examples | Storage | Transmission | Retention |
|---|---|---|---|---|
| **C1 — Candidate identity (highest)** | Name, email, phone, address, social URLs, photo, DOB, government IDs, financial details | Encrypted at rest with a dedicated key; logically and physically separated from operational data | TLS only; never to the AI provider; never in logs | Shortest business-justified period; erasable on request |
| **C2 — Candidate professional data** | Skills, experience, education, certifications, career history, generalized location | Encrypted at rest | TLS; anonymized form may reach the AI provider | Organization retention policy |
| **C3 — Derived AI outputs** | Scores, breakdowns, evidence, explanations, summaries | Encrypted at rest | TLS | Same as the candidate record they describe |
| **C4 — User activity & audit** | Overrides, decisions, configuration changes, identity views, exports | Append-only store | TLS | Compliance retention (longest) |
| **C5 — Platform secrets** | AI provider credentials, encryption keys, service credentials | Managed secret store / KMS | Never leaves the server boundary | Rotated on schedule |
| **C6 — Aggregated analytics** | Funnel counts, conversion rates, regional and category aggregates | Standard storage | TLS | Long-term; must be non-attributable after candidate erasure |

`SPEC-SEC-001` — C1 data must never appear in: AI request payloads, application/error/debug logs, traces, metric labels, notifications, analytics stores, or exports generated for a role without identity permission.

## 3. Access control

> **P0 scope note** ([00](00-product-vision-and-scope.md) §8.1): P0 runs single-user, one account with the `admin` role. The matrix below is the **target state for P1.5 — Multi-user**; it is not deferred or weakened, only unused until a second account exists. §3.2 enforcement rules that protect candidate data regardless of who's asking (`AC-1`, `AC-5`, `AC-6`) apply from P0 day one — only the row/team-scoping logic (`AC-2`) has nothing to scope against yet.

### 3.1 Role permission matrix

| Capability | Recruiter | TA | HR | Head of TA | Admin |
|---|---|---|---|---|---|
| Upload JD | ✅ | ✅ | ✅ | ✅ | ✅ |
| Upload CV | ✅ | ✅ | ✅ | ✅ | ✅ |
| Run analysis | ✅ | ✅ | ✅ | ✅ | ✅ |
| View own candidates & scores | ✅ | ✅ | ✅ | ✅ | ✅ |
| View team candidates | ❌ | ✅ | ✅ | ✅ | ✅ |
| View candidate identity | ✅ (own requisitions) | ✅ | ✅ | ✅ | ⚠️ policy-gated |
| Download original CV | ✅ (own requisitions) | ✅ | ✅ | ✅ | ⚠️ policy-gated |
| Configure scoring for a requisition | ⚠️ optional per policy | ✅ | ✅ | ✅ | ✅ |
| Manage scoring templates | ❌ | ⚠️ | ✅ | ✅ | ✅ |
| Override a score | ✅ | ✅ | ✅ | ✅ | ✅ |
| View own analytics | ✅ | ✅ | ✅ | ✅ | ✅ |
| View team analytics | ❌ | ✅ | ✅ | ✅ | ✅ |
| View company analytics | ❌ | ❌ | ✅ | ✅ | ✅ |
| Export candidate report | ✅ | ✅ | ✅ | ✅ | ✅ |
| Export bulk candidate data | ❌ | ⚠️ | ✅ | ✅ | ✅ |
| Configure privacy policy | ❌ | ❌ | ❌ | ⚠️ | ✅ |
| Configure AI settings | ❌ | ❌ | ❌ | ❌ | ✅ |
| Manage users & roles | ❌ | ❌ | ❌ | ⚠️ | ✅ |
| View audit log | ❌ | ❌ | ⚠️ | ✅ | ✅ |
| Delete candidate data / execute erasure | ❌ | ❌ | ⚠️ | ⚠️ | ✅ |

⚠️ = permitted only when enabled by organization policy; every such action is audited.

### 3.2 Enforcement rules

| # | Rule |
|---|---|
| AC-1 | Authorization is enforced server-side on every request; the client never decides what a user may see |
| AC-2 | Scope is evaluated per resource (requisition ownership, team membership, organization), not only per role |
| AC-3 | The Admin role manages configuration; it does **not** receive blanket candidate-identity access by default — identity access is a separately granted, audited permission |
| AC-4 | Bulk export is a distinct permission from single-candidate export, because the risk profile differs by orders of magnitude |
| AC-5 | Every identity view, original-CV download, and export writes an audit entry before the data is served |
| AC-6 | Failed authorization attempts are logged with actor and resource, never with resource content |
| AC-7 | Sessions expire on inactivity; privileged actions (privacy config, AI config, erasure) require re-authentication |

## 4. Encryption and key management

| # | Requirement |
|---|---|
| K-1 | All data encrypted in transit (TLS 1.2+) and at rest |
| K-2 | C1 identity data uses a distinct encryption key from C2/C3 operational data, enabling cryptographic erasure |
| K-3 | Keys are managed in a KMS; application code never handles raw key material |
| K-4 | Key rotation is supported without downtime and is an audited event |
| K-5 | Original CV files are stored in object storage with server-side encryption and no public access; downloads use short-lived signed URLs tied to an authorized session |

## 5. Retention, erasure, and minimization

| Data | Default retention | Notes |
|---|---|---|
| Original CV file | Organization-configured (e.g. 12–24 months) | Longer retention requires a documented justification |
| `candidate_identity` | Same as original CV | Erasable independently of professional data |
| Professional profile | Organization-configured | Anonymizable rather than deleted where analytics value remains |
| AI analysis, scores, breakdowns | Same as the candidate record | Required for explainability of historical decisions during the retention window |
| Pipeline events | Analytics retention (longer) | Retained with an irreversible surrogate key after candidate erasure |
| Audit and privacy-processing records | Compliance retention (longest) | Contain no personal values; archived, never rewritten |

| # | Requirement |
|---|---|
| RET-1 | Retention periods are configurable per organization, with automatic purge or anonymization on expiry |
| RET-2 | A candidate erasure request removes or irreversibly anonymizes C1–C3 data across every store, including backups per the documented backup-expiry policy |
| RET-3 | Erasure preserves audit and privacy-processing evidence, which by construction contains no personal values |
| RET-4 | Erasure is executed by an authorized role, is audited, and produces a completion record the organization can present to a data subject |
| RET-5 | Data minimization is enforced at intake: the platform does not request or require candidate data it does not use for scoring |

## 6. Audit logging

### 6.1 Audited events

| Category | Events |
|---|---|
| Document | JD uploaded/replaced, CV uploaded, original CV downloaded |
| Configuration | Criteria/weight/threshold/mandatory-rule change, template created/edited, privacy policy change, AI configuration change, supply configuration change, location reference change, market benchmark added/edited |
| JD Check | Discriminatory-wording finding acknowledged and kept, with reason |
| Processing | Analysis started/completed/failed, privacy processing completed, privacy gate blocked, batch submitted/cancelled |
| Decision | Score override (with before/after), note added, shortlist, reject (with reason), merge, un-merge |
| Access | Candidate identity viewed, report exported, bulk export executed |
| Administration | User created/disabled, role changed, permission granted, key rotated, erasure executed |

### 6.2 Rules

| # | Rule |
|---|---|
| AU-1 | Every entry records actor (or system), event type, subject, before/after values, context, and UTC timestamp |
| AU-2 | Entries are append-only and immutable; corrections are new entries |
| AU-3 | Before/after values are PII-free representations |
| AU-4 | The scoring configuration used for each analysis is retained so historical results remain explainable after the configuration changes |
| AU-5 | Audit logs are exportable for compliance review and are covered by monitoring for gaps |
| AU-6 | Audit completeness is a tracked KPI and is expected to be effectively 100% ([12](12-success-metrics-and-kpis-spec.md)) |

**Illustrative trail:**

```text
2026-09-08 10:32:11Z  user:recruiter_042  cv_uploaded          batch:BATCH-0091 (25 files)
2026-09-08 10:32:58Z  system              privacy_processed    batch:BATCH-0091 (24 approved, 1 blocked)
2026-09-08 10:34:40Z  system              analysis_completed   batch:BATCH-0091 (24 scored)
2026-09-08 10:35:02Z  user:recruiter_042  config_changed       req:REQ-0117 v2→v3 (Certification 10%→15%)
2026-09-08 10:35:03Z  system              scores_marked_stale  req:REQ-0117 (24 candidates)
2026-09-08 10:41:19Z  user:recruiter_042  identity_viewed      candidate:CAND-000412
2026-09-08 10:42:07Z  user:recruiter_042  candidate_shortlisted candidate:CAND-000412
```

## 7. Legal and regulatory posture

### 7.1 Vietnam — Decree 13/2023/NĐ-CP (Personal Data Protection)

| Obligation | How the platform supports it |
|---|---|
| Lawful basis and notice | The organization is the data controller; the platform records the processing purpose and supports notice and consent records |
| Data subject rights (access, correction, deletion) | Candidate record retrieval, correction of parsed fields, and erasure workflow (§5) |
| Data minimization | The Privacy Gate ensures only necessary data is processed by the AI layer |
| Sensitive personal data | Categories 5, 7, and 8 are removed and can never be sent to a processor (see [06](06-privacy-anonymization-engine-spec.md) §3) |
| Cross-border transfer | `organization.data_region` and the AI provider's processing location are recorded; transfer of **anonymized** content only, subject to the organization's transfer assessment |
| Breach notification | Audit logs support forensic reconstruction of what was accessed and by whom |

### 7.2 GDPR (where candidates or the organization are in scope)

| Article / topic | Position |
|---|---|
| Lawful basis (Art. 6) | Controller responsibility; the platform records purpose and retention |
| Data minimization (Art. 5) | Enforced architecturally by anonymization before AI processing |
| Right to explanation / automated decisions (Art. 22) | **The platform is decision-support, not automated decision-making**: no shortlist or rejection occurs without a recorded human action. This is a hard design constraint (PRO-3), not a policy statement — preserving it is what keeps the product outside solely-automated decision territory |
| Right of access / portability | Candidate data export including scores and explanations |
| Right to erasure | §5 erasure workflow |
| DPIA | The organization should perform a DPIA; this specification, especially [06](06-privacy-anonymization-engine-spec.md), supplies the processing description, risk controls, and mitigations |
| Processor obligations | The AI provider is a sub-processor for anonymized content; the agreement, retention terms, and training-use terms must be recorded before go-live |

### 7.3 Fairness and non-discrimination

| # | Requirement |
|---|---|
| F-1 | Protected characteristics are excluded from scoring by construction ([03](03-scoring-and-weighting-engine-spec.md) §11, [06](06-privacy-anonymization-engine-spec.md) §3) |
| F-2 | The platform supports a fairness audit: whether score outcomes correlate with any recorded protected characteristic, run by an authorized reviewer using data held outside the scoring path |
| F-3 | Paired-profile regression tests verify that identity data does not influence scores ([05](05-explainability-and-ai-output-contract-spec.md) §11) |
| F-4 | Override patterns are reviewable by TA Managers to detect inconsistent human application of criteria |
| F-5 | Any fairness finding is a defect with the same severity as a security finding |
| F-6 | JD Check flags potentially discriminatory JD wording — age limits, gender preference, appearance, marital status, place of origin, health not tied to job duties — against Vietnam's Labor Code 2019 (Article 8 prohibits discrimination in employment; definition in Article 3(8)). Keeping a flagged requirement needs a recorded justification ([14](14-talent-supply-and-jd-effectiveness-spec.md) §9). The applicable penalty decree (Decree 12/2022/NĐ-CP vs. Decree 125/2021/NĐ-CP) is to be confirmed by Legal before any penalty amount is shown in the product |
| F-7 | Talent-supply analytics never feed candidate scores, never use location as a proxy for origin or ethnicity, and never produce demographic-targeting advice ([14](14-talent-supply-and-jd-effectiveness-spec.md) §11) |
| F-8 | CV signals never feed scores. Proxy signals (employment gaps, photo detected, employer / school brand) are used only in the presentation-bias check; a proxy signal at ≤ 0.8× advancement at equal score is a fairness finding, audited as `cv_signal_fairness_flagged` ([15](15-cv-signals-and-hiring-outcome-spec.md) §7) |

## 8. AI provider governance

| # | Requirement |
|---|---|
| P-1 | Only anonymized content is transmitted; the Privacy Gate enforces this technically ([06](06-privacy-anonymization-engine-spec.md) §6) |
| P-2 | The provider relationship, data-handling terms, retention terms, and processing region are documented and reviewed before production use |
| P-3 | Provider credentials are secrets (C5), rotatable, and never client-side ([04](04-claude-integration-spec.md) §9) |
| P-4 | Model and prompt versions are recorded per analysis so any historical output can be attributed to a configuration |
| P-5 | A change of provider, model, or region is a governance decision requiring recorded approval, not a configuration convenience |

## 9. Environment and operational security

| # | Requirement |
|---|---|
| OP-1 | Real candidate data exists only in production; lower environments use synthetic or fully anonymized data |
| OP-2 | Production access by engineers is role-limited, time-bound, and audited |
| OP-3 | Uploaded files are validated for type and scanned before processing; parsing runs in an isolated context to contain malicious document payloads |
| OP-4 | Upload limits (file size, page count, batch size) are enforced server-side |
| OP-5 | Backups are encrypted; restore procedures preserve access controls and are tested |
| OP-6 | Log retention, log access, and log scanning for PII leakage are part of the operational baseline, not an afterthought |
| OP-7 | Dependency and container vulnerability scanning runs continuously; the parsing/OCR toolchain is a priority surface |

## 10. Incident handling touchpoints

| Scenario | Required behavior |
|---|---|
| PII detected in an AI response | Redact, record, alert, review detection rules ([06](06-privacy-anonymization-engine-spec.md) §7) |
| Privacy Gate blocking rate spikes | Alert; likely a detection-rule or document-format regression |
| Unauthorized access attempt to identity data | Logged, alerted, and rate-limited |
| Suspected breach of candidate data | Triggers the organization's notification process under Decree 13 / GDPR; audit logs must support reconstruction of what was accessed |
| AI provider outage | Degrades scoring only; parsing, privacy processing, previously computed results, and analytics remain available ([11](11-error-handling-and-edge-cases-spec.md)) |
| Erasure request received | Executed within the statutory window and evidenced by a completion record |
