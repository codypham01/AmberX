# 04 — Claude Integration Spec

## 1. Purpose and scope

How the platform calls Claude: which models, what is sent, what comes back, how output is constrained and validated, and how cost, latency, and failure are managed.

**Governing constraints:**

| # | Constraint |
|---|---|
| CI-1 | The Claude Connector may transmit **only** an `ai_cv` accompanied by a valid Privacy Gate approval token ([06](06-privacy-anonymization-engine-spec.md)). |
| CI-2 | The model returns **evidence and assessments**, never the final score ([03](03-scoring-and-weighting-engine-spec.md), AD-1). |
| CI-3 | Every response is schema-constrained and validated before use (AD-3). |
| CI-4 | Original CV files, images, and photographs are **never** sent — not as attachments, not as document blocks, not as base64. The connector transmits redacted structured text only. |
| CI-5 | API credentials live server-side only; no client ever holds or proxies an Anthropic key. |

## 2. Model selection

| Purpose | Model | Rationale |
|---|---|---|
| **Default — candidate analysis** | `claude-opus-5` | Highest-quality reasoning over nuanced JD↔CV fit; 1M context; the assessment quality directly determines screening quality |
| Optional bulk extraction (admin-selected) | `claude-sonnet-5` | Lower cost per CV for very large batches where the org accepts the tradeoff; configured via `ai_configuration.bulk_model_id`, never chosen silently by the platform |
| Optional lightweight utility tasks | `claude-haiku-4-5` | Short, mechanical steps (e.g. language detection, summary shortening) |

Indicative list pricing (verify at implementation time):

| Model | Context | Input $/MTok | Output $/MTok |
|---|---|---|---|
| `claude-opus-5` | 1M | $5.00 | $25.00 |
| `claude-sonnet-5` | 1M | $2.00 | $10.00 |
| `claude-haiku-4-5` | 200K | $1.00 | $5.00 |

`SPEC-AI-001` — The model ID is configuration (`ai_configuration.model_id`), never a hard-coded literal in application code. A model change is an audited configuration event and must trigger a re-validation run of the evaluation set (§10) before it applies to production traffic.

`SPEC-AI-002` — The platform must not downgrade the configured model automatically for cost reasons. Cost-quality tradeoffs are an administrator decision.

## 3. Request construction

### 3.1 Message structure

| Part | Content | Cacheable |
|---|---|---|
| `system` | Role definition, evaluation rules, privacy instruction, output contract, provenance rules | ✅ highly stable |
| `messages[0]` (user) — block 1 | **Structured JD**: attributes, criteria, weights, mandatory rules | ✅ stable per requisition |
| `messages[0]` (user) — block 2 | **Anonymized candidate** (`ai_cv.content`) | ❌ varies per candidate |
| `messages[0]` (user) — block 3 | Task instruction: assess each criterion, cite evidence, state provenance and confidence | ✅ stable |

Ordering matters: the request is rendered `tools → system → messages`, and prompt caching matches on prefix, so **stable content must precede variable content**. The per-candidate block is placed last.

### 3.2 System prompt (canonical text, versioned)

```text
You are a Talent Acquisition candidate evaluation engine.

Your task is to assess a candidate against a supplied Job Description and
return structured evidence for each configured criterion.

RULES

1. Use ONLY information present in the supplied JD and candidate profile.
   Never introduce facts from outside the provided context.
2. For every criterion, return: a match state, the specific evidence you
   relied on (quoted from the candidate profile), a provenance label, and
   your confidence.
3. Provenance must be exactly one of:
     cv_explicit  - the candidate profile states this directly
     ai_inferred  - you concluded it; state the basis in the evidence note
     missing      - the profile does not contain this information
4. Missing information is NOT a negative finding. Report it as missing and,
   where relevant, as an item for the recruiter to validate. Never conclude
   that a candidate is unsuitable solely because information is absent.
5. Do NOT compute, estimate, or return an overall score, percentage, rank,
   or hiring decision. Scoring is performed outside this request.
6. The candidate information has been anonymized. Do not attempt to infer or
   reconstruct: age, gender, race or ethnicity, religion, marital or family
   status, health or disability, sexual orientation, political affiliation,
   personal contact details, or exact residential address. Do not reference
   any such attribute in your output, even if you believe you can infer it.
7. Evaluate ONLY job-related skills, qualifications, experience, education,
   certifications, languages, and the other configured criteria.
8. If the candidate profile is too sparse to assess a criterion, return the
   criterion with state "unknown" rather than guessing.

Return your assessment in the required structured format.
```

`SPEC-AI-003` — The system prompt is a versioned artifact (`prompt_template_id`, `prompt_version`) stored with every `ai_analysis`. A prompt change requires an evaluation run before rollout, and historical analyses retain the version that produced them.

### 3.3 User content shape

```text
JOB DESCRIPTION
  title, seniority, industry, location (city/country level)
  required_experience_years, required_education
  required_skills[], technical_skills[], soft_skills[]
  certifications[], languages[]

SCORING CRITERIA (assess each one)
  [{criterion_id, name, metric_type, classification, expected_value}]
  (weights are deliberately NOT sent — weighting is not the model's concern)

MANDATORY REQUIREMENTS (report met / not met / unknown, with evidence)
  [{rule_id, description, condition_summary}]

CANDIDATE  <candidate_id, e.g. CAND-000412>
  professional_summary
  career_history[]  (titles, companies, industries, dates)
  total_experience_years, relevant_experience_years
  skills[], technical_skills[], soft_skills[]
  education[], certifications[], languages[]
  location: city, country
  redacted_narrative_text
```

`SPEC-AI-004` — Criterion **weights are not transmitted**. Sending weights invites the model to pre-weight its assessment, which corrupts the separation in AD-1 and makes recalculation-without-AI (SPEC-ARCH-003) unsound.

### 3.4 Request parameters

| Parameter | Value | Rationale |
|---|---|---|
| `model` | `ai_configuration.model_id` (default `claude-opus-5`) | §2 |
| `max_tokens` | ~16,000 non-streaming; up to ~64,000 when streaming | Avoid mid-output truncation; streaming for large outputs avoids HTTP timeouts |
| `thinking` | `{ "type": "adaptive" }` | Current models use adaptive thinking; `budget_tokens` is rejected on current models |
| `output_config.effort` | `high` (default); `medium` acceptable for bulk extraction | Effort trades thoroughness against token spend; tune per route with measurement |
| `output_config.format` | JSON Schema for the candidate assessment object (§4) | Structured outputs; do not use the deprecated `output_format` parameter |
| `temperature` / `top_p` | **not sent** | Sampling parameters are not accepted on current models |
| Assistant prefill | **not used** | Prefill returns an error on current models; use structured output instead |
| `speed` | not set by default | Fast mode (`speed: "fast"`, beta flag, Opus-tier only, not available with the Batch API) may be enabled for interactive single-candidate scoring where latency matters |

## 4. Output contract

### 4.1 Response schema

The response is constrained to this shape via `output_config.format`. The SDK's parse helper validates it; the platform validates again independently.

```json
{
  "candidate_id": "CAND-000412",
  "criterion_assessments": [
    {
      "criterion_id": "crit_experience",
      "match_state": "matched | partially_matched | not_matched | unknown",
      "assessment": "7 years of SAP delivery experience across 3 full-cycle projects",
      "evidence": [
        {
          "quote": "Implemented SAP S/4HANA EAM solutions for a manufacturing client, 2021-2024",
          "location_hint": "Work Experience, position 2",
          "provenance": "cv_explicit",
          "confidence": "high"
        }
      ],
      "provenance": "cv_explicit",
      "confidence": "high"
    }
  ],
  "mandatory_findings": [
    {
      "rule_id": "mr_sap_5y",
      "status": "met | not_met | unknown",
      "evidence_ref": "Work Experience, positions 1-3",
      "note": "7 years total SAP experience stated"
    }
  ],
  "strengths": [
    { "text": "Strong S/4HANA implementation background", "evidence_ref": "...", "provenance": "cv_explicit" }
  ],
  "weaknesses": [
    { "text": "No evidence of SAP EAM in a regulated industry", "evidence_ref": null, "provenance": "missing" }
  ],
  "missing_requirements": [
    { "requirement": "German language", "note": "Not stated in profile", "provenance": "missing" }
  ],
  "why_not_items": [
    {
      "text": "Notice period not stated - confirm with candidate",
      "type": "validation_needed",
      "evidence_ref": null
    }
  ],
  "recommendation": "proceed | review | reject_suggested",
  "recommendation_rationale": "Meets all mandatory technical requirements with direct evidence.",
  "model_confidence": "high | medium | low"
}
```

`SPEC-AI-005` — The schema must **not** contain `overall_score`, `percentage`, `rank`, or `decision`. If a future schema revision adds a score-shaped field, the Scoring Engine must still ignore it; the validator rejects unknown top-level fields (`additionalProperties: false`).

### 4.2 Validation chain

Every response passes four checks, in order, before any part of it is stored:

| # | Check | On failure |
|---|---|---|
| V1 | **Stop reason** — is the turn a normal completion? A `refusal` stop reason (with `stop_details.category`) means the model declined; a `max_tokens` stop means truncation | Refusal → record and surface as `ai_failed` with the category; truncation → retry once at a higher `max_tokens` |
| V2 | **Schema validation** — the payload validates against §4.1 exactly | One retry with a corrective instruction; then `schema_failed` |
| V3 | **PII re-scan** — the response text contains no email, phone, URL, ID number, or name-shaped entity ([06](06-privacy-anonymization-engine-spec.md) §7) | Redact the offending span, mark `pii_detected_redacted`, raise a privacy alert |
| V4 | **Grounding check** — every `evidence.quote` is traceable to the supplied `ai_cv` content (normalized substring or high-similarity match) | Ungrounded evidence is stripped and the affected criterion is downgraded to `unknown`; if more than the configured share is ungrounded, `grounding_failed` |

`SPEC-AI-006` — A response failing V2 or V4 beyond threshold must not be partially stored. The candidate ends in `ai_failed` with a reason; no half-populated analysis is persisted.

## 5. Prompt caching

Candidate analysis is a high-repetition workload: the same system prompt and the same structured JD are re-sent for every candidate in a batch. Caching that prefix is the single largest cost lever.

| Segment | Cache breakpoint | Reuse |
|---|---|---|
| System prompt | ✅ | Across every request for every requisition |
| Structured JD + criteria + mandatory rules | ✅ | Across every candidate in a requisition |
| Task instruction | ✅ | Across every request |
| Candidate `ai_cv` content | ❌ (placed last, after the final breakpoint) | Unique per candidate |

Rules:

| # | Rule |
|---|---|
| PC-1 | Cache breakpoints are set with `cache_control: {type: "ephemeral"}`; a maximum of 4 breakpoints per request |
| PC-2 | The cached prefix must be byte-stable. No timestamps, request IDs, per-run counters, or non-deterministic JSON key ordering anywhere before the last breakpoint |
| PC-3 | Serialization of the JD block must be deterministic (sorted keys, fixed number formatting) so identical configurations produce identical bytes |
| PC-4 | Cache effectiveness is monitored via `usage.cache_read_input_tokens`; a sustained zero across a batch is an incident, not a cost curiosity |
| PC-5 | Minimum cacheable prefix length is model-dependent (roughly 512–4096 tokens); short JDs may not cache, and that is acceptable — the system must not pad content to force caching |
| PC-6 | Any change to the system prompt, JD, or criteria invalidates the cache for that requisition; this is expected after a configuration change |

## 6. Batch processing

| Mode | When used | Characteristics |
|---|---|---|
| **Interactive** | Single-candidate scoring, re-score on demand, recruiter-triggered re-analysis | Immediate response; standard (or fast-mode) request path |
| **Asynchronous batch** | Multi-CV jobs above `batch_threshold` (default 25 candidates) | Submitted as a message batch; ~50% lower cost; results retrieved when processing ends |

Batch rules:

| # | Rule |
|---|---|
| B-1 | Each candidate is one request in the batch, keyed by a `custom_id` of the form `{analysis_batch_id}:{candidate_id}` |
| B-2 | Results are correlated **by `custom_id` only** — never by array position; results may return in any order |
| B-3 | Per-request outcomes are handled individually: succeeded, errored, canceled, and expired are distinct terminal states mapped to candidate states |
| B-4 | The platform polls batch status until processing ends, with backoff; it does not hold a synchronous request open |
| B-5 | Every candidate in a batch must be pinned to the batch's `criteria_version` at submission time |
| B-6 | Batch mode and fast mode are mutually exclusive; a batch job never uses fast mode |
| B-7 | A candidate whose batch request errors is retried in the interactive path once before being marked `ai_failed` |

## 7. Reliability, retries, and rate limits

| Condition | Behavior |
|---|---|
| Connection error, timeout, 408/409/429/5xx | Retry with exponential backoff and jitter; default 3 total attempts (`ai_configuration.retry_policy`) |
| HTTP 429 with `retry-after` | Honor the header value; never retry faster than instructed |
| Sustained 429 across a batch | Reduce concurrency automatically, surface a "throttled by provider" status on the job, and continue rather than failing the job |
| 4xx other than 408/409/429 | Do **not** retry — it is a request defect; log with a correlation ID and fail the candidate |
| Refusal stop reason | Record category, mark `ai_failed`, surface to the user; consider enabling server-side fallback routing where the org accepts a secondary model |
| Provider outage | Batch pauses in a resumable state; uploaded files, parsed records, and anonymized views are all preserved; no duplicate analysis on resume |
| Idempotency | A request is keyed by `request_hash = hash(prompt_version, model_id, jd_block, ai_cv.content_hash)`; an identical hash within the retention window reuses the stored analysis instead of re-calling |

`SPEC-AI-007` — Retries must never re-run the anonymization step from unredacted source without re-running the Privacy Gate. A retry either reuses the approved `ai_cv` and its still-valid token, or restarts from anonymization.

`SPEC-AI-008` — Processing status must be visible per candidate at all times: `queued → ai_processing → scored | ai_failed`. A user must never see an indefinite spinner with no state.

## 8. Cost management and observability

| Item | Requirement |
|---|---|
| Token accounting | `token_usage` (input, output, cache read, cache write) is stored on every `ai_analysis` |
| Cost estimation | A batch shows an estimated cost before submission, computed from a pre-flight token count of the assembled prompt and the configured model's rates |
| Pre-flight sizing | Large CVs are token-counted before sending; a CV exceeding the configured per-request ceiling is truncated **only** with an explicit, recorded, user-visible notice — never silently |
| Budget controls | `ai_configuration.monthly_budget` supports alert thresholds and a hard stop; a hard stop pauses batches rather than failing them |
| Metrics | Per-request latency, retry count, cache hit rate, refusal rate, schema failure rate, grounding failure rate |
| Logging | Requests are logged by `request_hash`, `candidate_id`, model, token counts, and outcome. **Prompt bodies containing candidate content are not written to application logs** ([07](07-security-compliance-and-data-governance-spec.md)) |

## 9. Credential and transport security

| # | Requirement |
|---|---|
| S-1 | API credentials are stored in a managed secret store, injected at runtime, never in source, images, or client bundles |
| S-2 | All provider traffic is TLS; the connector is the only component permitted egress to the provider endpoint |
| S-3 | Credentials are rotatable without redeployment; rotation is an audited event |
| S-4 | The organization's data-processing posture with the provider (retention, training use, region) is recorded in [07](07-security-compliance-and-data-governance-spec.md) and reviewed before go-live |
| S-5 | Non-production environments must use synthetic or fully anonymized candidate data; real candidate CVs never enter a test environment |

## 10. Evaluation and change control

Because model and prompt changes silently alter screening outcomes, both are governed:

| # | Requirement |
|---|---|
| E-1 | A held-out evaluation set of JD↔CV pairs with recruiter-agreed expected assessments is maintained |
| E-2 | Any change to model, prompt version, schema, or effort level runs the evaluation set before production rollout |
| E-3 | Evaluation reports criterion-level agreement, evidence-grounding rate, refusal rate, and score distribution shift versus the current production configuration |
| E-4 | A change that shifts the mean score by more than the configured tolerance requires explicit product sign-off and a recorded decision |
| E-5 | The evaluation set must include: sparse CVs, non-English CVs, mixed-language CVs, OCR-derived CVs, over-qualified candidates, and near-miss candidates |
| E-6 | Model, prompt version, and engine version are stored on every analysis so any historical result can be explained by the configuration that produced it |
