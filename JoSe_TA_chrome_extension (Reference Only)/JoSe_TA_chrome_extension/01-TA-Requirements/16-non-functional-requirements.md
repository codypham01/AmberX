# 16 — Non-Functional Requirements

## Purpose

The checklist this package is based on describes *what* JoSe does. This file describes the qualities it must have regardless of feature — because it handles candidate PII, third-party platform sessions, and decisions that affect real people's livelihoods.

## Privacy & Data Protection

| ID | Requirement | Priority |
|---|---|---|
| NFR-PRIV-001 | Candidate PII (name, contact details, CV content) shall be encrypted at rest and in transit. | P0 |
| NFR-PRIV-002 | The system shall support data retention limits per candidate record, configurable by the organization, with automatic purge/anonymization on expiry. | P1 |
| NFR-PRIV-003 | The system shall support a "right to be forgotten" deletion request for a candidate, removing PII across all connected/merged source references. | P1 |
| NFR-PRIV-004 | External candidate research ([06-candidate-research-and-verification.md](../01-TA-Requirements/06-candidate-research-and-verification.md)) shall be scoped to public professional information only — never personal social media or background-check-equivalent data. | P0 |
| NFR-PRIV-005 | The system shall comply with applicable data protection law for candidate data processed, including Vietnam's Personal Data Protection Decree (13/2023/NĐ-CP) and, where the org operates in-scope markets, GDPR. | P0 |

## Security

| ID | Requirement | Priority |
|---|---|---|
| NFR-SEC-001 | Any platform token/session used for integration shall be stored using the browser's secure storage mechanisms, never in plain text, and never transmitted to a backend beyond what is strictly necessary for the authorized integration in use. | P0 |
| NFR-SEC-002 | The system shall never request or store a recruiter's platform password directly (OAuth/official-API flows only — see [04-Integration-Requirements](../04-Integration-Requirements)). | P0 |
| NFR-SEC-003 | All AI/backend API calls shall be authenticated and scoped to the requesting recruiter's own permissions — no shared/pooled credentials across recruiters. | P0 |
| NFR-SEC-004 | The system shall maintain an audit log of score overrides, weight changes, shortlist/reject decisions, and merges (see [10-human-in-the-loop-controls.md](../01-TA-Requirements/10-human-in-the-loop-controls.md), [12-candidate-aggregation-and-deduplication.md](../01-TA-Requirements/12-candidate-aggregation-and-deduplication.md)). | P0 |

## Performance & Scalability

| ID | Requirement | Priority |
|---|---|---|
| NFR-PERF-001 | Single-CV parsing and scoring shall complete within a few seconds under normal conditions, so the recruiter isn't blocked mid-workflow. | P1 |
| NFR-PERF-002 | Batch processing shall handle at least 300 CVs per batch (per the source checklist's example workflow) without the extension UI becoming unresponsive. | P0 |
| NFR-PERF-003 | Score recalculation after a weight/criteria change shall complete fast enough to feel "real time" for pools up to a few hundred candidates (see FR-MATCH-004). | P1 |

## Reliability

| ID | Requirement | Priority |
|---|---|---|
| NFR-REL-001 | Loss of an external platform connection (expired session, API outage) shall degrade that source only — it shall never take down JD analysis, CV parsing, scoring, or any locally-available feature. | P0 |
| NFR-REL-002 | In-progress batch jobs shall be resumable after a browser/extension restart. | P2 |

## Accessibility & Localization

| ID | Requirement | Priority |
|---|---|---|
| NFR-A11Y-001 | The extension UI shall meet WCAG 2.1 AA for keyboard navigation and screen-reader compatibility. | P2 |
| NFR-L10N-001 | The UI and AI-generated text (summaries, explanations, suggested questions) shall support both English and Vietnamese. | P1 |
| NFR-L10N-002 | Natural-language search and JD parsing shall handle mixed English/Vietnamese input (common in Vietnam-market JDs, e.g. "SAP EAM Consultant — yêu cầu 5 năm kinh nghiệm"). | P1 |

## Fairness & Responsible AI

| ID | Requirement | Priority |
|---|---|---|
| NFR-FAIR-001 | Scoring criteria shall never include or proxy for protected characteristics (age, gender, marital status, religion, etc.) unless legally required and explicitly configured by the organization for a specific, lawful purpose. | P0 |
| NFR-FAIR-002 | The system shall make it possible to audit whether scoring outcomes correlate with protected characteristics, to support fairness review by TA Managers/Legal. | P2 |

## Dependencies

- Complements every feature file in this folder; also informs [03-BA-Specs/06-security-privacy-and-compliance-spec.md](../03-BA-Specs/06-security-privacy-and-compliance-spec.md) and [04-Integration-Requirements](../04-Integration-Requirements).
