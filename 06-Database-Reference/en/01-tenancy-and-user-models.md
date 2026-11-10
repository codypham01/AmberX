# 01 — User and tenancy models

## 1. Two different axes that often get merged into one

| Axis | Question | In AmberX |
|---|---|---|
| **Single-user / multi-user** | Within **one organisation**, how many people log in, with different roles? | `user.role`, role matrix in [07 §3](../../02-BA-Specification/07-security-compliance-and-data-governance-spec.md) |
| **Single-tenant / multi-tenant** | How many **organisations (customers)** share one data infrastructure? | `organization_id` |

A "tenant" in AmberX = one `organization`. The two axes are independent, giving four situations:

|  | **Single-tenant** (one organisation per infrastructure) | **Multi-tenant** (many organisations sharing infrastructure) |
|---|---|---|
| **Single-user** | **Cell A — P0 today.** One person, one organisation, one database | **Cell C — many independent headhunters.** Each person is their own tenant with exactly one account (persona P2) |
| **Multi-user** | **Cell B — dedicated enterprise.** One company, a whole TA team, dedicated infrastructure (possibly in Vietnam, in the customer's own cloud) | **Cell D — full SaaS.** Many companies, each with many users |

**What "most universal database" requires:** one schema and one codebase that run in all four cells. Only *where the data sits* differs, never *the shape of the data*.

## 2. Three ways to place tenant data

| Model | How | Pros | Cons |
|---|---|---|---|
| **Pool** (shared schema) | All tenants share tables; each row has `organization_id`; Row-Level Security blocks cross-reads | Cheapest; migrate schema once; one connection pool, one backup | An RLS bug = a data leak; noisy neighbours; hard to promise a per-customer data location |
| **Bridge** (schema-per-tenant) | One Postgres schema per tenant in the same database | Moderate separation | Migrations run N times; no cheaper than silo but adds risk. **Not recommended** — Neon and most 2026 SaaS guidance advise against it |
| **Silo** (database-per-tenant) | Each tenant gets its own database (Neon project, RDS instance, or a separate `CREATE DATABASE` on a shared server) | Strongest isolation; per-tenant PITR; placeable in the customer's region; deleting a tenant = dropping one database | Migrations run on every database; cost scales with tenant count (unless there is scale-to-zero) |

**Hybrid is the realistic target:** pool for small customers (cell C, most of cell D), silo for large or regulated customers (cell B). Hybrid only works if the **schema is identical** in both places — which is why `organization_id` exists even in a silo database holding a single tenant.

### 2.1 Silo cost by provider — the deciding factor

| Provider | Cost of one more low-activity silo tenant | Source |
|---|---|---|
| Neon | Near zero — scale-to-zero; 100 free projects, unlimited on paid plans; projects created via API in milliseconds | Verified 2026-09-11 ([neon.com/docs/guides/multitenancy](https://neon.com/docs/guides/multitenancy)) |
| Turso | Near zero — database-per-tenant is its native model | Verified 2026-09-11 |
| Nile | Zero — unlimited "virtual tenant databases", even on free | Verified 2026-09-11 |
| Supabase | ~$10/month and up (each project needs its own compute) | Verified 2026-09-11 |
| PlanetScale Postgres | From $5/month (PS-5 single node) | Verified 2026-09-11 |
| AWS RDS / Azure | ~$12–15/month and up for the smallest instance (reference only) — or a separate `CREATE DATABASE` inside one shared instance | Reference only |
| Self-hosted | One more `CREATE DATABASE` on an existing server — near zero, but more operations work | — |

This is why Neon leads both stages: it makes **silo as cheap as pool**, so you don't have to choose up front.

## 3. Designing to run in all four cells

These rules apply from P0, even though P0 has one user and one organisation. They are cheap to do first and expensive to retrofit.

| # | Rule | Why |
|---|---|---|
| T-1 | **Every tenant-owned table has `organization_id NOT NULL`** — including child tables such as `criterion`, `match_score`, `score_breakdown_item`, `pipeline_event` | RLS needs the column on each table; joining back to `requisition` to find the tenant makes policies slow and error-prone. The spec currently puts `organization_id` only on some root tables — this is a **proposed addition** to [02-data-model-spec](../../02-BA-Specification/02-data-model-spec.md), not yet applied |
| T-2 | **Primary and foreign keys include `organization_id`**: `PRIMARY KEY (organization_id, id)`, `FOREIGN KEY (organization_id, requisition_id) REFERENCES requisition (organization_id, requisition_id)` | The database itself prevents a row of organisation A from pointing at organisation B's data |
| T-3 | **Enable RLS at P0**, even with one organisation | At P0 the policy is always true; but the code already runs the exact path multi-tenancy needs — there is no "turn on RLS later" |
| T-4 | **Set tenant context per transaction**: `SELECT set_config('app.current_org_id', $1, true)` | `true` = transaction-local, safe with connection poolers |
| T-5 | **Background jobs set tenant context too** | Batch jobs are where it's most often forgotten — and where most data is processed |
| T-6 | **IDs are UUIDs, not global auto-increments**; display codes like `CAND-000123` are a separate column, unique within the organisation | Merging/splitting tenants never collides on IDs; sequences don't leak customer counts |
| T-7 | **No "global" table holds customer data.** Shared tables hold only system data (enum catalogues, engine versions) | A global table is exactly what can't be split out when a tenant moves to a silo |
| T-8 | **Retention reads `organization.retention_days_candidate`**, never hard-coded | Tenants may have different retention (see [04 §9](04-postgres-implementation-guide.md#9-retention-and-deletion)) |
| T-9 | **Cache keys, object-storage paths and queue names are prefixed by organisation** | Isolation doesn't live only in the database: `org/{organization_id}/cv/{raw_candidate_id}` |

Concrete SQL for each rule: [04-postgres-implementation-guide.md](04-postgres-implementation-guide.md).

## 4. How each cell runs on that same design

| Cell | Data placement | Tenant context | Authorisation within the organisation | Extra work compared with P0 |
|---|---|---|---|---|
| **A — P0** | One database (one Neon project) | Always one fixed `organization_id` | One `admin` account | — |
| **B — dedicated enterprise** | A dedicated database in the customer's required cloud/region | One `organization_id` | Full role matrix ([07 §3](../../02-BA-Specification/07-security-compliance-and-data-governance-spec.md)) | Build RBAC enforcement (P1.5); a deploy pipeline for multiple databases |
| **C — many headhunters** | Pool: one shared database, isolated by RLS | From the logged-in account | One account per tenant | Sign-up flow that creates a new `organization`; billing |
| **D — full SaaS** | Hybrid: pool for small customers, silo for large ones | From the logged-in account | Full role matrix | Both of the above + routing "which database is this tenant in" |

### 4.1 Tenant routing (once hybrid exists)

Once tenants can live in several databases, the app needs a lookup of "where is organisation X":

```text
control-plane DB (small, shared)       tenant DBs
┌──────────────────────────────┐       ┌───────────────────────┐
│ tenant_directory             │       │ pool-sg-01            │
│  organization_id             │──────►│  (many small orgs,RLS)│
│  placement: pool | silo      │       └───────────────────────┘
│  database_ref (secret name)  │       ┌───────────────────────┐
│  data_region                 │──────►│ silo-acme (1 org)     │
│  schema_version              │       └───────────────────────┘
└──────────────────────────────┘
```

- `database_ref` points to the **name** of a secret holding the connection string — never store the connection string in the table.
- `schema_version` tells the migration runner how far each database has been migrated.
- P0 and cell B don't need this table — there is one database. Add it only when a second tenant actually lives elsewhere.

## 5. Moving a tenant

| Direction | When | How |
|---|---|---|
| Pool → silo | A customer grows, needs isolation, or must change region | Logical replication with a **row filter** (Postgres 15+): `CREATE PUBLICATION org_acme FOR TABLE app.requisition WHERE (organization_id = '…'), …` → the new database subscribes → switch `tenant_directory` → delete the old rows from the pool. Near-zero downtime |
| Pool → silo (simple) | Small tenant, a few minutes of pause is acceptable | `COPY (SELECT * FROM app.<table> WHERE organization_id = $1) TO STDOUT` per table in FK order, then `COPY … FROM STDIN` into the new database |
| Silo → pool | A customer shrinks and wants to save cost | The reverse: export the whole silo database (one org) → import into the pool. UUIDs guarantee no ID collisions |
| Change provider | Neon → RDS, self-hosted → Neon, … | `pg_dump` / `pg_restore`, or logical replication — see [50](50-migration-and-exit-paths.md) |

None of the above requires a schema change — that is the entire value of rules T-1 to T-9.

**Two things don't move automatically and must be moved separately:**
1. **Files in object storage** (`org/{organization_id}/…`) — copy with `rclone` to the new bucket.
2. **C1 encryption keys** — if each tenant has its own KMS key, grant the new environment access to it before moving the data (see [41](41-queue-cache-and-secrets.md)).

## 6. The general principle while building

> **Design for the target shape; provision for today's reality.**

| Do now (cheap now, painful to retrofit) | Defer (can be added any time) |
|---|---|
| `organization_id` on every table, tenant-aware FKs, UUIDs | `tenant_directory` table, multi-database routing |
| RLS enabled, tenant context per transaction | Per-role RBAC enforcement (P1.5) |
| Identity store in its own schema, own DB role, app-level encryption | Moving the identity store to another instance/region |
| Audit append-only enforced by DB privileges | Exporting audit to long-term archive |
| `created_at NOT NULL` on large tables; retention read from organisation config | Table partitioning |
| Object-storage paths prefixed by organisation | Per-tenant/per-region buckets |
| `pgvector` in the same database | A dedicated vector DB |

## 7. Sources

- Neon — multi-tenancy guide: <https://neon.com/docs/guides/multitenancy> (verified 2026-09-11)
- AWS Database Blog — Multi-tenant data isolation with PostgreSQL RLS: <https://aws.amazon.com/blogs/database/multi-tenant-data-isolation-with-postgresql-row-level-security>
- ClickHouse — How to architect multi-tenant SaaS on Postgres: <https://clickhouse.com/resources/engineering/multi-tenant-saas-postgres-architecture>
- PostgreSQL docs — Row Security Policies: <https://www.postgresql.org/docs/current/ddl-rowsecurity.html>
- PostgreSQL docs — `CREATE PUBLICATION` (row filters since PG15): <https://www.postgresql.org/docs/current/sql-createpublication.html>
