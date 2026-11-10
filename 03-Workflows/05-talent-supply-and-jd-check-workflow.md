# Workflow 5 — Talent Supply & JD Check

**Goal:** Before posting a job, show the recruiter whether the JD is written in a way that attracts qualified candidates and stays lawful, and what supply to expect. While the job is open and afterwards, show where candidates come from, how hard the role is to fill, and whether supply is rising or falling.

**Claude involvement: none by default, optional and narrow.** Every check and every number is computed by deterministic platform code. Claude may be asked for an optional wording suggestion on a JD (§3, step 6), and only after the JD has passed a PII scan. Claude never sees candidate data in this workflow.

**Entry condition:** a requisition with a JD exists ([Workflow 1](01-upload-and-anonymization-workflow.md) §2). Part B needs scored candidates ([Workflow 3](03-scoring-workflow.md)) and recorded outcomes ([Workflow 4](04-timeframe-reporting-workflow.md) §2).

**Spec references:** [14 Talent supply & JD effectiveness](../02-BA-Specification/14-talent-supply-and-jd-effectiveness-spec.md) · [08 Analytics](../02-BA-Specification/08-analytics-and-reporting-spec.md) · [06 Privacy](../02-BA-Specification/06-privacy-anonymization-engine-spec.md) · market context: [`05-Product-Strategy/03`](../05-Product-Strategy/03-talent-supply-and-jd-market-reference.md)

> **Scope note:** Part A (JD Check) needs no history and can run from the first requisition (P0.5). Part B (supply, difficulty, trend, JD effectiveness) is **P1 — Analytics**: until enough requisitions exist, its panels say "insufficient data" instead of showing misleading figures.

---

## 1. Overview

```mermaid
flowchart LR
    subgraph A["Part A — before posting"]
      A1["👤 Upload / edit JD"] --> A2["⚙️ JD feature snapshot"]
      A2 --> A3["⚙️ JD Check JC-1…JC-7"]
      A3 --> A4["⚙️ Market context JC-8<br/>own data + external benchmark"]
      A4 --> A5["👤 Fix, justify, or accept"]
      A5 --> A6["👤 Record posted_at, channels,<br/>work mode, intake completeness"]
    end
    subgraph B["Part B — while open & after"]
      B1["⚙️ Resolve candidate locations<br/>location_reference"] --> B2["⚙️ Supply map"]
      B2 --> B3["⚙️ Hiring Difficulty Index"]
      B3 --> B4["⚙️ Supply trend"]
      B4 --> B5["⚙️ JD effectiveness<br/>within category"]
      B5 --> B6["👤 Review & decide<br/>adjust JD / channels / location"]
    end
    A6 --> B1
    B6 -. "↩️ next JD version" .-> A1
```

---

## 2. What the user must record (and why it cannot be added later)

| Field | When | Why it matters |
|---|---|---|
| `posted_at` | When the job is published | Without it, applicant flow (A14/Q14) and days-to-5-qualified cannot be measured |
| `posting_channels[]` | At posting | Separates "the JD worked" from "the channel worked" |
| `work_mode` | At JD review | Remote / hybrid strongly changes supply; feeds JC-4 |
| `intake_completeness` | At the first CV upload | If only pre-screened CVs are uploaded, volume metrics would be wrong; such requisitions are excluded from JD effectiveness |
| `intake_channel` (per batch) | At each CV upload | Where this batch of CVs came from |

These fields cannot be reconstructed reliably afterwards, which is why they ship in the P0 schema even though the analytics are P1 (spec 14 §12).

---

## 3. Part A — JD Check, step by step

| # | Actor | Step | Detail |
|---|---|---|---|
| 1 | 👤 | Upload or edit the JD | S-03 / S-04 |
| 2 | ⚙️ 🔒 | PII scan of the JD | JDs can contain a hiring manager's name or phone. Findings are shown to the recruiter; nothing is sent anywhere |
| 3 | ⚙️ | Compute `jd_feature_snapshot` | Word count, mandatory/preferred counts, required years, salary disclosed, work mode stated, exclusionary flags, seniority mismatch, config-vs-JD mismatch |
| 4 | ⚙️ | Run JC-1 … JC-7 | Rule-based checks (spec 14 §9) |
| 5 | ⚙️ | Show market context (JC-8) | Own-data supply map, HDI and trend for the same category × job location if available; external benchmarks in a separate, sourced block |
| 6 | 👤 🤖 | Optional: "suggest wording" | Only if step 2 found no PII, or the recruiter removed it. Claude receives the JD text only. The suggestion is shown side by side; the JD is never rewritten automatically |
| 7 | 👤 | Resolve findings | JC-1 (exclusionary wording) must be removed **or** acknowledged with a reason → `audit_entry: jd_check_acknowledged`. Other findings can be accepted as they are |
| 8 | 👤 | Record posting metadata | §2 |

### What the recruiter sees (example)

```text
JD Check — Senior SAP EAM Consultant (version 2)

⛔ Must fix or justify
   "Nam, dưới 35 tuổi" — có thể bị coi là phân biệt đối xử (BLLĐ 2019, Điều 8).
   [Xoá]  [Giữ, ghi lý do yêu cầu đặc thù…]

⚠ Warnings
   11 yêu cầu bắt buộc — cân nhắc chuyển bớt sang "ưu tiên".
   Cấu hình chấm điểm có luật bắt buộc "S/4HANA" nhưng JD không nêu.

ℹ Info
   Chưa nêu mức lương.

Market context — SAP EAM / Asset Management · job location: Ho Chi Minh City
   Your data (7 requisitions, 2026-05 → 2026-10): HDI 67 · Khó tuyển
     supply ↓ thin (QPR 3.3) · bar ↑ strict (mandatory failure 41%) · speed 52 days to 5 qualified
     offer acceptance: insufficient data (3 offers) — excluded, weights renormalized
     Candidates: HCMC 52% · Ha Noi 28% · Da Nang 10% · relocatable 12
     Trend: Ổn định (−6% vs previous 3 months)
   External (TopDev 2024–2025, platform data): IT developers HCMC ~59% · Ha Noi ~35% · Da Nang ~4%
```

---

## 4. Part B — Supply analytics, step by step

| # | Actor | Step | Detail |
|---|---|---|---|
| 1 | ⚙️ | Resolve candidate location | Generalized city/country from the anonymized profile → `location_reference` (aliases, legacy units after the 2025 merger). Unresolvable → `unknown`, or the location review queue if ambiguous |
| 2 | ⚙️ | Derive `location_match` | `local` / `same_region` / `same_country` / `other_country` / `unknown`, plus stated relocation willingness and remote preference (CV-explicit only) |
| 3 | ⚙️ | Supply map | Supply, qualified supply, shares, APR / QPR, relocatable supply (spec 14 §5); cells below k = 5 suppressed and rolled up |
| 4 | ⚙️ | Hiring Difficulty Index | Four components with sample sizes (§6); components without enough data are excluded and listed |
| 5 | ⚙️ | Supply trend | Intensity per requisition-month, last 3 vs previous 3 months, YoY when available (§7) |
| 6 | ⚙️ | JD effectiveness | A14 / Q14 / qualified rate per feature bucket, within the same category, only for `all_applicants` requisitions, ≥ 5 per bucket (§8) |
| 7 | 👤 | Review on S-24 Talent Supply | Filter by category, period, job location; switch location level (country → region → admin unit) |
| 8 | 👤 | Act | Examples: relax a mandatory rule that fails most candidates; add salary; widen the job location or allow remote; change channel. Each JD change becomes a new `jd_document.version`, so its effect can be measured later (↩️ Part A) |
| 9 | 👤 | Export | Same export rules as [Workflow 4](04-timeframe-reporting-workflow.md) §6: filters, sources, and suppression notes are carried into the file |

---

## 5. Guardrails (what this workflow will never do)

| # | Never |
|---|---|
| G-1 | Use supply or location analytics to change any candidate's score (spec 14 SUP-PRIV-3) |
| G-2 | Show a location cell with fewer than k candidates, or any district / street-level location |
| G-3 | Present external market numbers as if they were the organization's own data, or blend the two |
| G-4 | Suggest JD wording that targets or discourages a demographic group |
| G-5 | Crawl job boards or external profiles to "fill in" supply |
| G-6 | Infer that a candidate is willing to relocate or wants remote work when the CV does not say so |

---

## 6. Exit criteria

| Part | Done when |
|---|---|
| A | Every JC-1 finding is removed or acknowledged with a reason; posting metadata (§2) is recorded |
| B | The supply map, HDI and trend for the category render with sample sizes and source labels, or state "insufficient data" explicitly |
