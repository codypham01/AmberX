# 03 — Detailed scorecard

Method: [02-scoring-methodology.md](02-scoring-methodology.md). `raw_score` 0–10 per criterion; weights per profile A (P0 single-user) and B (production multi-tenant). Prices used for K7/K8 verified on **2026-09-11**.

## 1. Raw scores

| Option | K1 Relational | K2 Vector | K3 Pool | K4 Silo | K5 Security | K6 Location | K7 P0 cost | K8 Scale cost | K9 Ops | K10 DX | K11 Portability |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Neon** | 10 | 9 | 9 | 10 | 7 | 7 | 9 | 7 | 8 | 10 | 9 |
| **Supabase** | 10 | 9 | 10 | 4 | 8 | 7 | 6 | 8 | 8 | 9 | 7 |
| **PlanetScale Postgres** | 10 | 9 | 9 | 5 | 8 | 7 | 5 | 8 | 9 | 7 | 9 |
| **AWS Aurora Serverless v2** | 10 | 9 | 9 | 5 | 10 | 8 | 4 | 6 | 9 | 5 | 8 |
| **Self-hosted Postgres** | 10 | 10 | 9 | 6 | 5 | 10 | 7 | 9 | 2 | 6 | 10 |
| **Azure PG Flexible** | 10 | 9 | 9 | 4 | 9 | 8 | 4 | 8 | 8 | 5 | 9 |
| **AWS RDS PostgreSQL** | 10 | 9 | 9 | 4 | 10 | 8 | 3 | 8 | 7 | 5 | 9 |
| **Railway** | 10 | 8 | 8 | 5 | 5 | 6 | 5 | 6 | 5 | 8 | 9 |
| **Nile** | 8 | 8 | 10 | 8 | 5 | 4 | 9 | 5 | 7 | 6 | 6 |
| **Render** | 10 | 8 | 8 | 4 | 6 | 6 | 2 | 7 | 6 | 7 | 9 |
| **Vietnamese cloud (Postgres)** | 10 | 7 | 9 | 5 | 6 | 10 | 3 | 7 | 4 | 4 | 9 |
| **TiDB Cloud** | 7 | 7 | 3 | 6 | 7 | 7 | 8 | 6 | 8 | 6 | 5 |
| **MongoDB Atlas** | 3 | 8 | 4 | 6 | 8 | 7 | 7 | 6 | 8 | 7 | 4 |
| **Turso (libSQL)** | 6 | 7 | 3 | 9 | 5 | 5 | 9 | 8 | 7 | 7 | 4 |
| **Embedded SQLite** | 6 | 5 | 1 | 5 | 3 | 9 | 10 | 7 | 2 | 7 | 5 |
| **Cloudflare D1** | 5 | 4 | 2 | 8 | 5 | 4 | 9 | 8 | 7 | 4 | 3 |

## 2. Results after weights and mandatory rules

| # | Option | Base A | Mandatory (A) | **Final A** | Base B | Mandatory (B) | **Final B** | **Universal** | Band |
|---|---|---:|---|---:|---:|---|---:|---:|---|
| 1 | Neon | 88.0 | — | **88.0** | 84.8 | — | **84.8** | **84.8** | strong |
| 2 | Supabase | 79.0 | — | **79.0** | 82.2 | — | **82.2** | **79.0** | good |
| 3 | PlanetScale Postgres | 77.0 | — | **77.0** | 82.8 | — | **82.8** | **77.0** | good |
| 4 | AWS Aurora Serverless v2 | 74.0 | — | **74.0** | 83.3 | — | **83.3** | **74.0** | good |
| 4 | Self-hosted Postgres | 74.0 | — | **74.0** | 77.1 | — | **77.1** | **74.0** | good |
| 6 | Azure PG Flexible | 73.0 | — | **73.0** | 82.5 | — | **82.5** | **73.0** | good |
| 7 | AWS RDS PostgreSQL | 71.0 | — | **71.0** | 83.0 | — | **83.0** | **71.0** | good |
| 8 | Railway | 68.0 | — | **68.0** | 69.6 | — | **69.6** | **68.0** | moderate |
| 9 | Nile | 72.5 | — | **72.5** | 67.9 | — | **67.9** | **67.9** | moderate |
| 10 | Render | 63.0 | — | **63.0** | 71.8 | — | **71.8** | **63.0** | moderate |
| 11 | Vietnamese cloud (Postgres) | 62.0 | — | **62.0** | 73.3 | — | **73.3** | **62.0** | moderate |
| 12 | TiDB Cloud | 68.0 | M4 warning | **68.0** | 62.9 | M4 −20% | **50.3** | **50.3** | low |
| 13 | MongoDB Atlas | 63.0 | **M1 ceiling 59** | **59.0** | 60.6 | M4 −20%, M1 ceiling 59 | **48.5** | **48.5** | low |
| 14 | Turso (libSQL) | 67.5 | M4 warning | **67.5** | 59.8 | M4 −20% | **47.8** | **47.8** | low |
| 15 | Embedded SQLite | 59.5 | M4 warning | **59.5** | 47.7 | M4 −20% | **38.2** | **38.2** | low |
| 16 | Cloudflare D1 | 58.0 | M2 −15% | **49.3** | 50.3 | M2 −15%, M4 −20% | **34.2** | **34.2** | low |

**Hand-check of one row (Neon, profile A):**
`10×15 + 9×10 + 9×5 + 10×5 + 7×10 + 7×5 + 9×20 + 7×5 + 8×10 + 10×10 + 9×5 = 880` → `880 / 10 = 88.0`.

## 3. Three observations that matter more than the numbers

1. **The real dividing line is Postgres vs. not-Postgres.** Every Postgres option scores ≥ 62; every non-Postgres option scores < 51 on the universal score. The main cause is not vectors (Turso, TiDB and MongoDB all have them) but **no RLS** (M4) plus **hard to leave** (K11).
2. **In production, Postgres providers are nearly tied** (82–85, excluding self-hosted/Railway/Nile/Render/Vietnamese cloud). The gaps are within judgment error. Choose on the customer's concrete requirements: AWS or Azure, where data must live, which certifications.
3. **Neon wins on K4 and K7, not by being better at everything.** It is *weaker* than RDS/Aurora on security and compliance (7 vs 10). If the first enterprise customer requires CMK and deep audit, put that customer's silo on RDS/Azure — same schema, nothing to rewrite.

## 4. Scoring rationale per option

Only departures from the "obvious" level are noted (standard Postgres = 10 on K1, K11). Full detail is in each provider's file.

### Neon — [10-neon.md](10-neon.md)
- **K4 = 10:** project-per-tenant is Neon's officially recommended model; scale-to-zero makes idle tenants nearly free; 100 projects on free, created via API.
- **K5 = 7:** encryption at rest, SOC 2; but no customer-managed keys (CMK) like RDS/Azure — a minus when selling to enterprises.
- **K6 = 7:** Singapore (`aws-ap-southeast-1`), no Vietnam; Azure regions no longer accept new projects.
- **K7 = 9:** free 0.5 GB/project, 100 CU-hours/project, scale-to-zero after 5 minutes then wakes automatically — never needs a manual restore. Minus 1 for only 6 hours of restore history.
- **K8 = 7:** no minimum, compute $0.106/CU-hour (Launch); but storage at $0.35/GB-month is pricier than RDS.
- **K10 = 10:** database branching per code branch/PR, serverless driver, Neon Auth included.

### Supabase — [11-supabase.md](11-supabase.md)
- **K3 = 10:** RLS is central to the product, integrated with Auth (`auth.uid()`, JWT claims).
- **K4 = 4:** each project needs its own compute (~$10/month and up); free allows 2 projects.
- **K7 = 6:** generous free tier (500 MB DB + 1 GB storage + Auth) but **pauses after 1 week of inactivity**, and free has no backups.
- **K8 = 8:** Pro at $25 includes 8 GB DB + 100 GB storage, spend cap on by default.
- **K11 = 7:** the database is standard Postgres; but anything built on Supabase Auth/Storage/Data API must be rewritten when leaving.

### PlanetScale Postgres — [14 §2](14-other-managed-postgres.md#2-planetscale-postgres)
- **K7 = 5:** no free tier; cheapest is $5/month (PS-5, 1/16 vCPU, 512 MB RAM).
- **K9 = 9:** 3-node HA from $15/month, strong operational reputation.
- **K2 = 9:** `pgvector` and `pgvectorscale` supported.

### AWS Aurora Serverless v2 and RDS — [12-aws-rds-aurora.md](12-aws-rds-aurora.md)
- **K5 = 10:** KMS with CMK, IAM auth, VPC, CloudTrail, the broadest compliance catalogue.
- **K7 = 3–4:** new AWS accounts (after 2025-07-15) no longer get 750 free RDS hours for 12 months — only up to $200 in credits over 6 months. Aurora gets 4 for scale-to-zero (since Nov 2024).
- **K10 = 5:** no branching; VPC, security groups and parameter groups to set up.
- **Aurora K8 = 6:** ACU-based billing overshoots easily under load spikes.

### Self-hosted Postgres — [13-self-hosted-postgres.md](13-self-hosted-postgres.md)
- **K2 = 10, K11 = 10:** install any extension (`pgvector`, `pgvectorscale`, `pg_partman`); depend on no one.
- **K6 = 10:** place it anywhere, including servers in Vietnam.
- **K9 = 2:** backups, PITR, HA, upgrades, security patches and monitoring are all yours.
- **K7 = 7:** Oracle Always Free still exists but was halved in 2026 and can reclaim idle instances; paid VPS from a few USD/month.

### Azure PostgreSQL Flexible — [14 §3](14-other-managed-postgres.md#3-azure-database-for-postgresql-flexible-server)
- **K5 = 9:** CMK, Microsoft Entra ID authentication — convenient if the organisation already uses Microsoft 365/Entra.
- **K2 = 9:** `pgvector`, plus Azure's own DiskANN extension.

### Railway, Render — [14 §4–5](14-other-managed-postgres.md#4-railway)
- **Render K7 = 2:** free Postgres **expires after 30 days** and is deleted after a 14-day grace period — not usable as a real database.
- **Railway K7 = 5:** $5 trial for 30 days, then Hobby at $5/month.
- **Both lower on K5, K9:** easy to deploy, but thinner security/compliance and database operations than dedicated database providers.

### Nile — [14 §1](14-other-managed-postgres.md#1-nile)
- **K3 = 10:** Postgres designed specifically for multi-tenancy, tenant isolation built in, including for vectors.
- **K7 = 9:** free 1 GB, **never pauses**.
- **K1 = 8, K11 = 6:** tenant tables follow their own rules (tenant_id in the primary key), so leaving Nile requires adjustments.
- **K5 = 5, K6 = 4, K9 = 7:** young vendor; Singapore region and certifications not verified.

### Vietnamese cloud — [14 §6](14-other-managed-postgres.md#6-vietnamese-clouds-viettel-idc-vng-cloud-fpt-cloud)
- **K6 = 10:** data stays in Vietnam — the biggest advantage when there are legal requirements or government/banking customers.
- **K9 = 4, K10 = 4:** managed database services are less mature and less documented; **prices could not be verified** from public sources.

### TiDB, MongoDB, Turso, SQLite, D1 — [20-non-postgres-alternatives.md](20-non-postgres-alternatives.md)
- **No RLS** → M4 penalty in production.
- **MongoDB K1 = 3:** no foreign keys → M1 `hard_reject`.
- **D1 K2 = 4:** no in-database vectors; needs Cloudflare Vectorize → M2.
- **Turso K2 = 7:** native vectors (DiskANN), but a thinner ecosystem than `pgvector`.
- **Embedded SQLite K9 = 2:** data lost on redeploy unless a durable disk is mounted; backups are on you.

## 5. If assumptions change

| If… | How the ranking changes |
|---|---|
| Semantic search is dropped from the roadmap (K2 weight = 0) | Top order unchanged; Turso/D1 lose less but still lose on M4 |
| The first customer mandates data in Vietnam | K6 rises sharply → Vietnamese cloud and self-hosted (servers in Vietnam) lead for that customer. Neon stays for other customers (hybrid) |
| The company mandates Azure | Azure PG Flexible leads in production; P0 can still use Neon and move via `pg_dump` |
| Only ever single-user, never multi-tenant | Profile A is the only meaningful table: Neon 88 > Supabase 79 > PlanetScale 77. Turso 67.5 and TiDB 68 enter the moderate band |
