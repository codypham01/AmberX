# 06 — Database Reference

**Purpose:** a reference for choosing, building and evolving AmberX's data layer (database, object storage, queue, secrets) — from today's single-user build to multi-user, multi-tenant, and dedicated single-tenant deployments for large customers.
**Status:** Draft v1.0 · Prices and free-tier limits **verified on 2026-09-11** — cloud pricing changes often; always re-check the official page before deciding.
**Related:** [`05-Product-Strategy/02-infrastructure-cost-and-database-choice.md`](../../05-Product-Strategy/02-infrastructure-cost-and-database-choice.md) (strategy-level cost decision) · [`02-BA-Specification/02-data-model-spec.md`](../../02-BA-Specification/02-data-model-spec.md) (source schema) · [`02-BA-Specification/10-system-architecture-and-data-flow-spec.md`](../../02-BA-Specification/10-system-architecture-and-data-flow-spec.md) §6 (required stores)
**Vietnamese version (source of truth):** [../vi/README.md](../vi/README.md)

---

## Short answer

**The "most universal" database for single-user, multi-user, single-tenant and multi-tenant alike is PostgreSQL — not any particular vendor.**

Only Postgres gives AmberX all three of: (1) relational constraints strong enough for its invariants, (2) `pgvector` for semantic search, and (3) Row-Level Security to isolate tenants inside the database itself. And because every provider below runs the same Postgres, **the same schema** can be placed anywhere: one shared database (pool) for many small customers, or a dedicated database (silo) for customers who need isolation — moved between the two by export or replication, not by rewriting.

**Where to run that Postgres:**

| Stage | Recommendation | Why |
|---|---|---|
| **P0 — single-user (now)** | **Neon** (Singapore region) + **Cloudflare R2** | Free tier never needs a manual un-pause, 100 free projects, database branching for development — top score in both stages |
| **Multi-tenant SaaS** | Stay on Neon (paid plan); small customers share one database protected by RLS | No migration; large customers split into their own project via API |
| **Enterprise customer needing single-tenancy / data in Vietnam** | Same schema, on whichever Postgres the customer requires: AWS RDS/Aurora, Azure, a Vietnamese cloud, or self-hosted | Decided by the customer's contract and legal requirements, not by technical taste |

## Summary ranking

Scored with AmberX's own scoring model ([03-scoring-and-weighting-engine-spec](../../02-BA-Specification/03-scoring-and-weighting-engine-spec.md)): criteria × weights, mandatory rules with penalties/ceilings, bands at 90/80/70/60. **Universal score = the lower of the two stage scores** — a database is only "universal" if it is weak at neither stage. Details: [02-scoring-methodology.md](02-scoring-methodology.md), [03-scorecard.md](03-scorecard.md).

| # | Option | P0 single-user | Production multi-tenant | **Universal** | Band |
|---|---|---:|---:|---:|---|
| 1 | [Neon](10-neon.md) | 88.0 | 84.8 | **84.8** | strong |
| 2 | [Supabase](11-supabase.md) | 79.0 | 82.2 | **79.0** | good |
| 3 | [PlanetScale Postgres](14-other-managed-postgres.md#2-planetscale-postgres) | 77.0 | 82.8 | **77.0** | good |
| 4 | [AWS Aurora Serverless v2](12-aws-rds-aurora.md) | 74.0 | 83.3 | **74.0** | good |
| 4 | [Self-hosted Postgres](13-self-hosted-postgres.md) | 74.0 | 77.1 | **74.0** | good |
| 6 | [Azure PostgreSQL Flexible](14-other-managed-postgres.md#3-azure-database-for-postgresql-flexible-server) | 73.0 | 82.5 | **73.0** | good |
| 7 | [AWS RDS for PostgreSQL](12-aws-rds-aurora.md) | 71.0 | 83.0 | **71.0** | good |
| 8 | [Railway](14-other-managed-postgres.md#4-railway) | 68.0 | 69.6 | **68.0** | moderate |
| 9 | [Nile](14-other-managed-postgres.md#1-nile) | 72.5 | 67.9 | **67.9** | moderate |
| 10 | [Render](14-other-managed-postgres.md#5-render) | 63.0 | 71.8 | **63.0** | moderate |
| 11 | [Vietnamese cloud (Postgres)](14-other-managed-postgres.md#6-vietnamese-clouds-viettel-idc-vng-cloud-fpt-cloud) | 62.0 | 73.3 | **62.0** | moderate |
| 12 | [TiDB Cloud](20-non-postgres-alternatives.md#4-tidb-cloud-starter) | 68.0 | 50.3 | **50.3** | low |
| 13 | [MongoDB Atlas](20-non-postgres-alternatives.md#5-mongodb-atlas) | 59.0 | 48.5 | **48.5** | low |
| 14 | [Turso (libSQL)](20-non-postgres-alternatives.md#1-turso-libsql) | 67.5 | 47.8 | **47.8** | low |
| 15 | [Embedded SQLite](20-non-postgres-alternatives.md#3-embedded-sqlite-file-in-the-package) | 59.5 | 38.2 | **38.2** | low |
| 16 | [Cloudflare D1](20-non-postgres-alternatives.md#2-cloudflare-d1) | 49.3 | 34.2 | **34.2** | low |

**How to read this correctly:** in the Production column, the top seven Postgres options sit within about 3 points of each other (82–85) — that gap is inside the error margin of judgment-based scoring. In production, *any Postgres provider works*; what decides is the specific customer requirement (which cloud they use, where data must live, which certifications they need). The real gaps are at **P0** (cost, pausing, developer convenience) and between **Postgres and everything else** (no RLS → penalised for multi-tenancy).

## Folder layout

| File | Contents |
|---|---|
| [00-amberx-data-requirements.md](00-amberx-data-requirements.md) | What AmberX actually needs from its data layer — traced to the spec, with size estimates |
| [01-tenancy-and-user-models.md](01-tenancy-and-user-models.md) | The single/multi-user × single/multi-tenant matrix; pool / silo / hybrid; moving tenants |
| [02-scoring-methodology.md](02-scoring-methodology.md) | Criteria, per-stage weights, mandatory rules, formula |
| [03-scorecard.md](03-scorecard.md) | Per-criterion scores with the reasoning behind them |
| [04-postgres-implementation-guide.md](04-postgres-implementation-guide.md) | Build guide for **any** Postgres: schema, RLS, identity store, encryption, audit, pgvector, retention |
| [10-neon.md](10-neon.md) | Neon — P0 recommendation, connection details, roadmap |
| [11-supabase.md](11-supabase.md) | Supabase — the all-in-one alternative |
| [12-aws-rds-aurora.md](12-aws-rds-aurora.md) | AWS RDS / Aurora — for enterprise customers on AWS |
| [13-self-hosted-postgres.md](13-self-hosted-postgres.md) | Self-hosting (VPS, Oracle Free Tier, servers in Vietnam) |
| [14-other-managed-postgres.md](14-other-managed-postgres.md) | Nile, PlanetScale, Azure, Railway, Render, Vietnamese clouds, Google Cloud |
| [20-non-postgres-alternatives.md](20-non-postgres-alternatives.md) | Turso, D1, SQLite, TiDB, MongoDB, Firestore — why they rank low and when to reconsider |
| [30-vector-search-options.md](30-vector-search-options.md) | pgvector vs a dedicated vector DB; choosing an embedding model without breaking the Privacy Gate |
| [40-object-storage.md](40-object-storage.md) | Where original CV/JD files live: R2, Supabase Storage, S3, B2, self-hosted |
| [41-queue-cache-and-secrets.md](41-queue-cache-and-secrets.md) | The remaining stores in the architecture: job queue, cache, KMS/secrets |
| [50-migration-and-exit-paths.md](50-migration-and-exit-paths.md) | Moving between providers, splitting/merging tenants, avoiding lock-in |
| [60-compliance-and-data-residency.md](60-compliance-and-data-residency.md) | Vietnam's 2025 Personal Data Protection Law and what it means for region choice |

**Reading paths:**
- *Need a quick decision:* README → [03](03-scorecard.md) → [10](10-neon.md)
- *About to code the data layer:* [00](00-amberx-data-requirements.md) → [01](01-tenancy-and-user-models.md) → [04](04-postgres-implementation-guide.md) → [10](10-neon.md) → [40](40-object-storage.md) → [41](41-queue-cache-and-secrets.md)
- *An enterprise customer has specific requirements:* [01](01-tenancy-and-user-models.md) → [60](60-compliance-and-data-residency.md) → [12](12-aws-rds-aurora.md) / [13](13-self-hosted-postgres.md) / [14](14-other-managed-postgres.md) → [50](50-migration-and-exit-paths.md)

## What this research corrected from earlier advice

Recorded explicitly so nobody relies on outdated statements from earlier discussions:

| Previously stated | Actually true (2026-09-11) | Consequence |
|---|---|---|
| "SQLite options (Turso, D1) have no pgvector equivalent" | **Turso has native vector search** (DiskANN, cosine/L2). D1 does not; it needs Vectorize alongside | The right reason SQLite ranks low is **no RLS / no roles** — even more important once multi-tenancy is in scope. See [20](20-non-postgres-alternatives.md) |
| "Oracle Always Free: 4 ARM cores, 24 GB RAM, free forever by contract" | Oracle **cut it to 2 OCPU / 12 GB** in 2026, with inconsistent enforcement and almost no notice | "Free forever" is a provider policy that can change unilaterally, not a commitment. See [13](13-self-hosted-postgres.md) |
| "Self-host object storage with MinIO" | **MinIO Community Edition was archived** (April 2026) — no more security patches | Use Garage or SeaweedFS. See [40](40-object-storage.md) |
| "Partition by month and DROP PARTITION on expiry — do it now" | Only works when every row in a partition expires together. Not true for multi-tenant pools with per-organisation retention. At P0 scale, `DELETE` + autovacuum is enough | Partitioning belongs to when tables are large, not to P0. See [04 §9](04-postgres-implementation-guide.md#9-retention-and-deletion) |
| The spec cites "Decree 13/2023/NĐ-CP" | Replaced by **Personal Data Protection Law No. 91/2025/QH15** + **Decree 356/2025/NĐ-CP**, effective 2026-01-01 | The whole spec set needs its legal basis updated. See [60](60-compliance-and-data-residency.md) |
| "180–365-day retention, delete on expiry" is enough | The new law has a recruitment-specific provision (per Rouse): candidate consent is required, and **not-hired candidates' data must be deleted unless otherwise agreed** | Retention must be event-driven (end of recruitment) + a consent table; 180–365 days is only an upper bound. The talent pool (P2) needs its own consent. See [60 §4](60-compliance-and-data-residency.md#4-proposed-data-model-changes) |

## Conventions

| Convention | Meaning |
|---|---|
| "Verified 2026-09-11" | Read from the official page or a public source on that date |
| "Reference only" | Figure from a secondary source or general knowledge, **not** verified in this round — check before relying on it |
| P0 / P1 / P1.5 / P2 | Stages in [`00-product-vision-and-scope.md` §8](../../02-BA-Specification/00-product-vision-and-scope.md) |
| C1–C6 | Data classes in [`07-security-compliance-and-data-governance-spec.md` §2](../../02-BA-Specification/07-security-compliance-and-data-governance-spec.md) (C1 = candidate identity) |

## Keeping this current

Re-check prices and free tiers **every 6 months** and **before any decision that costs money**. When updating: change the price in the provider's file, update the verification date, and if a score changes, update both [03-scorecard.md](03-scorecard.md) and the summary table above — the two must always match, in both language versions.
