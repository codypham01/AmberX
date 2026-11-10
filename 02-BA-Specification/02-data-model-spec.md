# 02 — Data Model Spec

## 1. Purpose

The entities the platform stores, their fields, states, and relationships — enough for an engineer to design a schema without re-deriving it from requirement prose, and enough for QA to know what must be true of stored data.

Conventions: `snake_case` field names; IDs are opaque strings; timestamps are UTC ISO 8601; percentages are decimals in the range 0–100.

## 2. Entity map

```mermaid
erDiagram
    ORGANIZATION ||--o{ USER : employs
    ORGANIZATION ||--o{ SCORING_TEMPLATE : owns
    ORGANIZATION ||--|| PRIVACY_POLICY : configures
    USER ||--o{ REQUISITION : owns
    REQUISITION ||--|| JD_DOCUMENT : has
    REQUISITION ||--o{ CRITERION : defines
    REQUISITION ||--o{ MANDATORY_RULE : defines
    REQUISITION ||--o{ ANALYSIS_BATCH : runs
    ANALYSIS_BATCH ||--o{ RAW_CANDIDATE : contains
    RAW_CANDIDATE ||--|| PRIVACY_PROCESSING_RECORD : produces
    RAW_CANDIDATE }o--|| CANDIDATE : "resolves to"
    CANDIDATE ||--o{ MATCH_SCORE : scored_by
    REQUISITION ||--o{ MATCH_SCORE : scores
    MATCH_SCORE ||--o{ SCORE_BREAKDOWN_ITEM : contains
    MATCH_SCORE ||--|| AI_ANALYSIS : explained_by
    CANDIDATE ||--o{ CANDIDATE_DECISION : receives
    CANDIDATE ||--o{ PIPELINE_EVENT : progresses
    USER ||--o{ AUDIT_ENTRY : generates
    JD_DOCUMENT ||--|| JD_FEATURE_SNAPSHOT : "described by"
    LOCATION_REFERENCE ||--o{ REQUISITION : "job located in"
    LOCATION_REFERENCE ||--o{ CANDIDATE : "candidate located in"
    ORGANIZATION ||--o{ MARKET_BENCHMARK : curates
```

---

## 3. Core entities

### 3.1 `organization`

| Field | Type | Notes |
|---|---|---|
| `organization_id` | string (PK) | |
| `name` | string | |
| `default_locale` | enum | `en`, `vi` |
| `data_region` | string | Where candidate data is stored; drives cross-border transfer posture ([07](07-security-compliance-and-data-governance-spec.md)) |
| `retention_days_candidate` | int | Default candidate-data retention; purge/anonymize on expiry |
| `created_at` | timestamp | |

### 3.2 `user`

| Field | Type | Notes |
|---|---|---|
| `user_id` | string (PK) | |
| `organization_id` | string (FK) | |
| `display_name`, `email` | string | Platform user identity, not candidate data |
| `role` | enum | `recruiter`, `ta`, `hr`, `head_ta`, `admin` |
| `can_view_candidate_identity` | boolean | Derived from role + policy; gates re-identification ([06](06-privacy-anonymization-engine-spec.md) §8) |
| `status` | enum | `active`, `suspended`, `disabled` |
| `last_login_at` | timestamp | |

### 3.3 `requisition`

The unit of work binding a JD to its criteria, configuration version, and candidate pipeline.

| Field | Type | Notes |
|---|---|---|
| `requisition_id` | string (PK) | |
| `organization_id`, `owner_user_id` | string (FK) | |
| `title` | string | e.g. "Senior SAP EAM Consultant" |
| `department`, `job_function`, `industry` | string \| null | Analytics dimensions ([08](08-analytics-and-reporting-spec.md)) |
| `job_category` | string \| null | Normalized category used for specialization analytics |
| `location_country`, `location_city`, `region` | string \| null | Regional analytics dimensions (job-location lens, [14](14-talent-supply-and-jd-effectiveness-spec.md) §3) |
| `location_id` | string (FK) \| null | Resolved job location in `location_reference` (§7.3) |
| `seniority`, `employment_type` | enum \| null | |
| `work_mode` | enum | `onsite`, `hybrid`, `remote`, `not_stated` |
| `posted_at` | timestamp \| null | When the job was published; distinct from `opened_at`. Drives applicant-flow metrics ([14](14-talent-supply-and-jd-effectiveness-spec.md) §8) |
| `posting_channels` | array[enum] | `company_site`, `job_board`, `social`, `referral`, `agency`, `internal`, `other` — recruiter-recorded |
| `intake_completeness` | enum | `all_applicants`, `pre_screened`, `unknown` — whether uploaded CVs are every applicant or a subset |
| `status` | enum | `draft`, `active`, `on_hold`, `closed` |
| `criteria_version` | int | Increments on any change to criteria, weights, mandatory rules, or bands |
| `scoring_template_id` | string (FK) \| null | Template the configuration was instantiated from |
| `opened_at`, `closed_at` | timestamp \| null | Drives time-to-hire |
| `created_at`, `updated_at` | timestamp | |

### 3.4 `jd_document`

| Field | Type | Notes |
|---|---|---|
| `jd_document_id` | string (PK) | |
| `requisition_id` | string (FK) | |
| `source_type` | enum | `file`, `pasted_text` |
| `file_ref` | object \| null | Immutable storage reference: bucket, key, checksum, mime, size |
| `extracted_text_ref` | object | Storage reference to extracted text |
| `attributes` | object | Structured JD attributes (below) |
| `extraction_confidence` | decimal | 0–100 |
| `version` | int | A replaced JD creates a new version; prior versions are retained |
| `created_at` | timestamp | |

`jd_document.attributes` — each value carries `{value, confidence, source}` where `source` is `extracted` or `user_edited`:

`job_title`, `department`, `job_function`, `industry`, `location`, `required_experience_years`, `required_education`, `required_skills[]`, `technical_skills[]`, `soft_skills[]`, `certifications[]`, `languages[]`, `seniority`, `employment_type`, `salary_range`, `mandatory_requirements[]`, `preferred_requirements[]`.

### 3.4a `jd_feature_snapshot`

One row per `jd_document.version`, computed deterministically when the version is saved. Full feature list and buckets: [14](14-talent-supply-and-jd-effectiveness-spec.md) §4.4.

| Field | Type | Notes |
|---|---|---|
| `jd_feature_snapshot_id` | string (PK) | |
| `jd_document_id`, `version` | FK / int | |
| `feature_extractor_version` | string | A changed extractor recomputes explicitly, never silently |
| `features` | object | `word_count`, `mandatory_requirement_count`, `preferred_requirement_count`, `required_experience_years`, `salary_disclosed`, `work_mode_stated`, `title_words`, `language`, `exclusionary_flags[]`, `seniority_years_mismatch`, `config_stricter_than_jd` |
| `jd_check_results` | array[object] | `{check_id, severity, message_key, acknowledged, acknowledged_reason}` — JC-1 … JC-7 |
| `computed_at` | timestamp | |

### 3.5 `criterion`

| Field | Type | Notes |
|---|---|---|
| `criterion_id` | string (PK) | |
| `requisition_id` | string (FK) | |
| `criteria_version` | int | The configuration version this row belongs to |
| `name` | string | e.g. "Technical Skills" |
| `metric_type` | enum | `experience`, `technical_skills`, `industry`, `education`, `certification`, `location`, `language`, `soft_skills`, `custom` |
| `classification` | enum | `mandatory`, `preferred`, `optional` |
| `weight_pct` | decimal | All criteria of a version sum to exactly 100 |
| `expected_value` | object \| null | Target definition, e.g. `{min_years: 5}` or `{skills: ["SAP S/4HANA"]}` |
| `evidence_required` | boolean | If true, an inference-only match cannot score full credit |
| `display_order` | int | |

**Invariant `INV-CRIT-01`:** `SUM(weight_pct) = 100` for every `(requisition_id, criteria_version)`. Writes that would break this are rejected.

### 3.6 `mandatory_rule`

| Field | Type | Notes |
|---|---|---|
| `mandatory_rule_id` | string (PK) | |
| `requisition_id`, `criteria_version` | FK / int | |
| `description` | string | e.g. "5+ years SAP experience" |
| `linked_criterion_id` | string (FK) \| null | Optional link to the criterion it constrains |
| `condition` | object | Machine-evaluable condition, e.g. `{field: "total_experience_years", op: ">=", value: 5}` |
| `failure_action` | enum | `hard_reject`, `score_penalty`, `warning_only` |
| `penalty_pct` | decimal \| null | Required when `failure_action = score_penalty` |
| `unknown_treatment` | enum | `treat_as_unmet`, `treat_as_warning` (default `treat_as_warning` — missing ≠ failed) |

### 3.7 `scoring_template`

| Field | Type | Notes |
|---|---|---|
| `scoring_template_id` | string (PK) | |
| `organization_id` | string (FK) | |
| `name`, `description` | string | e.g. "SAP Consultant – Standard" |
| `version` | int | Templates are versioned; requisitions record the version used |
| `criteria_definition` | array[object] | Same shape as `criterion`, without requisition binding |
| `mandatory_rules_definition` | array[object] | |
| `band_thresholds` | object | `{excellent: 90, strong: 80, good: 70, moderate: 60}` |
| `is_active` | boolean | |
| `created_by`, `created_at` | FK / timestamp | |

---

## 4. Candidate entities

The model deliberately separates **what was uploaded** (`raw_candidate`), **who the person is** (`candidate`), and **what the AI was allowed to see** (`ai_cv`).

### 4.1 `raw_candidate`

One row per uploaded CV file. Immutable after parsing.

| Field | Type | Notes |
|---|---|---|
| `raw_candidate_id` | string (PK) | |
| `analysis_batch_id` | string (FK) \| null | Null for single uploads |
| `uploaded_by_user_id` | string (FK) | |
| `file_ref` | object | Immutable original file: bucket, key, checksum, mime, size, page count |
| `intake_relative_path` | string \| null | Path within the uploaded folder or archive, retained for traceability to the recruiter's own structure |
| `intake_channel` | enum | Same values as `requisition.posting_channels` plus `unknown`; set per batch by the recruiter, never derived from folder names |
| `extracted_text_ref` | object \| null | Raw extracted text (classified as candidate PII) |
| `parse_status` | enum | `pending`, `parsed`, `needs_review`, `parse_failed` |
| `parse_confidence` | decimal | 0–100 |
| `used_ocr` | boolean | |
| `resolved_candidate_id` | string (FK) \| null | Set once dedup resolution completes |
| `created_at` | timestamp | |

### 4.2 `candidate` (canonical person record)

| Field | Type | Notes |
|---|---|---|
| `candidate_id` | string (PK) | The pseudonymous ID used everywhere outside the identity view, e.g. `CAND-000123` |
| `organization_id` | string (FK) | |
| `source_raw_candidate_ids` | array[string] | Every uploaded CV resolved to this person |
| `identity_ref` | string | Pointer to the restricted `candidate_identity` record |
| `professional_profile` | object | The non-identifying profile (below) |
| `field_conflicts` | array[object] | `{field, values_by_source[]}` — populated when merged sources disagree |
| `dedup_status` | enum | `unreviewed`, `merged`, `kept_separate` |
| `created_at`, `updated_at` | timestamp | |

`candidate.professional_profile` fields — every entry carries `{value, provenance, confidence}` where `provenance ∈ {cv_explicit, ai_inferred, missing}`:

| Field | Type |
|---|---|
| `current_position`, `current_company` | string |
| `total_experience_years`, `relevant_experience_years` | decimal |
| `professional_summary` | string |
| `skills[]`, `technical_skills[]`, `soft_skills[]` | array[object] |
| `industries[]`, `previous_companies[]` | array[object] |
| `education[]` | array[{degree, field, institution, year}] |
| `certifications[]` | array[{name, issuer, year}] |
| `languages[]` | array[{language, level}] |
| `location_city`, `location_country` | string — **generalized**; street-level data is never stored here |
| `location_id` | FK → `location_reference` (§7.3), resolved deterministically; `null` = unknown |
| `relocation_willingness` | enum `yes`, `no`, `conditional`, `not_stated` — **`cv_explicit` only, never inferred** |
| `remote_preference` | enum `onsite`, `hybrid`, `remote_only`, `not_stated` — **`cv_explicit` only** |
| `career_history[]` | array[{title, company, industry, start, end}] |
| `employment_gaps[]` | array[{start, end}] |

### 4.3 `candidate_identity` (restricted)

Physically and logically separated from `candidate`. Access requires `can_view_candidate_identity` and is always audited.

| Field | Type | Notes |
|---|---|---|
| `identity_id` | string (PK) | |
| `candidate_id` | string (FK) | |
| `full_name` | string (encrypted) | |
| `contact` | object (encrypted) | email, phone, messaging identifiers |
| `address` | object (encrypted) | Full address as it appeared on the CV |
| `social_urls` | array[string] (encrypted) | |
| `photo_ref` | object \| null | Stored only if org policy retains it; never referenced by AI paths |
| `date_of_birth` | date (encrypted) \| null | |
| `government_ids` | object (encrypted) \| null | Stored only if a lawful, documented reason exists; never AI-accessible |
| `access_log_ref` | string | Pointer to the audit stream of reads on this record |

**Invariant `INV-IDENT-01`:** No field of `candidate_identity` may appear in any AI request payload, analytics aggregate, export for a role lacking identity permission, log line, or notification.

### 4.4 `ai_cv` (anonymized processing view)

The only candidate representation the Claude Connector may transmit.

| Field | Type | Notes |
|---|---|---|
| `ai_cv_id` | string (PK) | |
| `candidate_id` | string (FK) | Referenced by pseudonymous ID only |
| `privacy_policy_version` | int | Policy applied when this view was produced |
| `content` | object | Anonymized professional profile + redacted narrative text |
| `content_hash` | string | Used to detect drift and to key prompt caching |
| `generated_at` | timestamp | |
| `expires_at` | timestamp \| null | Optional TTL for reprocessing hygiene |

### 4.5 `privacy_processing_record`

One per `raw_candidate` — the evidence that anonymization happened, without storing what was removed.

| Field | Type | Notes |
|---|---|---|
| `privacy_record_id` | string (PK) | |
| `raw_candidate_id`, `candidate_id` | FK | |
| `policy_version` | int | |
| `detected_categories` | array[enum] | e.g. `email`, `phone`, `address`, `social_url`, `photo`, `dob`, `government_id`, `reference`, `emergency_contact`, `sensitive_attribute` |
| `entity_counts` | object | Count per category — **counts only, never values** |
| `actions_applied` | array[object] | `{category, action}` where action ∈ `redact`, `mask`, `replace`, `generalize`, `remove` |
| `residual_findings` | array[object] | `{category, count, severity}` — non-empty means the gate blocks |
| `gate_result` | enum | `approved`, `blocked` |
| `gate_reason` | string \| null | Category-level reason; never contains a raw value |
| `approval_token_id` | string \| null | Consumed by the Claude Connector |
| `processed_at` | timestamp | |

---

## 5. Scoring entities

### 5.1 `match_score`

One row per `(requisition_id, candidate_id, criteria_version)`.

| Field | Type | Notes |
|---|---|---|
| `match_score_id` | string (PK) | |
| `requisition_id`, `candidate_id` | FK | |
| `criteria_version` | int | Ties the score to the exact configuration used |
| `scoring_template_snapshot` | object | Full frozen copy of criteria, weights, rules, bands as applied |
| `overall_score` | decimal | 0–100, computed by the Scoring Engine |
| `band` | enum | `excellent`, `strong`, `good`, `moderate`, `low` |
| `mandatory_status` | enum | `passed`, `failed_hard`, `failed_penalty`, `warning`, `unknown` |
| `mandatory_findings` | array[object] | `{rule_id, met, evidence_ref, action_taken}` |
| `confidence_score` | decimal | 0–100, platform-computed ([03](03-scoring-and-weighting-engine-spec.md) §5) |
| `confidence_level` | enum | `high`, `medium`, `low` — derived from `confidence_score` |
| `evidence_coverage_pct` | decimal | 0–100 |
| `is_stale` | boolean | True when the requisition's `criteria_version` has advanced |
| `ai_analysis_id` | string (FK) | The AI output this score was derived from |
| `computed_at` | timestamp | |
| `engine_version` | string | Scoring engine build; required for reproducibility |
| `override` | object \| null | `{value, reason, user_id, timestamp}` — **never overwrites `overall_score`** |

**Invariant `INV-SCORE-01`:** `overall_score` is always the engine-computed value. A display layer showing an override must expose the original value alongside it.

### 5.2 `score_breakdown_item`

| Field | Type | Notes |
|---|---|---|
| `breakdown_item_id` | string (PK) | |
| `match_score_id` | string (FK) | |
| `criterion_id`, `criterion_name` | FK / string | Name denormalized so historical breakdowns survive criterion edits |
| `weight_pct` | decimal | As applied |
| `raw_score` | decimal | 0–100 for this criterion before weighting |
| `weighted_contribution` | decimal | `raw_score × weight_pct / 100` |
| `match_state` | enum | `matched`, `partially_matched`, `not_matched`, `unknown` |
| `evidence` | array[object] | `{quote, location_hint, provenance, confidence}` |
| `stage` | enum | Which matching stage produced it ([03](03-scoring-and-weighting-engine-spec.md) §3) |
| `notes` | string \| null | Engine-generated rationale, not model prose |

**Invariant `INV-SCORE-02:`** `overall_score = ROUND(Σ weighted_contribution, 2)` adjusted only by documented mandatory-rule effects. No unexplained residual is permitted.

### 5.3 `ai_analysis`

The validated model output. Stored verbatim after validation so any score can be re-derived and audited.

| Field | Type | Notes |
|---|---|---|
| `ai_analysis_id` | string (PK) | |
| `candidate_id`, `requisition_id` | FK | |
| `ai_cv_id` | FK | Exactly what the model saw |
| `model_id` | string | e.g. `claude-opus-5` |
| `prompt_template_id`, `prompt_version` | string / int | |
| `request_hash` | string | Enables deduplication and cache analysis |
| `criterion_assessments` | array[object] | `{criterion_id, assessment, evidence[], confidence, provenance}` |
| `strengths[]`, `weaknesses[]`, `missing_requirements[]` | array[object] | `{text, evidence_ref, provenance}` |
| `why_not_items[]` | array[object] | `{text, type: validation_needed \| confirmed_concern, evidence_ref}` |
| `recommendation` | enum | `proceed`, `review`, `reject_suggested` — advisory only |
| `recommendation_rationale` | string | |
| `model_confidence` | enum | `high`, `medium`, `low` — the model's own stated confidence, distinct from `confidence_score` |
| `validation_status` | enum | `passed`, `pii_detected_redacted`, `schema_failed`, `grounding_failed` |
| `token_usage` | object | `{input, output, cache_read, cache_write}` for cost accounting |
| `latency_ms` | int | |
| `created_at` | timestamp | |

---

## 6. Decision, pipeline & audit entities

### 6.1 `candidate_decision`

| Field | Type | Notes |
|---|---|---|
| `decision_id` | string (PK) | |
| `requisition_id`, `candidate_id`, `user_id` | FK | |
| `action` | enum | `shortlist`, `reject`, `override_score`, `add_note`, `merge`, `unmerge`, `reopen` |
| `reason_code` | string \| null | Required for `reject` (configurable reason list) |
| `reason_text` | string \| null | |
| `before_value`, `after_value` | json \| null | For overrides |
| `created_at` | timestamp | |

### 6.2 `pipeline_event`

The spine of all recruitment analytics. One row per stage transition per candidate per requisition.

| Field | Type | Notes |
|---|---|---|
| `pipeline_event_id` | string (PK) | |
| `requisition_id`, `candidate_id` | FK | |
| `stage` | enum | `cv_received`, `screened`, `shortlisted`, `interviewed`, `offered`, `accepted`, `onboarded`, `rejected`, `withdrawn` |
| `occurred_at` | timestamp | The business time, which may differ from record time |
| `recorded_at` | timestamp | |
| `recorded_by_user_id` | FK \| null | Null when system-generated (e.g. `screened` on scoring completion) |
| `source` | enum | `system`, `manual`, `ats_import` |
| `external_ref` | string \| null | ATS identifier when imported |
| `metadata` | object \| null | e.g. rejection reason, offer value band |

**Invariant `INV-PIPE-01`:** Stage transitions are append-only. A correction is a new event with `metadata.corrects_event_id`, never an update or delete.

### 6.3 `analysis_batch`

| Field | Type | Notes |
|---|---|---|
| `analysis_batch_id` | string (PK) | |
| `requisition_id`, `submitted_by_user_id` | FK | |
| `criteria_version` | int | Pinned at submission |
| `intake_mode` | enum | `single`, `multi_select`, `folder`, `archive` |
| `intake_source_name` | string \| null | Folder or archive name — a recruiter-facing hint only, never auto-written to candidate fields |
| `files_found`, `files_queued` | int | As reported in the pre-submission manifest |
| `files_skipped` | array[object] | `{reason, count}` where reason ∈ `unsupported_format`, `lock_or_system_file`, `empty_file`, `depth_exceeded`, `duplicate_checksum`, `already_in_requisition` |
| `total_candidates` | int | Equals `files_queued` |
| `state_counts` | object | `{queued, parsing, privacy, ai, scored, needs_review, privacy_blocked, parse_failed, ai_failed}` |
| `status` | enum | `queued`, `running`, `paused`, `completed`, `completed_with_errors`, `cancelled` |
| `started_at`, `completed_at` | timestamp | |
| `cost_estimate` | object | Token and currency estimate for the batch |

### 6.4 `audit_entry`

Append-only, immutable, exportable.

| Field | Type | Notes |
|---|---|---|
| `audit_id` | string (PK) | |
| `organization_id`, `actor_user_id` | FK | `actor_user_id` null only for system actions, which must set `actor_system` |
| `event_type` | enum | `jd_uploaded`, `cv_uploaded`, `config_changed`, `analysis_started`, `analysis_completed`, `privacy_processed`, `privacy_blocked`, `score_overridden`, `candidate_shortlisted`, `candidate_rejected`, `identity_viewed`, `report_exported`, `candidate_deleted`, `role_changed`, `ai_config_changed`, `jd_check_acknowledged`, `market_benchmark_changed`, `location_reference_changed`, `supply_config_changed`, `cv_signal_fairness_flagged` |
| `subject_type`, `subject_id` | string | e.g. `candidate` / `CAND-000123` |
| `before_value`, `after_value` | json \| null | PII-free representations only |
| `context` | object | Requisition, batch, configuration version, IP, user agent |
| `occurred_at` | timestamp | |

**Invariant `INV-AUDIT-01`:** `audit_entry` rows are never updated or deleted. Retention expiry archives them; it does not rewrite them.

---

## 7. Configuration entities

### 7.1 `privacy_policy`

| Field | Type | Notes |
|---|---|---|
| `privacy_policy_id` | string (PK) | |
| `organization_id` | FK | |
| `version` | int | Recorded on every `privacy_processing_record` |
| `rules` | array[object] | `{category, action, configurable}` — see [06](06-privacy-anonymization-engine-spec.md) §3 |
| `blocking_categories` | array[enum] | Categories whose residual presence blocks the Privacy Gate |
| `photo_handling` | enum | `remove`, `placeholder`, `mask` — never `send_to_ai` |
| `retain_original_days` | int | |
| `updated_by`, `updated_at` | FK / timestamp | |

### 7.2 `ai_configuration`

| Field | Type | Notes |
|---|---|---|
| `ai_configuration_id` | string (PK) | |
| `organization_id` | FK | |
| `model_id` | string | Default `claude-opus-5` |
| `bulk_model_id` | string \| null | Optional cheaper model for high-volume extraction, admin-selected |
| `effort` | enum | `low`, `medium`, `high`, `xhigh`, `max` |
| `max_output_tokens` | int | |
| `batch_mode_enabled` | boolean | Use the asynchronous batch pathway for large jobs |
| `retry_policy` | object | `{max_attempts, backoff_base_ms, jitter}` |
| `monthly_budget` | object \| null | Cost ceiling and alert thresholds |
| `updated_by`, `updated_at` | FK / timestamp | |

### 7.3 `location_reference`

Canonical location taxonomy for both location lenses. Full rules: [14](14-talent-supply-and-jd-effectiveness-spec.md) §4.1.

| Field | Type | Notes |
|---|---|---|
| `location_id` | string (PK) | |
| `country_code` | string | ISO 3166-1 alpha-2 |
| `admin_unit` | string | Current first-level unit (province / centrally-governed city) |
| `city_label_vi`, `city_label_en` | string | |
| `macro_region` | string | e.g. VN `north` / `central` / `south` |
| `market` | string | Organization grouping, e.g. `SEA` |
| `aliases` | array[string] | Variants, unaccented forms, abbreviations |
| `legacy_units` | array[{name, valid_to}] | e.g. Bình Dương → Ho Chi Minh City, valid_to 2025-06-30 |
| `effective_from`, `effective_to` | date \| null | |

### 7.4 `market_benchmark`

Admin-curated external reference values. Never scraped; never blended into own-data metrics ([14](14-talent-supply-and-jd-effectiveness-spec.md) §10).

| Field | Type | Notes |
|---|---|---|
| `benchmark_id` | string (PK) | |
| `organization_id` | FK | |
| `metric`, `dimensions` | string / object | |
| `value`, `unit`, `period` | decimal / string / string | |
| `source_name`, `source_url` | string | |
| `reliability` | enum | `platform_data`, `survey`, `secondary` |
| `retrieved_at`, `curated_by` | date / FK | |

### 7.5 `supply_configuration`

| Field | Type | Notes |
|---|---|---|
| `organization_id` | FK (PK) | |
| `qualified_band_min` | enum | Default `good` |
| `min_cell_size` | int | Default 5, shared with [08](08-analytics-and-reporting-spec.md) `SPEC-ANLY-004` |
| `hdi_weights`, `hdi_reference_points` | object | Defaults: weights 0.35 / 0.25 / 0.20 / 0.20; `qpr_target` 8; `days_ref` 45 |
| `trend_threshold_pct`, `trend_min_cvs`, `trend_min_requisitions` | decimal / int / int | Defaults ±15%, 20, 2 |
| `jd_check_max_mandatory`, `jd_check_word_range` | int / object | Defaults 8; 120–900 |
| `exclusionary_lexicon_version` | string | Legal-reviewed, bilingual |
| `updated_by`, `updated_at` | FK / timestamp | Changes audited as `supply_config_changed` |

---

### 7.6 `cv_signal_snapshot`

One row per `match_score`, written when the score is computed. Signal catalogue and rules: [15](15-cv-signals-and-hiring-outcome-spec.md) §3–§4.

| Field | Type | Notes |
|---|---|---|
| `cv_signal_snapshot_id` | string (PK) | |
| `organization_id`, `candidate_id`, `requisition_id`, `match_score_id` | FK | |
| `signal_extractor_version` | string | Changed extractor recomputes explicitly |
| `signals` | object | Content and presentation signals |
| `proxy_signals` | object | Gap, gap explained, photo detected, employer / institution tier. Readable only by the fairness view |
| `computed_at` | timestamp | |

`INV-CVS-01`: no scoring, ranking, or tie-break code path reads `cv_signal_snapshot`.

## 8. Enumerations (canonical)

| Enum | Values |
|---|---|
| `role` | `recruiter`, `ta`, `hr`, `head_ta`, `admin` |
| `band` | `excellent`, `strong`, `good`, `moderate`, `low` |
| `provenance` | `cv_explicit`, `ai_inferred`, `missing` |
| `match_state` | `matched`, `partially_matched`, `not_matched`, `unknown` |
| `mandatory_status` | `passed`, `failed_hard`, `failed_penalty`, `warning`, `unknown` |
| `failure_action` | `hard_reject`, `score_penalty`, `warning_only` |
| `candidate_processing_state` | `queued`, `parsing`, `needs_review`, `parse_failed`, `privacy_processing`, `privacy_blocked`, `ai_processing`, `ai_failed`, `scored` |
| `pipeline_stage` | `cv_received`, `screened`, `shortlisted`, `interviewed`, `offered`, `accepted`, `onboarded`, `rejected`, `withdrawn` |
| `pii_category` | `email`, `phone`, `messaging_id`, `address_exact`, `postal_code`, `social_url`, `photo`, `dob`, `age`, `government_id`, `financial`, `reference_contact`, `emergency_contact`, `family_info`, `place_of_origin`, `sensitive_attribute` |
| `work_mode` | `onsite`, `hybrid`, `remote`, `not_stated` |
| `channel` | `company_site`, `job_board`, `social`, `referral`, `agency`, `internal`, `other`, `unknown` (`unknown` only on `raw_candidate.intake_channel`) |
| `intake_completeness` | `all_applicants`, `pre_screened`, `unknown` |
| `location_match` | `local`, `same_region`, `same_country`, `other_country`, `unknown` |
| `relocation_willingness` | `yes`, `no`, `conditional`, `not_stated` |
| `hdi_label` | `easy`, `moderate`, `hard`, `insufficient_data` |
| `trend_label` | `rising`, `stable`, `falling`, `insufficient_data` |
| `benchmark_reliability` | `platform_data`, `survey`, `secondary` |
| `cv_signal_group` | `content`, `presentation`, `proxy` |
| `cv_length_bucket` | `le_1_page`, `2_pages`, `3_4_pages`, `5_plus_pages` |

## 9. Candidate processing state machine

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> parsing
    parsing --> parse_failed
    parsing --> needs_review
    parsing --> privacy_processing
    needs_review --> privacy_processing : recruiter confirms fields
    privacy_processing --> privacy_blocked
    privacy_processing --> ai_processing : gate approved
    privacy_blocked --> privacy_processing : policy fixed / re-run
    ai_processing --> ai_failed
    ai_processing --> scored
    ai_failed --> ai_processing : retry
    scored --> scored : recalculated (new criteria_version)
    parse_failed --> [*]
    scored --> [*]
```

`SPEC-DATA-001` — A candidate in `privacy_blocked`, `parse_failed`, or `ai_failed` must remain visible in the candidate list with its reason. Failed candidates are never silently dropped from counts; they are reported in their own bucket.

## 10. Retention and deletion

| Data | Default retention | On expiry / erasure request |
|---|---|---|
| Original CV file | `organization.retain_original_days` | Hard delete from object storage; checksum retained in audit |
| `candidate_identity` | Same as original CV | Cryptographic erasure (key destruction) or hard delete |
| `candidate.professional_profile` | `retention_days_candidate` | Anonymize: retain aggregate-safe fields only |
| `ai_cv` | Shortest of policy TTL or candidate retention | Delete; hash retained for audit |
| `match_score`, `score_breakdown_item`, `ai_analysis` | Candidate retention | Delete or reduce to non-attributable aggregates |
| `pipeline_event` | Analytics retention (longer) | Retain with `candidate_id` replaced by an irreversible surrogate |
| Candidate `location_id` used in supply aggregates | Analytics retention | Kept only as part of non-attributable aggregates; never retained with a re-identifiable key |
| `cv_signal_snapshot` | Candidate retention | Deleted with the candidate; published aggregates keep counts only ([15](15-cv-signals-and-hiring-outcome-spec.md) CVS-PRIV-6) |
| `jd_feature_snapshot`, `market_benchmark`, `location_reference` | Not candidate data | Retained with the requisition / organization configuration |
| `audit_entry`, `privacy_processing_record` | Compliance retention (longest) | Archive; never rewritten |

`SPEC-DATA-002` — A right-to-erasure request must remove or irreversibly anonymize every record above across all stores, while preserving audit and privacy-processing evidence that contains no personal values.
