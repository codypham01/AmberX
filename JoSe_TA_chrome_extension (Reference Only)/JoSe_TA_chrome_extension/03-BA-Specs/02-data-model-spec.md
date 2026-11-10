# 02 — Data Model Spec

## Purpose

The core entities JoSe operates on, their key fields, and how they relate — enough for an engineer to design a schema without re-deriving it from the requirement prose.

## Entity: Requisition

The unit of work tying a JD to its criteria, weights, and candidate pipeline.

| Field | Type | Notes |
|---|---|---|
| requisition_id | string (PK) | |
| title | string | Job title |
| status | enum | Draft / Active / On Hold / Closed |
| jd_document_ref | file ref | Original uploaded JD file, immutable |
| criteria_version | int | Increments on any weight/criteria change (BR-MATCH-03) |
| owner_recruiter_id | string (FK → User) | |
| created_at / updated_at | timestamp | |

## Entity: Criterion

| Field | Type | Notes |
|---|---|---|
| criterion_id | string (PK) | |
| requisition_id | string (FK) | |
| name | string | e.g. "SAP EAM" |
| classification | enum | Must-have / Nice-to-have |
| weight_pct | decimal | All criteria for a requisition sum to 100 (BR-JD-01) |
| criteria_version | int | Which JD version this belongs to |

## Entity: Candidate (raw, per-source)

One record per source hit, prior to deduplication.

| Field | Type | Notes |
|---|---|---|
| raw_candidate_id | string (PK) | |
| source | enum | LinkedIn / TopCV / VietnamWorks / ITviec / Internal ATS / Internal DB / Uploaded CV / Referral |
| source_ref | string | Source-native ID/URL, for traceability |
| cv_file_ref | file ref | Immutable original file (FR-CV-008) |
| parsed_at | timestamp | |

## Entity: Unified Candidate Profile

The merged, canonical candidate record a recruiter actually works with. See [01-TA-Requirements/12-candidate-aggregation-and-deduplication.md](../01-TA-Requirements/12-candidate-aggregation-and-deduplication.md).

| Field | Type | Notes |
|---|---|---|
| candidate_id | string (PK) | |
| source_candidate_ids | array[string] (FK → Candidate) | Every raw record merged into this profile |
| name, current_position, current_company | string | |
| total_experience_years, relevant_experience_years | decimal | |
| skills | array[{name, provenance, confidence}] | Provenance: CV-confirmed / Externally-researched / AI-inference |
| industries, previous_companies | array[string] | |
| education, certifications, languages | array[object] | |
| location | string | |
| career_progression | array[{title, company, start, end}] | |
| employment_gaps | array[{start, end, flagged}] | |
| field_conflicts | array[{field, values_by_source}] | Populated on merge disagreement (FR-DEDUP-004) |
| dedup_status | enum | Merged / Kept-Separate / Unreviewed |

## Entity: Match Score

One per (Requisition, Candidate) pair, versioned by criteria_version.

| Field | Type | Notes |
|---|---|---|
| match_score_id | string (PK) | |
| requisition_id, candidate_id | FK | |
| criteria_version | int | Ties the score to the JD version it was computed against (BR-MATCH-03) |
| overall_match_pct | decimal | 0–100 |
| confidence_score | decimal | 0–100 |
| evidence_coverage_pct | decimal | 0–100 |
| band | enum | Strong / Good / Potential / Low (per configured thresholds) |
| breakdown | array[{criterion_id, weight, evidence, stage, score_contribution}] | Stage = one of the 6 ranking-engine stages |
| is_stale | boolean | True when criteria_version has advanced past this score (FR-MATCH-004) |
| override | {value, recruiter_id, timestamp, reason}\|null | Never overwrites the AI-computed fields above (BR-HITL-01) |

## Entity: Explanation

| Field | Type | Notes |
|---|---|---|
| explanation_id | string (PK) | |
| match_score_id | FK | |
| type | enum | Why-match / Why-not |
| points | array[{text, category, provenance, confidence_basis}] | Category: Strong Match / Potential Gap / Risk-Concern (why-match) or "requires validation" item (why-not) |

## Entity: Recruiter Decision (audit log)

| Field | Type | Notes |
|---|---|---|
| decision_id | string (PK) | |
| requisition_id, candidate_id, recruiter_id | FK | |
| action | enum | Shortlist / Reject / Override / Note / Merge / Un-merge / Weight-change |
| reason | string\|null | Required for Reject (FR-HITL-007) |
| before_value / after_value | json | For overrides/weight changes |
| timestamp | timestamp | |

## Entity: Source Connection

See [04-Integration-Requirements](../04-Integration-Requirements) for the full integration model.

| Field | Type | Notes |
|---|---|---|
| connection_id | string (PK) | |
| recruiter_id | FK | Never shared/pooled across recruiters (NFR-SEC-003) |
| platform | enum | LinkedIn / Greenhouse / Lever / Workday / TopCV / VietnamWorks / ITviec / ... |
| integration_type | enum | Official-API / Browser-assisted |
| status | enum | Active / Expired / Disconnected |
| scope_granted | string | What the connection is authorized to read |
| connected_at, last_used_at | timestamp | |

## Relationships (summary)

```
Requisition 1───* Criterion
Requisition 1───* Match Score ───1 Unified Candidate Profile
Unified Candidate Profile ───* Candidate (raw, per-source)
Match Score 1───* Explanation
Requisition/Candidate ───* Recruiter Decision
Recruiter (User) 1───* Source Connection
```
