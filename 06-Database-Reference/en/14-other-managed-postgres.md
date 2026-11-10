# 14 — Other managed Postgres providers

Six scored options and one noted-only option. All are Postgres, so all of [04-postgres-implementation-guide.md](04-postgres-implementation-guide.md) applies — except for the differences stated below.

| Option | P0 | Production | **Universal** | Band | Use when |
|---|---:|---:|---:|---|---|
| [Nile](#1-nile) | 72.5 | 67.9 | **67.9** | moderate | You want Postgres "born multi-tenant" and accept a young vendor |
| [PlanetScale Postgres](#2-planetscale-postgres) | 77.0 | 82.8 | **77.0** | good | You need cheap HA and strong operations, no free tier needed |
| [Azure PG Flexible](#3-azure-database-for-postgresql-flexible-server) | 73.0 | 82.5 | **73.0** | good | Your organisation/customer already runs on Microsoft (Entra ID, Azure) |
| [Railway](#4-railway) | 68.0 | 69.6 | **68.0** | moderate | Quick prototypes, app + database deployed together |
| [Render](#5-render) | 63.0 | 71.8 | **63.0** | moderate | The app already runs on Render |
| [Vietnamese clouds](#6-vietnamese-clouds-viettel-idc-vng-cloud-fpt-cloud) | 62.0 | 73.3 | **62.0** | moderate | Data must stay inside Vietnam |
| [Google Cloud SQL / AlloyDB](#7-google-cloud-sql--alloydb-not-scored) | — | — | — | — | The customer is already on Google Cloud |

---

## 1. Nile

**What it is:** Postgres redesigned for B2B SaaS — tenants are a native database concept; each tenant is an isolated "virtual tenant database" that can be placed on dedicated compute.

### Pricing (verified 2026-09-11)

| | Free | Pro | Scale |
|---|---|---|---|
| Fee | $0 | $15/month | $350/month |
| Storage | 1 GB (+$1.50/GB) | 5 GB (+$1.00/GB) | |
| Query tokens | 50 million (+$0.06/million) | 150 million (+$0.05/million) | |
| Connections | 500 | 10,000 | |
| Tenant DBs | Unlimited | Unlimited | |
| Pausing | **Never**, no cold start | | |
| SLA | — | 99.95% | |

### Pros and cons for AmberX

| Pros | Cons |
|---|---|
| Built-in tenant isolation, including for vectors (`pgvector`) | Tenant-aware tables follow Nile's own conventions (a `tenant_id` column, a system `tenants` table) — **the schema diverges from the standard one in [04](04-postgres-implementation-guide.md)**, losing exactly what makes Postgres "universal" |
| Free never pauses, no cold start | Billed by query tokens — hard to estimate up front |
| Unlimited tenants on every plan | Expensive storage ($1–1.50/GB) |
| | Young vendor; Singapore region and certifications not verified |

### Connecting

- A standard Postgres connection string from the Nile console; `pg`/`psycopg` work as usual.
- Tenant context is set with Nile's own session parameter (per Nile docs: `SET nile.tenant_id = '<uuid>'`) — replacing `app.current_org_id` from [04 §7.1](04-postgres-implementation-guide.md#71-tenant-context). Check how that parameter behaves with connection pools before using it.

**Verdict:** a good idea, but for AmberX the benefit (ready-made RLS) is smaller than the cost (a custom schema, a young vendor). Standard Postgres + hand-written RLS gets an equivalent result while staying portable.

---

## 2. PlanetScale Postgres

**What it is:** PlanetScale (known for MySQL/Vitess) now offers managed Postgres, priced by fixed cluster size.

### Pricing (verified 2026-09-11 unless noted)

| Item | Price |
|---|---|
| Free tier | None |
| Cheapest: PS-5 single node | **$5/month** — 1/16 vCPU, 512 MiB RAM |
| PS-5 HA (1 primary + 2 replicas) | $15/month |
| Larger sizes | Up to PS-2560 (32 vCPU, 256 GB), each step roughly doubling |
| Storage, egress, backups | Billed separately — a secondary source lists $0.50/GB beyond 10 GB, egress $0.06/GB beyond 100 GB (reference only) |
| Private connections (PrivateLink/PSC) | $0.01/GB |

### Pros and cons

| Pros | Cons |
|---|---|
| 3-node HA for only $15/month | No free tier |
| `pgvector` + `pgvectorscale` | Silo = one cluster per tenant, $5 minimum |
| `aws ap-southeast-1` (Singapore) available | Postgres is newer for them than their MySQL line |
| Standard Postgres — [04](04-postgres-implementation-guide.md) runs verbatim | |

**Use when:** from P1 onwards, you want real HA cheaply and don't need scale-to-zero. A strong candidate for the production pool database if leaving Neon.

---

## 3. Azure Database for PostgreSQL Flexible Server

### Pricing

| Item | Price | Status |
|---|---|---|
| Burstable B1ms (1 vCPU, 2 GiB) | From ~$12/month in US East; higher in Southeast Asia | Reference only |
| Azure free account | Usually includes B1ms hours + storage for 12 months | Reference only — not verified this round |
| Exact regional prices | The [official pricing page](https://azure.microsoft.com/en-us/pricing/details/postgresql/flexible-server/) or the Azure Pricing Calculator, set to **Southeast Asia** | |

### Azure specifics

| Point | Detail |
|---|---|
| **Extensions must be allowlisted** | Before `CREATE EXTENSION vector`, add `vector` to the `azure.extensions` server parameter. Forgetting this is the first error everyone hits |
| Vectors | `pgvector` plus Azure's own DiskANN extension (`pg_diskann`) for large indexes |
| Authentication | Microsoft Entra ID — convenient if the customer already manages users in Microsoft 365/Entra |
| Encryption | CMK via Azure Key Vault |
| Networking | Private access (VNet integration) or public with firewall rules |
| HA | Zone-redundant HA on General Purpose tier and above |
| Backups | Automatic, 7–35 days retention |
| Region | Southeast Asia (Singapore); no Vietnam |
| Relation to Neon | Neon no longer accepts new projects in Azure regions — for Postgres "on Azure", use Flexible Server |

### Connecting

```text
postgresql://amberx_app:<password>@amberx-prod.postgres.database.azure.com:5432/amberx?sslmode=verify-full
```

Use Azure's CA certificate for `verify-full`. Pooling: Flexible Server has built-in PgBouncer (enabled via server parameters) — on a separate port, transaction mode.

**Use when:** your company or an enterprise customer mandates Azure. Move from Neon with `pg_dump`/logical replication ([50](50-migration-and-exit-paths.md)).

---

## 4. Railway

### Pricing (verified 2026-09-11)

| Plan | Price |
|---|---|
| Trial | One-time $5 credit, expires after 30 days |
| Hobby | $5/month, includes $5 of usage |
| Resources | Billed by vCPU, RAM, volume and egress used |

### Assessment

| Pros | Cons |
|---|---|
| Deploys app + Postgres together, very quickly | Postgres runs as a container on a volume — closer to "self-hosted with a UI" than DBaaS |
| Postgres + pgvector template available | Thin security/compliance and database operations features |
| Singapore region | No long-term free tier |

**Use when:** a prototype/demo needs the whole stack up in an afternoon. Not recommended for real candidate data.

---

## 5. Render

### Pricing (verified 2026-09-11)

| Item | Price |
|---|---|
| Free Postgres | 1 GB, **expires after 30 days**; after a 14-day grace period **the database and its data are deleted** |
| Paid Postgres | From $6/month (Basic-256mb) + storage $0.30/GB-month |

### Assessment

| Pros | Cons |
|---|---|
| Low paid prices, easy to use | The free tier deletes your data → **unusable as a real database**, even at P0 |
| `pgvector`, Singapore region | Thinner database and compliance features than database specialists |

**Use when:** the app already runs on Render and you want the database alongside — on a paid plan.

---

## 6. Vietnamese clouds (Viettel IDC, VNG Cloud, FPT Cloud)

**Why they're here:** the most direct way to keep data inside Vietnam ([60](60-compliance-and-data-residency.md)).

| Provider | What was verified (2026-09-11) |
|---|---|
| Viettel IDC | 11 data centres across 3 regions; building a 140 MW hyperscale data centre in Ho Chi Minh City (due 2030) |
| VNG Cloud | VINA DATA data centre; partnership with ST Telemedia on a 60 MW data centre |
| FPT Cloud | Cloud platform based on VMware/OpenStack |

**Managed-database catalogues and prices could not be verified from public sources** — request quotes. The scores for this entry therefore carry lower confidence than the others.

### Two ways to deploy

| Approach | When |
|---|---|
| **A Vietnamese cloud VM + self-operated Postgres** per [13](13-self-hosted-postgres.md) | Default — you control the Postgres and `pgvector` versions |
| **The provider's managed database** | Only if they answer "yes" to the questions below |

### Questions to ask a provider before signing

| Question | Why |
|---|---|
| Which Postgres version? Is `pgvector` available, which version (need ≥ 0.8)? | M2, [04 §8](04-postgres-implementation-guide.md#8-vector-search-with-pgvector) |
| Can we create roles, enable RLS, use constraint triggers? | [04 §2, §4, §7](04-postgres-implementation-guide.md) |
| Encryption at rest? An HSM/KMS for key management? | `K-1`, `K-2` |
| How many days of PITR? Where are backups stored (do they leave Vietnam)? | `OP-5`, data-transfer law |
| S3-compatible object storage in Vietnam? | Original CV files must be in Vietnam too |
| Certifications: ISO 27001, PCI DSS, national information-security level certification? | Enterprise customers will ask |
| SLA, out-of-hours support, incident channel? | K9 |
| Prices per vCPU, RAM, GB, egress; any minimum commitment? | K7, K8 |

---

## 7. Google Cloud SQL / AlloyDB (not scored)

Not scored because prices were not verified in this round. Notes for when a customer is on Google Cloud:
- `asia-southeast1` (Singapore) region; `pgvector` supported.
- AlloyDB has its own ScaNN-based vector index for large datasets.
- CMK via Cloud KMS, IAM database authentication.
- It's Postgres — [04](04-postgres-implementation-guide.md) applies; move in/out with `pg_dump` or Database Migration Service.

## Sources

- Nile pricing: <https://www.thenile.dev/pricing> (verified 2026-09-11); Nile pgvector: <https://www.thenile.dev/docs/ai-embeddings/vectors/pg_vector>
- PlanetScale pricing: <https://planetscale.com/pricing> (verified 2026-09-11); PlanetScale pgvector: <https://planetscale.com/docs/postgres/extensions/pgvector>
- Azure PostgreSQL Flexible Server pricing: <https://azure.microsoft.com/en-us/pricing/details/postgresql/flexible-server/>
- Railway plans: <https://docs.railway.com/pricing/plans> (verified 2026-09-11)
- Render — free Postgres expires after 30 days: <https://render.com/changelog/free-postgresql-instances-now-expire-after-30-days-previously-90> (verified 2026-09-11)
- Vietnamese data centres: <https://www.trade.gov/market-intelligence/vietnam-data-centers>
