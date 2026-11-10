# 02 — Scoring methodology

The scorecard reuses **AmberX's own scoring model** ([03-scoring-and-weighting-engine-spec](../../02-BA-Specification/03-scoring-and-weighting-engine-spec.md)): weighted criteria summing to 100, mandatory rules with `score_penalty` or `hard_reject`, bands at 90/80/70/60. The intent: if you trust how AmberX scores candidates, you can read this table without learning any new convention.

## 1. Eleven criteria

Each database option receives a `raw_score` from **0 to 10** per criterion.

| # | Criterion | 10 means | 0–3 means | Traces to |
|---|---|---|---|---|
| K1 | **Relational integrity & SQL** | FKs, CHECK, transactions, deferrable constraint triggers, JSONB, full ALTER TABLE | No FKs; invariants must be checked in code | R-1 |
| K2 | **Vector search** | `pgvector` or equivalent in-database, HNSW, good filtered search, broad ecosystem | None; a separate service must be bolted on | R-2 |
| K3 | **Pool-style multi-tenancy** | Row-Level Security, DB roles, pooler, strong isolation inside one shared database | No isolation mechanism at the database layer | R-4, R-12 |
| K4 | **Silo-style single-tenancy** | A dedicated database per tenant costs near zero when idle and is created automatically via API | Each silo tenant costs a full paid instance | R-12, [01 §2.1](01-tenancy-and-user-models.md#21-silo-cost-by-provider--the-deciding-factor) |
| K5 | **Security & compliance** | Encryption at rest, customer-managed keys (CMK), IAM, private networking, SOC 2/ISO | You build it all yourself | R-3, R-5, R-9 |
| K6 | **Data location** | Singapore/Vietnam regions available, control over where data sits | Only US/EU regions, or unclear | R-6 |
| K7 | **P0 cost** | A free tier you can really use: no manual pause, no expiry, enough capacity | No free tier, or a free tier that deletes your data | [00 §4](00-amberx-data-requirements.md#4-size-estimates) |
| K8 | **Cost at scale** | Predictable, reasonable unit prices, no surprise line items | Opaque units that can spike | [05-Product-Strategy/02](../../05-Product-Strategy/02-infrastructure-cost-and-database-choice.md) |
| K9 | **Operations** | Backup/PITR, upgrades, HA, monitoring all handled | You do all of it | R-9, R-11 |
| K10 | **Developer experience** | Database branching per code branch, good drivers/ORMs, local dev matches production | Thin docs, few libraries, hard to run locally | R-10 |
| K11 | **Portability (avoiding lock-in)** | Standard Postgres; `pg_dump` out and it runs elsewhere | Proprietary dialect/API; leaving means rewriting | R-12, [50](50-migration-and-exit-paths.md) |

## 2. Weights per stage

A database's score on each criterion is a property of the database. **The weights are a property of the stage** — the same way AmberX makes weights belong to the requisition, not the candidate.

| Criterion | **Profile A — P0 single-user** | **Profile B — Production multi-tenant** | Why they differ |
|---|---:|---:|---|
| K1 Relational integrity | 15 | 15 | Same — invariants don't depend on scale |
| K2 Vector search | 10 | 10 | Same |
| K3 Pool multi-tenancy | 5 | 12 | P0 has only one tenant |
| K4 Silo single-tenancy | 5 | 8 | P0 has no enterprise customers yet |
| K5 Security & compliance | 10 | 15 | Real customers, real contracts, real audits |
| K6 Data location | 5 | 10 | Customers have data-location requirements |
| K7 P0 cost | 20 | 0 | Once there is revenue, a free tier is no longer a criterion |
| K8 Cost at scale | 5 | 10 | |
| K9 Operations | 10 | 10 | |
| K10 Developer experience | 10 | 5 | P0 is when the most code is written |
| K11 Portability | 5 | 5 | |
| **Total** | **100** | **100** | |

## 3. Formula

```text
base_score   = Σ ( raw_score_i × weight_i ) / 10          raw ∈ [0,10], Σ weight = 100 → base ∈ [0,100]
final_score  = apply_mandatory_effects( base_score )       see §4
```

**Universal score:**

```text
universal = MIN( final_score_A , final_score_B )
```

`MIN` rather than an average because the question is *"which database won't need replacing on the way from P0 to production"*. A database scoring 95 at P0 but 40 in production is one you will have to abandon — an average of 67.5 hides that; `MIN` = 40 does not.

## 4. Mandatory rules

Applied after `base_score`, in the same order and manner as [03 §4.4](../../02-BA-Specification/03-scoring-and-weighting-engine-spec.md): penalties multiply, `hard_reject` is a ceiling of 59 (the top of the `low` band).

| Rule | Pass condition | `failure_action` | Applies to |
|---|---|---|---|
| **M1** — Relational integrity | Has FKs + transactions + CHECK | `hard_reject` (ceiling 59) | A and B |
| **M2** — In-database vectors | Vector search runs inside the database (not a separate service) | `score_penalty` 15% | A and B |
| **M3** — Encryption at rest | Built in, or achievable via disk encryption | `hard_reject` (ceiling 59) | A and B |
| **M4** — Database-layer isolation | RLS or an equivalent mechanism for the pool model | `score_penalty` 20% | B only (in A: `warning_only`) |

**On M4:** database-per-tenant (silo) is also a form of isolation — so Turso-style databases still score well on K4. But silo only isolates *between organisations*; authorisation *within* a multi-user organisation (a recruiter sees only their own requisitions — `AC-2`) still needs RLS or must be written entirely in code. So lacking RLS is penalised in the multi-tenant profile, not eliminated.

## 5. Bands

Identical to AmberX's candidate bands:

| Score | Band | Read as |
|---|---|---|
| ≥ 90 | `excellent` | Choose without further deliberation |
| 80–89 | `strong` | Good choice, no significant weakness |
| 70–79 | `good` | Usable, with one or two things to compensate for |
| 60–69 | `moderate` | Only with a specific reason |
| < 60 | `low` | Not a fit for AmberX at that stage |

## 6. Limits of this scoring

Stated plainly, the same way AmberX requires every score to carry a confidence figure:

| Limit | Consequence |
|---|---|
| `raw_score` is **reasoned judgment**, not a benchmark measurement | Differences under ~3 total points are not meaningful — treat them as ties |
| Prices change often | K7 and K8 can go stale within months — see the verification date |
| Scored for **AmberX**, not for every application | An application that needs neither RLS nor vectors would rank differently |
| Young vendors (Nile) are implicitly penalised on K9 and K11 for vendor risk | May be unfair if that vendor matures quickly |
| No real performance measurement | At AmberX's scale (thousands to tens of thousands of candidates) every scored database is fast enough |

To change the weights (e.g. your company mandates Azure → raise K5/K6), edit the table in §2 and recompute — the `raw_score` values in [03](03-scorecard.md) stay the same.
