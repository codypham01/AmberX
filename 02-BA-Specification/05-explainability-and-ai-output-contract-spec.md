# 05 — Explainability & AI Output Contract Spec

## 1. Purpose

A score a recruiter cannot defend is worse than no score: it produces confident decisions with no basis. This spec defines what "explainable" means operationally, how provenance is enforced, and what controls prevent the AI layer from producing statements it cannot support.

## 2. The operational definition of explainable

> A score is explainable **if and only if** for every point of `overall_score` there exists a traceable path:
>
> **Criterion → Weight → Evidence (with provenance) → Score contribution → Pipeline stage**

This is a testable invariant, not a UX aspiration:

| # | Invariant |
|---|---|
| EX-1 | `Σ weighted_contribution` reconciles to `base_score` within 0.01 — no unexplained residual |
| EX-2 | Every `score_breakdown_item` carries either at least one evidence entry, or an explicit `unknown` state with a stated reason |
| EX-3 | Every deviation between `base_score` and `final_score` maps to a named `mandatory_finding` |
| EX-4 | No API response containing a score omits the breakdown reference; no UI surface renders a score without a path to it |

## 3. The provenance contract

Every fact the platform shows a user carries exactly one provenance label. The label is a **stored field** on the data object — not a colour, badge, or template decision — so no UI change can silently strip it.

| Label | Meaning | Example | Effect on scoring |
|---|---|---|---|
| `cv_explicit` | Stated directly in the candidate's own document | "7 years SAP EAM experience" | Counts toward Evidence Coverage; eligible for full credit |
| `ai_inferred` | Concluded by the model, not stated anywhere | "Likely senior level, based on title progression" | Does **not** count toward coverage; capped when `evidence_required = true` |
| `missing` | The document does not contain this information | "German language: not stated" | Excluded from coverage denominator under `neutral_partial`; never treated as a negative fact |

`SPEC-EXPL-001` — An `ai_inferred` item must state its basis in plain language ("inferred from job-title progression; not explicitly stated"). An inference with no stated basis is rejected by the validator.

`SPEC-EXPL-002` — `ai_inferred` and `cv_explicit` must be visually distinguishable by more than colour alone (icon plus text label), for accessibility and to prevent conflation in printed and exported output.

`SPEC-EXPL-003` — Provenance survives every transformation: it is preserved through comparison views, batch summaries, PDF/Excel/CSV exports, and any API response.

## 4. Grounding — the anti-hallucination control

Model-generated text is grounded when every factual claim traces to supplied input. Grounding is enforced mechanically, not assumed.

| Layer | Control |
|---|---|
| **Prompt** | The model is instructed to use only supplied context and to return quoted evidence for every assessment ([04](04-claude-integration-spec.md) §3.2) |
| **Schema** | Every assessment requires an `evidence[]` array; `additionalProperties: false` prevents free-floating commentary fields |
| **Validation** | Each `evidence.quote` is matched against the supplied `ai_cv` content by normalized substring or high-similarity comparison |
| **Degradation** | An ungrounded quote is stripped and its criterion downgraded to `unknown` — the platform never displays an unverifiable quotation |
| **Threshold** | If the ungrounded share exceeds the configured limit, the whole analysis is rejected as `grounding_failed` and retried once |

`SPEC-EXPL-004` — Generated summary and recommendation text must not contain a factual claim absent from the criterion assessments. A claim that cannot be traced to a stored evidence item is a defect, not stylistic licence.

`SPEC-EXPL-005` — A generated summary must never contradict the score breakdown (e.g. praising certification strength for a candidate whose certification criterion scored `not_matched`). Contradiction checks run on the summary before storage.

## 5. The "Why this candidate" view

Assembled by the Explainability Module from stored breakdown and analysis data — never generated independently.

| Section | Content | Rule |
|---|---|---|
| Header | Score, band, confidence level, evidence coverage | All four always shown together |
| Criterion table | Criterion, weight, raw score, contribution, match state, stage | One row per configured criterion, no omissions |
| Evidence | Quoted text with location hint and provenance chip | Expandable per criterion |
| Strengths | Evidence-backed positive findings | Each cites at least one evidence item |
| Gaps | Confirmed absences, distinguished from unknowns | Wording differs for `not_matched` vs `missing` |
| Mandatory findings | Rule, status, evidence, action taken | Always visible when any rule is not `passed` |
| Recommendation | Advisory verb plus rationale | Labelled advisory; never rendered as a decision status |

## 6. The "Why NOT" view

The counterpart view exists to counteract automation bias: a recruiter looking only at a high score will not spontaneously ask what could be wrong.

| # | Rule |
|---|---|
| WN-1 | "Why NOT" is reachable with the same prominence and navigational depth as "Why this candidate matches" — never hidden behind a secondary menu, never optional |
| WN-2 | Items are typed: `validation_needed` (something unknown to confirm) or `confirmed_concern` (an evidenced negative) |
| WN-3 | A `validation_needed` item **must** be worded as a check, not a conclusion: "Notice period not stated — confirm with candidate", never "Candidate may be unavailable" |
| WN-4 | A `confirmed_concern` must cite evidence, exactly like a strength |
| WN-5 | The view never states or implies unsuitability because data is absent |
| WN-6 | "Why NOT" items never alter the score; they inform the recruiter, who may then override or adjust configuration |

**Wording standard (enforced in review and by prompt design):**

| ❌ Prohibited | ✅ Required |
|---|---|
| "Candidate lacks German language skills" (when simply not stated) | "German language: not stated in profile — confirm with candidate" |
| "Not a fit for regulated industries" | "No regulated-industry experience found in profile — validate if this is required" |
| "Likely too junior" | "Seniority inferred from title progression; not explicitly stated — verify in screening" |

## 7. Confidence communication

Two distinct confidence figures exist and must never be conflated:

| Figure | Source | Meaning | Where shown |
|---|---|---|---|
| `confidence_score` / `confidence_level` | Platform-computed ([03](03-scoring-and-weighting-engine-spec.md) §5) | How much the *score* can be trusted given data completeness, parse quality, evidence directness, and source consistency | Beside every score |
| `model_confidence` | Model-stated | How certain the *model* was in its own assessment | Inside the analysis detail, labelled as the model's own view |

`SPEC-EXPL-006` — When `confidence_level = low`, the UI must state the contributing reasons in plain language (incomplete CV, missing dates, ambiguous JD requirements, OCR quality, conflicting merged sources) rather than showing a bare "Low" label.

## 8. Candidate summary and interview preparation

| # | Requirement |
|---|---|
| SUM-1 | The one-page summary contains: overview, key strengths, relevant experience, JD fit, key gaps, risks/concerns, recommendation |
| SUM-2 | The summary is generated from stored analysis data and must not introduce new claims (§4) |
| SUM-3 | The recruiter may edit or annotate the summary before sharing; the edited version is stored separately from the generated one, with both retained |
| SUM-4 | Suggested interview questions (P1) must each trace to a specific gap, inference, or unconfirmed claim — generic boilerplate questions are a defect |
| SUM-5 | An exported summary carries the score, confidence, coverage, provenance labels, and the configuration version used |
| SUM-6 | For a recipient without identity permission, the export is keyed by `candidate_id` and contains no identity fields ([06](06-privacy-anonymization-engine-spec.md) §8) |

## 9. Batch-level explanation

The batch summary report ([08](08-analytics-and-reporting-spec.md)) aggregates candidate analyses and is bound by the same rules:

| # | Rule |
|---|---|
| BS-1 | Band distribution counts must reconcile exactly to the candidate list |
| BS-2 | "Common strengths" and "common gaps" are computed from criterion match states across the batch, not generated as free prose |
| BS-3 | Candidates in `privacy_blocked`, `parse_failed`, or `ai_failed` are reported in their own bucket, never folded into a band or omitted from the total |

## 10. Feedback on explanation quality

| # | Requirement |
|---|---|
| FB-1 | A user can flag an explanation or evidence item as inaccurate or unhelpful, with an optional comment |
| FB-2 | Flags enter a review queue with the stored analysis, prompt version, and model ID attached |
| FB-3 | Flags never modify the stored analysis or score automatically |
| FB-4 | Flag rate by prompt version and model is a tracked quality metric ([12](12-success-metrics-and-kpis-spec.md)) |
| FB-5 | Recruiter decisions may inform re-ranking suggestions within a requisition, but must never silently retrain, auto-shortlist, or auto-reject |

## 11. Fairness constraints on explanation content

| # | Requirement |
|---|---|
| FR-1 | No explanation, strength, gap, "Why NOT" item, summary, or interview question may reference a protected or prohibited attribute ([03](03-scoring-and-weighting-engine-spec.md) §11) |
| FR-2 | Output is screened for prohibited-attribute references before storage; a violation is redacted and raised as a quality incident |
| FR-3 | The platform must support an audit answering: "for this requisition, did score outcomes correlate with any recorded protected characteristic?" — using identity data held outside the scoring path and accessible only to authorized reviewers |
| FR-4 | Two candidates with identical professional evidence must receive identical scores and materially equivalent explanations regardless of identity data (regression-tested via paired synthetic profiles) |

## 12. QA checklist

| # | Test |
|---|---|
| Q-1 | Every stored `ai_analysis` passes schema, PII, and grounding validation |
| Q-2 | Every evidence quote resolves against the `ai_cv` it was generated from |
| Q-3 | No API response contains a score field without a breakdown reference |
| Q-4 | Provenance labels survive PDF, Excel, and CSV export |
| Q-5 | Every `validation_needed` item is phrased as a check (reviewed by wording lint + human review of a sample) |
| Q-6 | Paired synthetic candidates differing only in identity attributes score identically |
| Q-7 | A generated summary containing a claim absent from the breakdown is caught by the contradiction check |
