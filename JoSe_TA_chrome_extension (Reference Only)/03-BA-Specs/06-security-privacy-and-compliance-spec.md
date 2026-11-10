# 06 — Security, Privacy & Compliance Spec

## Purpose

Turns the non-functional privacy/security requirements ([01-TA-Requirements/16-non-functional-requirements.md](../01-TA-Requirements/16-non-functional-requirements.md)) into concrete technical controls, and states JoSe's compliance posture on platform integration explicitly, since it is a first-order product decision, not an implementation detail.

## Compliance posture (source of truth)

> JoSe does not ingest a platform's User ID, API token, or session cookie into a backend for the purpose of independently crawling that platform. It prioritizes official APIs and authorized integrations, and — where no API exists — reads only what the recruiter's own already-authenticated browser session renders, in real time, without persisting or reusing that session server-side. It never bypasses authentication, CAPTCHA, or rate limits.

This posture is binding on every integration; see [04-Integration-Requirements](../04-Integration-Requirements) for the per-platform application of it.

## Data classification

| Class | Examples | Handling |
|---|---|---|
| Candidate PII | Name, contact details, CV file, employment history | Encrypted at rest & in transit (NFR-PRIV-001); retention-limited (NFR-PRIV-002); deletable on request (NFR-PRIV-003) |
| Platform credentials/session artifacts | OAuth tokens, session-scoped identifiers | Stored only in browser-secure storage (`chrome.storage` with encryption, or OS keychain via native messaging where applicable); never logged in plaintext (NFR-SEC-001) |
| Recruiter activity data | Overrides, notes, decisions | Retained per audit requirements (NFR-SEC-004); tied to recruiter identity, not shared |
| Derived AI outputs | Scores, explanations, summaries | Treated as candidate PII-adjacent — same retention/deletion rules as the candidate record they describe |

## Access control

- Every AI/backend API call is scoped to the requesting recruiter's own permissions (NFR-SEC-003) — no pooled service accounts used to fan out requests across recruiters.
- TA Manager role can view team-level dashboards/audit logs but does not inherit individual recruiters' platform connections.
- RecOps/Admin role manages which platforms are enabled org-wide but does not see individual recruiters' OAuth tokens (tokens are scoped to the individual, per [04-Integration-Requirements/05-authentication-and-credential-handling.md](../04-Integration-Requirements/05-authentication-and-credential-handling.md)).

## Data protection law compliance

- **Vietnam Personal Data Protection Decree (13/2023/NĐ-CP)**: candidate consent basis, data subject rights (access/correction/deletion), cross-border transfer restrictions if the AI backend is hosted outside Vietnam, breach notification.
- **GDPR** (where applicable — e.g. candidates or client organizations in EU scope): lawful basis for processing, DPIA consideration given the automated-decision-adjacent nature of scoring (mitigated by mandatory human-in-the-loop — see below), right to explanation (satisfied structurally by [04-ai-ml-and-explainability-spec.md](04-ai-ml-and-explainability-spec.md)).
- **Automated decision-making**: because a recruiter must always review/confirm before any shortlist/reject action takes effect (BR-HITL family), JoSe's scoring is a decision-support input, not a solely-automated decision under GDPR Art. 22 — this must be preserved as a hard design constraint, not just a policy statement.

## Research scope limits

External candidate research (FR-RSCH-001–007) is limited to public *professional* information. It must not access: personal social media not intended for professional visibility, background-check-equivalent data (criminal records, credit checks), or any data source requiring a specialized consent JoSe does not have (NFR-PRIV-004).

## Audit logging

Every override, weight change, shortlist/reject, merge/un-merge, and connection change is logged with actor, timestamp, and before/after values (NFR-SEC-004, [02-data-model-spec.md](02-data-model-spec.md) `Recruiter Decision`). Audit logs are append-only and exportable for compliance review.

## Incident handling touchpoints

- Expired/revoked platform session → connection marked Expired, no silent retry with cached credentials (see [04-Integration-Requirements/00-integration-overview-and-principles.md](../04-Integration-Requirements/00-integration-overview-and-principles.md)).
- Suspected data breach involving candidate PII → triggers the org's breach-notification process under PDPD/GDPR as applicable; out of scope for the extension itself to implement notification logic, but the audit log must support forensic reconstruction of what was accessed.

## Fairness & bias review

Per NFR-FAIR-001/002, scoring must not use protected characteristics, and must support periodic fairness audits by TA Managers/Legal — see [01-TA-Requirements/16-non-functional-requirements.md](../01-TA-Requirements/16-non-functional-requirements.md).
