# 05 — Product Strategy

**Product:** TA Candidate Scoring & Analytics Tool (AmberX)
**Purpose:** Decision log for the *business/product* questions that sit above the BA specification — why this product, why this scope, why not the alternatives. Written as they were decided, not re-derived from the specs each time.
**Audience:** Founder / product owner (primary author of these decisions), anyone picking up the project later and needing to know *why* a boundary exists, not just what it is.
**Status:** Living document — append new decisions as sections; do not delete superseded ones, mark them superseded instead.

---

## What this folder is, and isn't

[`01-User-Requirements`](../01-User-Requirements), [`02-BA-Specification`](../02-BA-Specification), [`03-Workflows`](../03-Workflows), and [`04-User-Guide`](../04-User-Guide) describe **what the product is and how it behaves**. This folder describes **why it is scoped the way it is** — the market/competitive/legal/cost reasoning behind the boundaries those documents take as given. It is not a requirements document and carries no `FR-`/`SPEC-` IDs; it is a rationale record.

## Files

| # | File | Covers |
|---|---|---|
| 00 | [00-strategic-direction-decision-log.md](00-strategic-direction-decision-log.md) | Product-direction decisions: why AmberX's scope (over a sourcing-driven alternative), the Claude API cost/architecture model, the recommended first build, single-user P0 (§8), why talent-supply analytics are not sourcing (§9), and why CV signals never feed scores (§10) |
| 01 | [01-own-data-asset-and-vector-search.md](01-own-data-asset-and-vector-search.md) | How to build a proprietary, growing candidate database that does **not** depend on Claude for reuse — one-time extraction, then deterministic scoring / SQL filters / vector search; the tenant-isolation legal boundary that must be decided before P2 |
| 02 | [02-infrastructure-cost-and-database-choice.md](02-infrastructure-cost-and-database-choice.md) | Database hosting cost at each stage (free tier → paid), and why it's a predictable fixed cost unlike the variable Claude API spend |
| 03 | [03-talent-supply-and-jd-market-reference.md](03-talent-supply-and-jd-market-reference.md) | External reference for talent supply by city/region, easy- vs hard-to-fill job signals for 2026, the July 2025 province merger, and evidence on how JD wording affects applicant volume — every figure sourced and graded; why this is not sourcing is in `00` §9 |
| 04 | [04-cv-signals-and-offer-reference.md](04-cv-signals-and-offer-reference.md) | External research on which ways of writing a CV go with interviews and offers (spelling errors, layout, quantified results, gaps), which factors are reader bias (name, photo, gaps, employer / school brand), and how AmberX's evidence-based scoring reads a CV; why it is never used for scoring is in `00` §10 |

**Languages:** every file exists in Vietnamese (`NN-name.md`) and English (`NN-name_EN.md`) with the same content: [00 EN](00-strategic-direction-decision-log_EN.md) · [01 EN](01-own-data-asset-and-vector-search_EN.md) · [02 EN](02-infrastructure-cost-and-database-choice_EN.md) · [03 EN](03-talent-supply-and-jd-market-reference_EN.md) · [04 EN](04-cv-signals-and-offer-reference_EN.md). When one changes, the other changes in the same pass.

The detailed, scored database reference that `02` summarises — 16 options, verified pricing, Postgres build guide, object storage, legal constraints (VI + EN) — lives in [`06-Database-Reference`](../06-Database-Reference/README.md).

## Reading order

Read this **before** `02-BA-Specification` if the question is "why does the spec exclude X" rather than "what does the spec say about X". The BA specification enforces these decisions as concrete rules (e.g. the permanent exclusion of external sourcing in [`02-BA-Specification/00-product-vision-and-scope.md` §4.2](../02-BA-Specification/00-product-vision-and-scope.md)); this folder is where that exclusion is argued, not just stated.
