# 60 — Legal compliance and data residency

> **This is not legal advice.** It summarises what public analyses (Tilleke & Gibbins, Rouse, EY…) say about the new law as of 2026-09-11, and the technical consequences for the data layer. Every decision on region, retention and cross-border transfer must be **confirmed by a lawyer** before real candidate data enters the system.

## 1. The legal basis has changed — the spec is out of date

| | What the AmberX spec cites | In force from 2026-01-01 |
|---|---|---|
| Primary instrument | Decree 13/2023/NĐ-CP | **Personal Data Protection Law No. 91/2025/QH15** (passed by the National Assembly, June 2025) |
| Implementing instrument | — | **Decree 356/2025/NĐ-CP** (issued 2025-12-31), replacing Decree 13 |
| Level | Decree | Statute — heavier penalties and obligations |

Places in the spec to update: [`00-product-vision-and-scope.md`](../../02-BA-Specification/00-product-vision-and-scope.md) (`C-6`), [`07-security-compliance-and-data-governance-spec.md` §7.1](../../02-BA-Specification/07-security-compliance-and-data-governance-spec.md), and the source requirements in `01-User-Requirements`. Many Decree 13 provisions carry over into the new law, but not all.

## 2. Points that directly affect the data layer

| Point | Per the sources | Technical consequence |
|---|---|---|
| **Recruitment data** (Article 25, per Rouse) | Collect only recruitment-relevant data; **candidate consent is required**; **data must be deleted if the person isn't hired — unless otherwise agreed** | A consent table is needed; retention must be **event-driven** (end of recruitment), not just a day count — [§4](#4-proposed-data-model-changes) |
| **Cross-border transfer** | A cross-border transfer impact assessment (CTIA/TIA) must be filed with the data protection authority within **60 days** of the first transfer; updated when things change | Every component outside Vietnam (a database in Singapore, the Claude API) is in scope — [§3](#3-consequences-for-region-choice) |
| Scope of "cross-border transfer" | Some analyses say processing Vietnamese citizens' data on systems located outside Vietnam also counts; other sources don't say | Needs a lawyer's determination; design on the cautious assumption (it counts) |
| **Penalties** | Cross-border violations: VND 3 billion up to **5% of the previous year's revenue**; illegal trading: up to 10× the illicit gain; other violations: up to VND 3 billion | Compliance costs far less than the risk |
| De-identified data | No longer personal data (Tilleke) | AmberX's `AI_CV` is **pseudonymised** (a mapping back to the real person exists) — most likely **still personal data**. Needs a lawyer, because it determines whether sending `AI_CV` to Claude is a transfer of personal data abroad |
| **5-year exemption for small businesses/start-ups** | May defer DPIA filings and appointing a data protection officer — **but not if they process sensitive data, large volumes, or provide data processing services** (Rouse) | AmberX as SaaS processing data for customers is a "data processing service" → **may not qualify for the exemption** |
| "Cloud storage of employee data" exemption | In the law (Rouse) | Candidates **are not employees** — don't assume this exemption applies |
| Mandatory data localisation | Not found in the sources read | Not required by general law — but customers (banks, government) may require it contractually |

## 3. Consequences for region choice

### 3.1 The easy-to-miss point: Claude is outside Vietnam

AmberX sends `AI_CV` to the Claude API — Anthropic's infrastructure is not in Vietnam. If `AI_CV` is still personal data (§2), then **the cross-border assessment obligation already exists wherever the database sits**.

In other words: **putting the database in Vietnam does not by itself remove the TIA obligation**. It only narrows what leaves the country. Don't pay a premium for hosting in Vietnam expecting to avoid this filing.

### 3.2 Three options

| | A — Everything in Singapore | B — Split: C1 in Vietnam, the rest in Singapore | C — Everything in Vietnam |
|---|---|---|---|
| Operational DB (C2/C3) | Neon Singapore | Neon Singapore | Vietnamese cloud / self-hosted |
| Identity store (C1) + original files | Singapore | **Vietnam** | Vietnam |
| Data leaving the country | All of it | Only pseudonymised data + `AI_CV` sent to Claude | Only `AI_CV` sent to Claude |
| TIA still needed? | Yes | Yes (narrower scope, lower risk) | Yes (because of Claude) — unless `AI_CV` is determined to be de-identified |
| Technical complexity | Lowest | Medium — two databases, no cross-database FKs ([04 §5.4](04-postgres-implementation-guide.md#54-when-to-move-the-identity-store-to-its-own-instance)) | High — operating everything in Vietnam ([13](13-self-hosted-postgres.md)) |
| Suits | P0, ordinary customers | Sensitive customers wanting lower risk | Customers who mandate it contractually |

**Recommendation:** P0 uses **A** + a TIA filing. The design already has a path to **B** (identity store in its own schema, its own connection string) without rewriting. Use **C** only when a customer's contract requires it.

### 3.3 `organization.data_region`

This field already exists in the spec (`ENV-5`: "deployment topology must be able to honor it"). Once tenancy is hybrid, it decides which database in `tenant_directory` a tenant is placed in ([01 §4.1](01-tenancy-and-user-models.md#41-tenant-routing-once-hybrid-exists)) — and which bucket that tenant's files live in ([40 §6](40-object-storage.md#6-storage-inside-vietnam)).

## 4. Proposed data model changes

The recruitment provision (§2) exposes a gap: the spec currently **has no consent entity**, and retention is purely a day count.

### 4.1 Consent table

```sql
CREATE TABLE app.candidate_consent (
  organization_id uuid NOT NULL,
  consent_id      uuid NOT NULL DEFAULT gen_random_uuid(),
  candidate_id    uuid NOT NULL,
  purpose         text NOT NULL CHECK (purpose IN ('screening', 'talent_pool')),
  requisition_id  uuid,                  -- required for 'screening'
  granted_at      timestamptz NOT NULL,
  expires_at      timestamptz,
  withdrawn_at    timestamptz,
  evidence_ref    text NOT NULL,         -- pointer to the evidence (stored form, email) — no PII
  PRIMARY KEY (organization_id, consent_id),
  FOREIGN KEY (organization_id, candidate_id) REFERENCES app.candidate (organization_id, candidate_id),
  CHECK (purpose <> 'screening' OR requisition_id IS NOT NULL)
);
```

Every grant/withdrawal also writes an `audit_entry` (no PII) — so it can still be proven after the candidate is erased.

### 4.2 Event-driven retention, not just a day count

| Situation | Proposed action (deadlines to be confirmed by a lawyer) |
|---|---|
| Requisition closed, candidate **not hired**, **no** active `talent_pool` consent | Run the erasure procedure ([04 §9.1](04-postgres-implementation-guide.md#91-daily-retention-job)) after a short, organisation-configured window |
| Not hired, **with** `talent_pool` consent | Keep until the consent's `expires_at` or until the candidate withdraws — and never beyond `retention_days_candidate` |
| Candidate withdraws consent | Erase promptly (within the legal deadline) |
| Candidate hired | Data moves to the customer's HR systems; AmberX keeps it per organisation policy |

`retention_days_candidate` (180–365 days, as discussed) becomes an **upper bound**, not the default lifetime for everyone.

**Effect on the talent pool (P2):** reusing not-hired candidates' CVs for other JDs ([`05-Product-Strategy/01`](../../05-Product-Strategy/01-own-data-asset-and-vector-search.md)) is only valid for candidates with `talent_pool` consent. The strategy document already advised "an explicit consent mechanism rather than an implicit one" — under the new law, that is mandatory.

## 5. To-do

- [ ] Lawyer to determine: is `AI_CV` (pseudonymised) still personal data?
- [ ] Lawyer to determine: does storing/processing on infrastructure in Singapore count as cross-border transfer?
- [ ] Lawyer to determine: does AmberX (SaaS processing data for customers) qualify for the 5-year exemption?
- [ ] Lawyer to confirm the deletion deadline for not-hired candidates, and what form of consent is valid
- [ ] Prepare the cross-border transfer impact assessment (Neon Singapore, R2, Anthropic) — file within 60 days of the first transfer
- [ ] Confirm data-processing terms with every provider (Neon, Cloudflare, Anthropic, KMS) — `P-2`
- [ ] Update the spec: legal basis (Law 91/2025, Decree 356/2025), consent entity, event-driven retention
- [ ] Until then: synthetic data only

## 6. Sources

- Personal Data Protection Law No. 91/2025/QH15 (English): <https://english.luatvietnam.vn/dan-su/law-on-personal-data-protection-law-no-91-2025-qh15-405135-d1.html>
- Tilleke & Gibbins — Vietnam's New Personal Data Protection Law: A Closer Look: <https://www.tilleke.com/insights/vietnams-new-personal-data-protection-law-a-closer-look/> (verified 2026-09-11)
- Rouse — Vietnam's New Personal Data Protection Law: What Businesses Need to Know: <https://rouse.com/insights/news/2025/vietnam-s-new-personal-data-protection-law-what-businesses-need-to-know> (verified 2026-09-11)
- EY Vietnam — Legal Alert July 2025: <https://www.ey.com/en_vn/technical/tax/tax-and-law-updates/legal-alert-july-2025-personal-data-protection-law>
- ITIF — Vietnam's Cross-Border Data Transfer Regulation: <https://itif.org/publications/2025/06/09/vietnam-cross-border-data-transfer-regulation/>
