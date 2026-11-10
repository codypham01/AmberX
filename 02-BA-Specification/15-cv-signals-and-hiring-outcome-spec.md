# 15 — CV Signals & Hiring Outcome Spec

## 1. Purpose

Answers the CV-side counterpart of [14](14-talent-supply-and-jd-effectiveness-spec.md) §8, using the organization's own screening and outcome history:

| # | Question | Section |
|---|---|---|
| Q1 | Which **ways of writing a CV** are associated with candidates who reach interview, offer, and acceptance, for a job category? | §5 Signal lift |
| Q2 | Which are associated with candidates who do **not** get an offer? | §5 Signal lift (negative lift) |
| Q3 | Is the difference explained by **qualifications** (already in the score), or is it the **presentation** of the CV that people are reacting to? | §6 Score-adjusted lift |
| Q4 | Are recruiters or hiring managers reacting to signals that should not matter, such as gaps, photos, or employer brand? | §7 Presentation-bias check |

Traces to requirements FR-023 and FR-024 ([`01-User-Requirements`](../01-User-Requirements/TA_Candidate_Scoring_Analytics_Tool_Requirements.md) §74–75). External research is summarized in [`05-Product-Strategy/04-cv-signals-and-offer-reference.md`](../05-Product-Strategy/04-cv-signals-and-offer-reference.md) (VI) and [`04-cv-signals-and-offer-reference_EN.md`](../05-Product-Strategy/04-cv-signals-and-offer-reference_EN.md) (EN).

## 2. Boundary and the core caution

`SPEC-CVS-001`: every figure in this spec is computed only from the organization's own records: `ai_cv`, `candidate.professional_profile`, `ai_analysis`, `match_score`, `score_breakdown_item`, `pipeline_event`, and `privacy_processing_record` (categories detected, never values). No external CV corpus, no scraping, and no cross-tenant pooling. This is the same boundary as [14](14-talent-supply-and-jd-effectiveness-spec.md) §2.

An offer is a human decision made after interviews, and a well-written CV usually belongs to a well-qualified candidate. A raw "CVs with X got more offers" figure therefore mostly measures qualification, not writing. This spec always shows two numbers side by side:

| Figure | Meaning | Who should act on it |
|---|---|---|
| **Raw lift** (§5) | Outcome rate with the signal ÷ outcome rate without | Context only; never shown alone |
| **Score-adjusted lift** (§6) | The same comparison **within the same score band** | If it is large for a **content** signal, the scoring configuration may be missing something. If it is large for a **presentation** or **proxy** signal, people may be reacting to style rather than substance (§7) |

`SPEC-CVS-002`: no view in this spec may show raw lift without score-adjusted lift and the sample size next to it.

## 3. Signal groups

Signals are computed **deterministically** from data AmberX already holds after analysis. No extra Claude call is made (`SPEC-CVS-003`), so the feature adds no AI cost.

| Group | Purpose | May appear as advice to recruiters? |
|---|---|---|
| **Content**: what evidence the CV states | Tells whether stated evidence relates to outcomes | Yes |
| **Presentation**: how the CV is laid out and written | Tells whether people react to form | Only with the §7 warning |
| **Proxy**: features that can stand in for a protected characteristic | Fairness audit only | **Never** as advice; shown only in the §7 panel to admins / TA managers |

### 3.1 Signal catalogue — `cv_signal_snapshot.signals`

| Signal | Group | Definition | Source |
|---|---|---|---|
| `evidence_coverage_pct` | Content | As defined in [03](03-scoring-and-weighting-engine-spec.md) §6 | `match_score` |
| `explicit_criteria_share` | Content | Share of criteria with `cv_explicit` evidence (not inferred, not unknown) | `score_breakdown_item` |
| `quantified_achievement_count` | Content | Statements with a number tied to a result ("reduced downtime 18%", "managed 40 sites") in career history | `ai_analysis` evidence quotes, deterministic regex on `ai_cv` |
| `title_match` | Content | Most recent title matches the requisition's title or job category (normalized) | profile × requisition |
| `jd_skill_overlap_pct` | Content | Share of the JD's required skills stated explicitly in the CV | `jd_document.attributes` × profile |
| `skill_in_context_share` | Content | Share of listed skills that also appear inside a role or project description, not only in a skills list | `ai_cv` |
| `recency_years` | Content | Years since the most relevant role ended (0 = current) | `career_history` |
| `certification_explicit` | Content | Required certifications stated with issuer or year | profile |
| `has_summary` | Presentation | A professional summary section exists | parser |
| `length_bucket` | Presentation | `≤1 page`, `2 pages`, `3–4 pages`, `5+ pages` (word-count based) | parser |
| `structure_score` | Presentation | Standard sections detected (experience, education, skills) with dated entries | parser |
| `parse_quality` | Presentation | Parse confidence; scanned/image CVs score lower | `raw_candidate.parse_confidence` |
| `cv_language_matches_jd` | Presentation | CV language equals JD language | parser |
| `date_consistency` | Presentation | No overlapping or impossible dates | parser |
| `spelling_error_density` | Presentation | **P2 only**, opt-in, English only at first: Vietnamese spellcheck is not reliable enough to be shown | P2 |
| `employment_gap_months` | **Proxy** | Longest gap > 6 months (caregiving, illness, military service) | `employment_gaps[]` |
| `gap_explained` | **Proxy** | The gap carries an explanation in the CV | `ai_cv` |
| `photo_present` | **Proxy** | A photograph was detected and removed by the Privacy Gate | `privacy_processing_record` category counts |
| `employer_brand_tier` | **Proxy** | Previous employer appears in an organization-maintained "well-known employer" list | org list × `previous_companies` |
| `institution_tier` | **Proxy** | Same, for education institutions | org list × `education` |

Never computed, under any configuration (`SPEC-CVS-004`): name, gender, age or date of birth, marital status, ethnicity, religion, health, place of origin, or any value from the identity store. These are already redacted ([06](06-privacy-anonymization-engine-spec.md) §3); this spec does not reintroduce them as signals.

## 4. Data requirements

### 4.1 `cv_signal_snapshot`

One row per `match_score` (candidate × requisition × `criteria_version`), written when the score is computed, so signals are captured from P0 even though the report ships in P1.

| Field | Type | Notes |
|---|---|---|
| `cv_signal_snapshot_id` | string (PK) | |
| `organization_id`, `candidate_id`, `requisition_id`, `match_score_id` | FK | |
| `signal_extractor_version` | string | A changed extractor recomputes explicitly, never silently |
| `signals` | object | §3.1 keys; proxy signals stored in a separate `proxy_signals` object |
| `proxy_signals` | object | Readable only by the fairness view role (`admin` at P0) |
| `computed_at` | timestamp | |

### 4.2 Outcomes used

From `pipeline_event` (append-only). The furthest stage reached per candidate × requisition:

| Outcome | Rate definition |
|---|---|
| Interview rate | `interviewed ÷ screened` |
| Offer rate | `offered ÷ interviewed` (stage-conditional, so screening differences do not leak in) |
| Offer from screened | `offered ÷ screened`, shown as context |
| Acceptance | `accepted ÷ offered` |

A requisition still open with candidates in progress is excluded until closed or 60 days without movement (`SPEC-CVS-005`), so unfinished pipelines are not read as "no offer".

## 5. Signal lift (Q1, Q2)

For one job category and period:

```
rate(signal = yes) vs rate(signal = no)   → raw lift = rate_yes / rate_no
Wilson 95% interval for each rate; lift shown only when both groups meet the minimums
```

Minimums (`SPEC-CVS-006`, configurable upward only): **≥ 30 candidates** in each group, and **≥ 10 positive outcomes** (offers for the offer rate). Below that the cell reads "Chưa đủ dữ liệu / Insufficient data". Offers are rare. At single-user volume (~300 CVs/month), offer-rate views typically need 6–12 months of history per category. The UI says so instead of showing noise.

Illustrative output (numbers are **examples of the format**, not data):

| Signal (content) | Offer rate with | Without | Raw lift | Score-adjusted lift | n |
|---|---|---|---|---|---|
| ≥ 3 quantified achievements | 31% | 14% | 2.2× | 1.3× | 64 / 112 |
| Skills shown in project context | 27% | 15% | 1.8× | 1.1× | 80 / 96 |
| Title matches the job | 26% | 17% | 1.5× | 1.0× | 70 / 106 |

How to read it: most of the raw difference disappears inside score bands, meaning the score already captures it. The remaining 1.3× for quantified achievements suggests interviewers value measured results beyond the configured criteria. That is a candidate for a recruiter decision (§8), not an automatic change.

## 6. Score-adjusted lift (Q3)

```
For each score band b (excellent / strong / good / moderate / low):
  lift_b = rate(yes, b) / rate(no, b)
score_adjusted_lift = Σ_b w_b · lift_b / Σ_b w_b,   w_b = min(n_yes,b , n_no,b)
```

A band contributes only when both of its groups have ≥ 10 candidates. The panel shows the bands used.

| Result | Group | Message to the user |
|---|---|---|
| ≥ 1.25× or ≤ 0.8× | Content | "Signal relates to offers beyond the current score. Review whether a criterion is missing or under-weighted." |
| ≥ 1.25× or ≤ 0.8× | Presentation | "People may be reacting to how the CV is written, not to what it says. Check that interview decisions are based on criteria." |
| ≥ 1.25× or ≤ 0.8× | Proxy | Routed to §7 only |
| Otherwise | Any | "No difference beyond the score" |

## 7. Presentation-bias check (Q4)

A fairness view for `admin` / TA manager that runs the §6 computation for **presentation and proxy** signals at each human stage (shortlist → interview → offer).

| # | Rule |
|---|---|
| PB-1 | A proxy signal with score-adjusted lift ≤ 0.8× at a human stage is a **fairness finding**, handled at the severity defined in [12](12-success-metrics-and-kpis-spec.md) §4 ("Fairness audit findings"), and recorded as `cv_signal_fairness_flagged` |
| PB-2 | Findings describe stages and signals, never individual candidates or individual recruiters (P0 is single-user; at P1.5 the recruiter dimension needs the same k=5 rule) |
| PB-3 | Example finding: "At equal score, candidates with an employment gap > 6 months reached offer 0.6× as often. Gaps often reflect caregiving or illness. Check interview criteria." |
| PB-4 | The platform never suggests penalizing or rewarding a proxy signal |

## 8. What the user can do with the result

| Action | Allowed? |
|---|---|
| Add or re-weight a criterion manually (e.g. "measured outcomes in asset-management projects") | Yes, through the normal configuration flow ([03](03-scoring-and-weighting-engine-spec.md)), versioned and audited |
| Have signals change scores automatically | **No**, `SPEC-CVS-007` |
| A per-candidate "CV quality score" on the candidate screen | **No**, `SPEC-CVS-008`: it would be a shadow score outside the explainability chain. The candidate screen keeps showing evidence coverage and Why / Why NOT as today |
| Send CV-writing feedback to candidates | Out of scope. The platform sends nothing outward ([00](00-product-vision-and-scope.md) §4). The recruiter may use the general guidance in the strategy reference |
| Export the lift table | Yes, aggregated, with sample sizes and suppression applied |

## 9. Privacy and fairness guardrails

| # | Rule |
|---|---|
| CVS-PRIV-1 | Signals are derived from `ai_cv` and stored analysis only; nothing from the identity store (C1) |
| CVS-PRIV-2 | `proxy_signals` are readable only by the fairness view; excluded from exports other than the fairness report |
| CVS-PRIV-3 | Minimum group sizes (§5) and k = 5 cell suppression ([08](08-analytics-and-reporting-spec.md) `SPEC-ANLY-004`) apply everywhere |
| CVS-PRIV-4 | Signals never feed scores, ranking, or tie-breaks (`SPEC-CVS-007`) |
| CVS-PRIV-5 | `photo_present` comes from a category count. The image is never stored for this purpose and never analyzed |
| CVS-PRIV-6 | Erasing a candidate erases their `cv_signal_snapshot`; already published aggregates keep counts only |
| CVS-PRIV-7 | All results are labelled associations, not causes. Wording such as "CV kiểu X sẽ được offer" / "CVs like X will get offers" is prohibited in UI copy |

## 10. Phasing

| Part | Phase | Why |
|---|---|---|
| `cv_signal_snapshot` written at scoring time | **P0** | Cheap, deterministic; history cannot be reconstructed later if extractor inputs change |
| Content and presentation lift with score adjustment (§5–§6) | **P1** | Needs outcomes (`pipeline_event` reaching offer) |
| Presentation-bias check (§7) | **P1** | Same data; ships together with §6 |
| `spelling_error_density`, multi-variable models | **P2** | Reliability and sample size |

## 11. Testable invariants

| # | Invariant |
|---|---|
| CVS-T1 | Changing any signal value never changes `overall_score`, band, or rank for any candidate |
| CVS-T2 | No raw-lift cell renders without its score-adjusted lift and n |
| CVS-T3 | A cell below the §5 minimums renders "insufficient data", never a number |
| CVS-T4 | `proxy_signals` are unreadable by the `amberx_app` role outside the fairness view |
| CVS-T5 | Two synthetic candidates identical except for a proxy signal receive identical scores (extends the paired-profile test, [12](12-success-metrics-and-kpis-spec.md) §4) |
| CVS-T6 | Recomputing signals with the same `signal_extractor_version` on the same inputs yields identical values |
| CVS-T7 | Open pipelines inside the §4.2 window are excluded from offer-rate denominators |
