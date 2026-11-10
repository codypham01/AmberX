# 14 — Talent Supply, Hiring Difficulty & JD Effectiveness Spec

## 1. Purpose

Answers four questions a recruiter asks **before and while** a requisition is open, using the organization's own accumulated screening and outcome data:

| # | Question | Section |
|---|---|---|
| Q1 | For job category X, **where** do candidates come from — which country, region, city — and where are the *qualified* ones? | §5 Supply map |
| Q2 | Which jobs are **easy or hard** to fill? | §6 Hiring Difficulty Index |
| Q3 | Is candidate supply for a job **rising, stable, or falling**? | §7 Supply trend |
| Q4 | How does the **way a JD is written** relate to how many — and how many qualified — candidates it attracts? | §8 JD effectiveness, §9 JD Check |

Traces to requirements FR-020, FR-021, FR-022 ([`01-User-Requirements`](../01-User-Requirements/TA_Candidate_Scoring_Analytics_Tool_Requirements.md) §71–73). The CV-side counterpart (which ways of writing a CV go with offers) is [15](15-cv-signals-and-hiring-outcome-spec.md). External market context is summarized in [`05-Product-Strategy/03-talent-supply-and-jd-market-reference.md`](../05-Product-Strategy/03-talent-supply-and-jd-market-reference.md).

## 2. Boundary — own data, not sourcing

`SPEC-SUP-001` — Every figure in §5–§8 is computed **only** from records the organization itself put into the platform (`raw_candidate`, `candidate.professional_profile`, `match_score`, `pipeline_event`, `requisition`, `jd_document`). The platform does not crawl job boards, scrape profiles, or buy candidate data to fill these views. This is the same boundary as [00 §4.2](00-product-vision-and-scope.md) and [`05-Product-Strategy/00` §4](../05-Product-Strategy/00-strategic-direction-decision-log.md): AmberX analyzes the candidates a recruiter *received*, it does not go and find candidates.

Consequences that must be shown to users, not hidden:

| # | Consequence | Required UI behavior |
|---|---|---|
| BD-1 | "Supply" means **supply to this organization**, shaped by its own channels, brand, and salary levels; it is not the national market | Every supply panel carries the label "Nguồn: dữ liệu tuyển dụng của tổ chức bạn" / "Source: your organization's recruiting data" |
| BD-2 | If the recruiter uploads only pre-filtered CVs, applicant volume is understated | Requisition-level setting `intake_completeness` (`all_applicants` / `pre_screened` / `unknown`); metrics that depend on volume (§8) use only `all_applicants` requisitions |
| BD-3 | External market figures exist only as manually curated, dated, sourced reference rows (§10) | Shown in a separate "Thị trường bên ngoài / External benchmark" block, **never blended** into own-data numbers |
| BD-4 | Tenant isolation | All metrics are computed within one `organization_id`. Cross-tenant pooling is prohibited ([`05-Product-Strategy/01` §5](../05-Product-Strategy/01-own-data-asset-and-vector-search.md)) |

## 3. Two location lenses

Location appears on both sides of a hire, and mixing them is the most common error in regional analytics. The platform keeps them separate and labels which one a panel uses.

| Lens | Field | Answers | Used in |
|---|---|---|---|
| **Job location** | `requisition.location_city / location_country / region` | Where are the jobs, and how do they perform? | Existing regional analytics ([08 §6](08-analytics-and-reporting-spec.md)) |
| **Candidate location** | `candidate.professional_profile.location_city / location_country` (generalized) | Where do the candidates for a job live? | §5–§7 of this spec |

Derived relationship per candidate × requisition: `location_match` ∈ `local` (same city), `same_region`, `same_country`, `other_country`, `unknown`. Plus `relocation_willingness` and `remote_preference` (§4.2) when **explicitly stated** in the CV.

## 4. Data requirements

### 4.1 Location reference taxonomy — `location_reference`

Free-text city names ("HCM", "Sài Gòn", "TP. Hồ Chí Minh", "Ho Chi Minh City") must resolve to one canonical entry, so aggregation is correct.

| Field | Type | Notes |
|---|---|---|
| `location_id` | string (PK) | |
| `country_code` | ISO 3166-1 alpha-2 | |
| `admin_unit` | string | Current first-level unit (province / centrally-governed city) |
| `city_label_vi`, `city_label_en` | string | Display names |
| `macro_region` | string | Country-specific grouping, e.g. VN: `north` / `central` / `south` |
| `market` | string | Organization-level grouping, e.g. `SEA`, `APAC` |
| `aliases[]` | array[string] | Spelling variants, unaccented forms, abbreviations |
| `legacy_units[]` | array[{name, valid_to}] | Units that were merged into this one |
| `effective_from`, `effective_to` | date \| null | |

`SPEC-SUP-002` — **Vietnam's 2025 administrative merger** (Resolution 202/2025/QH15; 63 → 34 provincial-level units from 1 July 2025, district level abolished) must be modelled through `legacy_units`. Example: Bình Dương and Bà Rịa–Vũng Tàu → Ho Chi Minh City; Quảng Nam → Da Nang. CVs written before or after the merger will keep using old names for years.

| # | Rule |
|---|---|
| LOC-1 | Analytics default to the **current** taxonomy; a toggle "as recorded" shows legacy units |
| LOC-2 | A period comparison spanning 1 July 2025 must use the same taxonomy on both sides; mixing taxonomies is a defect (a sudden HCMC "supply jump" would otherwise be an artefact of the merger) |
| LOC-3 | Unresolvable locations go to an explicit `unknown` bucket that is always shown with its count — never dropped |
| LOC-4 | Resolution is deterministic (alias table + rules), not an AI call; ambiguous strings go to `needs_review` in the location queue |
| LOC-5 | District / ward / street are never stored in `candidate.professional_profile` or the analytics store (already required by [06](06-privacy-anonymization-engine-spec.md) §5 and [08](08-analytics-and-reporting-spec.md) `SPEC-ANLY-004`) |

### 4.2 New candidate-side fields

Added to `candidate.professional_profile` ([02 §4.2](02-data-model-spec.md)). Each carries `{value, provenance, confidence}`.

| Field | Values | Rule |
|---|---|---|
| `location_id` | FK → `location_reference` | Resolved from `location_city` / `location_country` |
| `relocation_willingness` | `yes`, `no`, `conditional`, `not_stated` | **`cv_explicit` only.** Never inferred: inferring willingness to move from other signals is speculation about a person's life |
| `remote_preference` | `onsite`, `hybrid`, `remote_only`, `not_stated` | `cv_explicit` only |

### 4.3 New requisition-side fields

Added to `requisition` ([02 §3.3](02-data-model-spec.md)).

| Field | Type | Notes |
|---|---|---|
| `posted_at` | timestamp \| null | When the job was published; distinct from `opened_at`. Needed to measure applicant flow |
| `work_mode` | enum | `onsite`, `hybrid`, `remote`, `not_stated` |
| `posting_channels[]` | array[enum] | `company_site`, `job_board`, `social`, `referral`, `agency`, `internal`, `other` — recorded by the recruiter, not detected |
| `intake_completeness` | enum | `all_applicants`, `pre_screened`, `unknown` (BD-2) |
| `location_id` | FK → `location_reference` | Resolved job location |

`raw_candidate` gains `intake_channel` (same enum as `posting_channels`, plus `unknown`), set per batch by the recruiter. It is a recruiter-supplied label, never derived from the folder name (consistent with FR-002.10).

### 4.4 `jd_feature_snapshot`

One row per `jd_document.version`, computed **deterministically** when the JD version is saved. These are features of the *document*, not of any candidate.

| Feature | Definition | Default buckets for §8 |
|---|---|---|
| `word_count` | Words in extracted JD text | `<300`, `300–700`, `>700` |
| `mandatory_requirement_count` | Count of `mandatory_requirements[]` (after recruiter edit) | `≤5`, `6–8`, `≥9` |
| `preferred_requirement_count` | Count of `preferred_requirements[]` | — |
| `required_experience_years` | From attributes | `≤2`, `3–5`, `≥6` |
| `salary_disclosed` | `salary_range` present with at least one number | `yes`, `no` |
| `work_mode_stated` | `work_mode ≠ not_stated` | `yes`, `no` |
| `title_words` | Words in the job title | — |
| `language` | `vi`, `en`, `mixed` | — |
| `exclusionary_flags[]` | Lexicon matches (§9, JC-1): `age_limit`, `gender_preference`, `appearance`, `marital_status`, `place_of_origin`, `health` | `any`, `none` |
| `seniority_years_mismatch` | Required years inconsistent with stated seniority (e.g. "Junior" with ≥5 years) | `yes`, `no` |
| `config_stricter_than_jd` | Scoring `mandatory_rule[]` contains a requirement not present in the JD text | `yes`, `no` |

`SPEC-SUP-003` — Feature extraction is rule-based and versioned (`feature_extractor_version`). A changed extractor recomputes snapshots explicitly; it never silently rewrites history.

## 5. Supply map (Q1)

Scope = `job_category` (required) × period × optional filters ([08 §9](08-analytics-and-reporting-spec.md)). Grouped by candidate location at a chosen level: `country` → `macro_region` → `admin_unit`.

| Metric | Formula |
|---|---|
| Candidate supply `S` | `COUNT(DISTINCT candidate)` with `cv_received` in scope |
| Supply share | `S_location ÷ S_scope × 100` |
| Qualified supply `Q` | Candidates whose effective band ≥ `qualified_band_min` (default `good`) **and** `mandatory_status ≠ failed_hard` |
| Qualified rate | `Q ÷ screened × 100` |
| Qualified share | `Q_location ÷ Q_scope × 100` — where the *good* candidates are, which often differs from where the *many* candidates are |
| Applicants per requisition (APR) | `cv_received ÷ requisitions with posted_at in scope` |
| Qualified per requisition (QPR) | `Q ÷ requisitions` |
| Local share | Share of candidates with `location_match = local` |
| Relocatable supply | Non-local candidates with `relocation_willingness ∈ {yes, conditional}` |
| Unknown-location share | Always shown (LOC-3) |

**Reference table output (per job category) — illustrative numbers:**

```text
Job category: SAP EAM / Asset Management        Period: 2026-05 → 2026-10      Requisitions: 7
Source: your organization's recruiting data      Lens: candidate location

Location           Supply   Share   Qualified   Qual. share   Qual. rate   Relocatable
Ho Chi Minh City      58    52%        14          61%           24%           —
Ha Noi                31    28%         7          30%           23%           9
Da Nang               11    10%         2           9%           18%           3
Other (suppressed)     6     5%         —           —             —            —
Unknown                5     5%         —           —             —            —
Total                111   100%        23         100%           21%          12
```

`SPEC-SUP-004` — Cells below the minimum cell size (default k = 5, shared with [08](08-analytics-and-reporting-spec.md) `SPEC-ANLY-004`) are suppressed and rolled up to the next level (city → macro region → country → "Other"). Suppression is shown as such, never as zero.

## 6. Hiring Difficulty Index (Q2)

A transparent composite per `job_category` (optionally × job location), built from four components that are already defined elsewhere. Absolute reference points are used, so the index works even for an organization with a single category.

| Component | Definition | Normalization (0 = easy, 1 = hard) | Default weight |
|---|---|---|---|
| `d_supply` | QPR (§5) | `1 − MIN(1, QPR ÷ qpr_target)`, default `qpr_target = 8` | 0.35 |
| `d_speed` | Median **days-to-5-qualified**: days from `posted_at` until the requisition has 5 qualified candidates; requisitions that never reach 5 count as their full open duration | `MIN(1, days ÷ days_ref)`, default `days_ref = 45` | 0.25 |
| `d_bar` | Mandatory failure rate ([08 §4](08-analytics-and-reporting-spec.md)) | `rate ÷ 100` | 0.20 |
| `d_close` | Offer acceptance rate ([08 §2.2](08-analytics-and-reporting-spec.md)) | `1 − rate ÷ 100` | 0.20 |

```
HDI = ROUND( 100 × Σ(wᵢ × dᵢ) ÷ Σ(wᵢ for components with sufficient data) )
```

| HDI | Label (vi / en) |
|---|---|
| < 35 | Dễ tuyển / Easy |
| 35 – 59 | Trung bình / Moderate |
| ≥ 60 | Khó tuyển / Hard |

| # | Rule |
|---|---|
| HD-1 | A component with insufficient data (fewer than 3 requisitions, or fewer than 5 offers for `d_close`) is excluded and the remaining weights renormalized; the panel lists which components were used |
| HD-2 | HDI is never shown without its four components and their sample sizes beside it — a single number hides *why* a role is hard (thin supply vs. too strict a bar vs. offers declined) |
| HD-3 | Weights and reference points are organization-configurable; changing them is audited and re-labels history explicitly |
| HD-4 | A high `d_bar` with adequate `d_supply` is labelled "bar may be too strict" and links to the JD Check (§9) for that category |

## 7. Supply trend (Q3)

Raw volume rises whenever more jobs are posted, which says nothing about the market. The trend therefore uses **supply intensity**, with raw volume shown beside it.

| Measure | Formula |
|---|---|
| Raw supply `S_m` | `cv_received` in month m (scope as §5) |
| Active requisition-days `R_m` | Σ over requisitions of days in month m between `posted_at` and `closed_at` (or month end) |
| **Supply intensity `I_m`** | `S_m ÷ R_m × 30` — applicants per requisition-month |
| Qualified intensity `QI_m` | Same with `Q` |
| Short-term change | `Δ = (I over last 3 complete months ÷ I over previous 3 months − 1) × 100` |
| Year-over-year | Same 3 months vs. one year earlier, when available |

| Δ | Label |
|---|---|
| ≥ +15% | Tăng / Rising |
| −15% … +15% | Ổn định / Stable |
| ≤ −15% | Giảm / Falling |
| Either window < 20 CVs or < 2 requisitions | Chưa đủ dữ liệu / Insufficient data |

| # | Rule |
|---|---|
| TR-1 | Raw volume and intensity are always shown together; when they diverge (volume ↑, intensity ↓) the panel states that more postings, not more interest, drove the volume |
| TR-2 | Trend labels are computed on qualified intensity as well; "volume rising, qualified falling" is a distinct and important signal |
| TR-3 | Taxonomy consistency across the merger date (LOC-2) |
| TR-4 | Thresholds (±15%, minimum samples) are configurable; the label always shows the Δ value it was derived from |
| TR-5 | Late-arriving events restate months visibly ([08](08-analytics-and-reporting-spec.md) DQ-4) |

## 8. JD effectiveness (Q4 — measured on own history)

For each JD feature bucket (§4.4) **within the same job category**, compare against the category median (the table below uses illustrative numbers):

| Metric | Formula |
|---|---|
| `A14` | Applicants in the first 14 days after `posted_at` |
| `Q14` | Qualified candidates in the first 14 days |
| Qualified rate | `Q ÷ screened` for those requisitions |
| Lift | `median(bucket) ÷ median(category)` for A14 and Q14 |

```text
Job category: Accounting        Requisitions with intake_completeness = all_applicants: 23

Feature                          Bucket    Reqs   Median A14   Lift   Median Q14   Lift
Salary disclosed                 yes        11        64       1.31      11        1.38
                                 no         12        41       0.84       6        0.75
Mandatory requirements           ≤5          9        58       1.18      10        1.25
                                 ≥9          6        33       0.67       4        0.50
Exclusionary wording             any         —        (shown in JD Check, not ranked)
Association only — not proof of cause. Seniority, salary level, season and channel also differ between buckets.
```

| # | Rule |
|---|---|
| JE-1 | Comparisons are **within one job category** only; comparing an accounting JD's volume to an SAP architect's is meaningless |
| JE-2 | A bucket needs ≥ 5 requisitions with `intake_completeness = all_applicants`; otherwise "insufficient data" |
| JE-3 | Every table carries the association-not-causation notice and the main confounders |
| JE-4 | **Volume is not the goal.** Q14 and qualified rate are shown with equal prominence to A14, because AmberX screening cost scales with CV count ([04](04-claude-integration-spec.md) §8): a JD that doubles applicants while halving the qualified rate doubles AI cost for no gain |
| JE-5 | `exclusionary_flags` buckets are **never** presented as a lever to increase or decrease volume; they are only a compliance finding (§9 JC-1) |
| JE-6 | No recommendation may target or discourage a demographic group ("write it this way to attract more women/younger candidates" is prohibited output); advice is about job content — requirements, salary, work mode, clarity |

## 9. JD Check (pre-posting advisory)

Runs on S-03/S-04 when a JD is uploaded or edited. It needs **no history**, so it is available from the first requisition; history-backed hints (JC-8) appear once §8 has data.

| # | Check | Severity | Message pattern |
|---|---|---|---|
| JC-1 | Exclusionary wording: age limits ("dưới 30 tuổi", "under 35"), gender preference ("ưu tiên nam"), appearance ("ngoại hình ưa nhìn"), marital status, place of origin ("hộ khẩu", "quê"), health not tied to job duties | **Must fix or justify** | "Yêu cầu '…' có thể bị coi là phân biệt đối xử trong tuyển dụng (Bộ luật Lao động 2019, Điều 8). Xoá, hoặc ghi lý do đây là yêu cầu đặc thù của công việc." |
| JC-2 | More than 8 mandatory requirements | Warning | "JD có N yêu cầu bắt buộc. Danh sách bắt buộc dài thường làm giảm số ứng viên đạt chuẩn; cân nhắc chuyển một số sang 'ưu tiên'." |
| JC-3 | Salary not disclosed | Info | "Chưa nêu mức lương. Dữ liệu của bạn: JD có lương nhận nhiều hơn X% ứng viên đạt chuẩn trong 14 ngày đầu (n = …)" — the second sentence only when JE-2 is satisfied |
| JC-4 | Work mode or location not stated | Warning | "Chưa nêu hình thức làm việc / địa điểm — ứng viên ở xa không biết có thể ứng tuyển hay không." |
| JC-5 | Seniority vs. years mismatch | Warning | "Vị trí 'Junior' nhưng yêu cầu ≥5 năm kinh nghiệm." |
| JC-6 | Length outside 120–900 words | Info | Too short: unclear; too long: key requirements get lost |
| JC-7 | Scoring configuration stricter than the JD | Warning | "Cấu hình chấm điểm có luật bắt buộc 'S/4HANA' nhưng JD không nêu — ứng viên không biết yêu cầu này." |
| JC-8 | Market context | Info | Own-data supply map, HDI, and trend for the same category × job location (§5–§7), plus external benchmarks (§10), each with its source label |

| # | Rule |
|---|---|
| CK-1 | JD Check is advisory. It never blocks saving or posting; JC-1 requires an explicit acknowledgement with a reason, recorded in `audit_entry` (`event_type = jd_check_acknowledged`) |
| CK-2 | The platform never rewrites a JD automatically. An optional "suggest wording" action may call Claude **only after** the JD text has passed a PII scan (JDs can contain hiring-manager names and phone numbers) |
| CK-3 | The exclusionary lexicon is versioned, bilingual (vi/en), organization-extensible, and reviewed by Legal; a lexicon change re-runs JD Check only on draft JDs |
| CK-4 | JD Check results are stored per `jd_document.version` so the effect of a fix can later be measured (§8) |

## 10. External benchmarks — `market_benchmark`

Manually curated by an admin from published reports (see [`05-Product-Strategy/03`](../05-Product-Strategy/03-talent-supply-and-jd-market-reference.md)). Never scraped, never auto-refreshed.

| Field | Type | Notes |
|---|---|---|
| `benchmark_id` | string (PK) | |
| `metric` | string | e.g. `developer_share_by_city`, `hiring_demand_index`, `sector_demand_yoy` |
| `dimensions` | object | e.g. `{country: "VN", city: "Ho Chi Minh City", category: "IT"}` |
| `value`, `unit` | decimal / string | |
| `period` | string | e.g. `2026-Q2` |
| `source_name`, `source_url` | string | |
| `reliability` | enum | `platform_data` (job-board internal data), `survey`, `secondary` (blog/aggregator citing someone else) |
| `retrieved_at`, `curated_by` | date / FK | |

| # | Rule |
|---|---|
| MB-1 | Displayed with source, period, and reliability on every surface |
| MB-2 | A benchmark older than 12 months is shown as stale |
| MB-3 | Benchmarks are never mixed into own-data formulas (BD-3) |
| MB-4 | `secondary` rows display "unverified — check the original source" |

## 11. Privacy and fairness guardrails

| # | Rule |
|---|---|
| SUP-PRIV-1 | Only generalized location (city / admin unit / country) is used; never district, ward, street, or postal code |
| SUP-PRIV-2 | Minimum cell size and roll-up (`SPEC-SUP-004`) apply to every view and export |
| SUP-PRIV-3 | **Supply analytics never feed back into candidate scores.** Location affects a score only through an explicitly configured `location` criterion or mandatory rule ([03](03-scoring-and-weighting-engine-spec.md)) |
| SUP-PRIV-4 | Location is never used as a proxy for ethnicity, origin, or nationality. "Quê quán / nguyên quán / hộ khẩu" (place of origin) is a redacted category in [06](06-privacy-anonymization-engine-spec.md) §3 and is never a location input |
| SUP-PRIV-5 | `relocation_willingness` and `remote_preference` are `cv_explicit` only (§4.2) |
| SUP-PRIV-6 | The analytics store holds no C1 identity data ([07](07-security-compliance-and-data-governance-spec.md) §2); supply rows reference pseudonymous IDs or aggregates only |

## 12. Phasing

| Capability | Phase | Why |
|---|---|---|
| Location taxonomy + new fields (§4) | **P0** (schema only) | Cheap now, impossible to backfill reliably later: `posted_at`, `intake_completeness`, `intake_channel` cannot be reconstructed afterwards |
| JD Check JC-1 … JC-7 (§9) | **P0.5** — may ship with or right after P0 | Needs no history |
| Supply map, HDI, trend, JD effectiveness (§5–§8), JC-8 | **P1 — Analytics** | Needs accumulated screening and outcome data ([00](00-product-vision-and-scope.md) §8) |
| External benchmarks (§10) | P1 | Admin-curated |
| Statistical models for JD effectiveness (regression, controls) | P2 — Intelligence | Only once enough requisitions exist per category |

## 13. Testable invariants

| # | Invariant |
|---|---|
| SUP-T1 | Supply shares in a table sum to 100% including `unknown` and suppressed rows |
| SUP-T2 | Every displayed cell has n ≥ k or is shown as suppressed |
| SUP-T3 | The same scope with the same data reproduces identical HDI, trend labels, and lifts |
| SUP-T4 | Changing `location_reference` aliases changes groupings only, never candidate scores |
| SUP-T5 | No supply, trend, or JD-effectiveness output contains `candidate_identity` fields or district-level location |
| SUP-T6 | A period comparison across 2025-07-01 uses a single taxonomy on both sides |
| SUP-T7 | JD Check never modifies `jd_document` content |
| SUP-T8 | No generated JD advice references a protected attribute or demographic targeting |
