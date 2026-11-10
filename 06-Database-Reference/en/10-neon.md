# 10 — Neon

| | P0 single-user | Production multi-tenant | **Universal** | Band |
|---|---:|---:|---:|---|
| Score ([03](03-scorecard.md)) | 88.0 | 84.8 | **84.8** | strong |

**Role in AmberX:** the P0 recommendation, and one that can stay in place through multi-tenant SaaS. Serverless Postgres with compute separated from storage, scale-to-zero, and git-like data branching.

## 1. Why Neon ranks first

| Strength | What it means for AmberX |
|---|---|
| Scale-to-zero that **wakes up automatically** on connection | Never a trip to the dashboard to restore a paused project, unlike Supabase free |
| 100 free projects, projects created via API | Silo (a database per tenant) is as cheap as pool — no need to choose up front ([01 §2.1](01-tenancy-and-user-models.md#21-silo-cost-by-provider--the-deciding-factor)) |
| Branching | Each code branch gets its own database for migration tests — but see the `ENV-1` warning in [§5.5](#55-branching-and-env-1) |
| Standard Postgres + `pgvector` | All of [04](04-postgres-implementation-guide.md) runs verbatim |
| Singapore region | Close to Vietnam, low latency |

## 2. Pricing (verified 2026-09-11)

| Item | Free | Launch | Scale |
|---|---|---|---|
| Fixed fee | $0 | No minimum (invoices under $0.50 are not collected) | No minimum |
| Storage | 0.5 GB / project | $0.35 / GB-month | $0.35 / GB-month |
| Compute | 100 CU-hours / project / month | $0.106 / CU-hour | $0.222 / CU-hour |
| Autoscaling | Up to 2 CU (8 GB RAM) | Yes | Yes |
| Scale-to-zero | After 5 minutes | Configurable | Configurable |
| Projects | 100 | — | — |
| Branches | 10 / project | Extra branch $1.50 / branch-month | Same as Launch |
| Restore history (PITR) | **6 hours** (1 GB cap) | $0.20 / GB-month | $0.20 / GB-month |
| Egress | 5 GB | 500 GB, then $0.10 / GB | Same as Launch; private network $0.01 / GB |
| Neon Auth | Up to 60,000 MAU | | |

1 CU ≈ 4 GB RAM; the smallest compute is 0.25 CU.

### 2.1 Cost estimates for AmberX (computed from the unit prices above)

| Scenario | Calculation | ≈ / month |
|---|---|---:|
| P0 single-user, ~4 hours/day at 0.25 CU | 0.25 × 4 × 30 = 30 CU-hours → within the 100 free CU-hours | **$0** |
| P0 on Launch, 0.3 GB database, same usage | 30 × $0.106 + 0.3 × $0.35 | **~$3.3** |
| Always on 24/7 at 0.25 CU (scale-to-zero off) | 0.25 × 730 × $0.106 | **~$19.3** |
| Small multi-tenant: 2 GB, average 0.5 CU × 10 hours/day | 150 × $0.106 + 2 × $0.35 | **~$16.6** |

**Mind the free limit:** 100 CU-hours ≈ 400 hours at 0.25 CU. Plenty for one person working during the day thanks to scale-to-zero, but a batch job holding a connection open overnight can use it up. Batches should close their connections when done so compute can drop to zero.

## 3. Which cells it fits ([01 §1](01-tenancy-and-user-models.md#1-two-different-axes-that-often-get-merged-into-one))

| Cell | Fit | How |
|---|---|---|
| A — P0 single-user | Excellent | One `amberx-prod` project |
| B — dedicated enterprise | Good, unless the customer needs CMK or data in Vietnam | A dedicated project for the customer |
| C — many headhunters | Excellent | Pool in one project, RLS |
| D — full SaaS | Excellent | Pool + project-per-tenant for large customers, via API |

## 4. Pros and cons

| Pros | Cons |
|---|---|
| A free tier you can really use, no manual un-pausing | No Vietnam region; Azure regions no longer accept new projects |
| Near-free silos → hybrid tenancy is easy | No customer-managed keys (CMK) — a minus with enterprises |
| Branching for migrations/CI | Free PITR is only 6 hours → you need your own backups |
| Serverless driver for edge/serverless runtimes | A few hundred ms of cold start after scaling to zero |
| Standard Postgres; exit via `pg_dump` | Storage at $0.35/GB-month is pricier than RDS for large data |
| No minimum on paid plans | Owned by Databricks since 2025 — pricing policy may change under the new owner |

## 5. Connecting and integrating

### 5.1 Creating projects

Via the console or the CLI:

```bash
npm i -g neonctl
neonctl auth
neonctl projects create --name amberx-prod --region-id aws-ap-southeast-1
neonctl projects create --name amberx-dev  --region-id aws-ap-southeast-1
```

Two separate projects — the reason is in [§5.5](#55-branching-and-env-1).

### 5.2 Connection strings

Neon offers two kinds of endpoint:

```text
# Through the pooler (PgBouncer, transaction mode) — for the app
postgresql://amberx_app:<password>@ep-<name>-<id>-pooler.ap-southeast-1.aws.neon.tech/amberx?sslmode=require&channel_binding=require

# Direct — for migrations, long-running jobs, LISTEN/NOTIFY
postgresql://amberx_migrator:<password>@ep-<name>-<id>.ap-southeast-1.aws.neon.tech/amberx?sslmode=require&channel_binding=require
```

The only difference is the `-pooler` suffix in the hostname. Copy the exact string from the dashboard's **Connect** button or `neonctl connection-string`.

Map them to the five environment variables in [04 §12.1](04-postgres-implementation-guide.md#121-environment-variables): `DATABASE_URL`, `AI_WORKER_DATABASE_URL`, `IDENTITY_DATABASE_URL` use the pooler endpoint; `RETENTION_DATABASE_URL`, `MIGRATION_DATABASE_URL` use the direct endpoint.

### 5.3 Roles

The default `neondb_owner` role runs the role-creation script in [04 §2.2](04-postgres-implementation-guide.md#22-roles--one-role-per-access-path). Roles created via SQL need strong passwords — generate them randomly and store them in a secret manager. Never use `neondb_owner` in the app.

### 5.4 Drivers and ORMs

| Runtime | Driver | Notes |
|---|---|---|
| Long-running Node server (container, VM) | `pg` or `postgres` (postgres.js) | Use the `withTenant` helper in [04 §12.3](04-postgres-implementation-guide.md#123-tenant-helper--typescript-pg) |
| Serverless/edge (Vercel, Cloudflare Workers) | `@neondatabase/serverless` | HTTP mode: each statement is its own transaction → you **must** bundle `set_config` and your queries into one `sql.transaction([...])`, or tenant context is lost between statements. Alternatively use the WebSocket `Pool` mode |
| Python | `psycopg` 3 + `psycopg_pool` | The `tenant_tx` helper in [04 §12.4](04-postgres-implementation-guide.md#124-tenant-helper--python-psycopg-3) |
| ORM (optional, for queries only) | Drizzle, Prisma, SQLAlchemy 2 | Schema/policies still in SQL files ([04 §11](04-postgres-implementation-guide.md#11-migrations)) |

### 5.5 Branching and `ENV-1`

**Important warning:** a Neon branch is a **copy of the data** in its parent. Branching production = copying real candidate data into a dev environment — a violation of `ENV-1` and `OP-1` ("real candidate data never leaves production").

The right layout:

```text
amberx-prod (project)                 amberx-dev (project)
└── main  ← real data                 └── main  ← synthetic data only (seed script)
    (never branched for                   ├── pr-123   ← a branch per PR
     development)                         └── pr-124
```

- CI/PR branches are created from `amberx-dev/main`, holding synthetic data.
- Branch inside `amberx-prod` only for controlled operational purposes (e.g. incident recovery), and delete the branch right after.
- Neon offers a schema-only branch option (no data) — check the feature's current status before relying on it; even if available, two separate projects remain the clearest boundary.

Automating it in GitHub Actions:

```bash
neonctl branches create --project-id "$NEON_DEV_PROJECT_ID" --name "pr-$PR_NUMBER" --parent main
neonctl connection-string "pr-$PR_NUMBER" --project-id "$NEON_DEV_PROJECT_ID"
# … run migrations + RLS/invariant tests on the branch …
neonctl branches delete "pr-$PR_NUMBER" --project-id "$NEON_DEV_PROJECT_ID"
```

Neon also publishes the `neondatabase/create-branch-action` / `neondatabase/delete-branch-action` GitHub Actions for exactly this.

### 5.6 pgvector

```sql
CREATE EXTENSION IF NOT EXISTS vector;
SELECT extversion FROM pg_extension WHERE extname = 'vector';   -- need ≥ 0.8 for iterative scans
```

### 5.7 Creating a silo tenant via API (once multi-tenant)

```ts
import { createApiClient } from "@neondatabase/api-client";

const neon = createApiClient({ apiKey: process.env.NEON_API_KEY! });

const { data } = await neon.createProject({
  project: { name: `amberx-tenant-${orgSlug}`, region_id: "aws-ap-southeast-1" },
});
// → run migrations on the new project → store the name of the secret holding its connection string in tenant_directory
```

Function names and parameters follow the current SDK — re-check the Neon API docs before use.

## 6. Backup and restore

| Layer | Neon provides | AmberX must add |
|---|---|---|
| PITR | Free: 6 hours. Paid: longer windows, billed at $0.20/GB-month | Pick a window that matches the erasure policy ([04 §5.3](04-postgres-implementation-guide.md#53-a-limitation-to-know-backups-still-hold-wrapped-deks)) |
| Manual snapshots | Free: 1 | Take one before every major migration |
| Independent logical backup | No | Daily `pg_dump`, encrypted, to R2 in a different account |

Example nightly backup job (GitHub Actions):

```yaml
name: nightly-db-backup
on:
  schedule: [{ cron: "0 19 * * *" }]   # 02:00 Vietnam time (UTC+7)
  workflow_dispatch: {}
jobs:
  backup:
    runs-on: ubuntu-latest
    steps:
      - name: Install PostgreSQL 17 client
        run: |
          sudo apt-get update
          sudo apt-get install -y postgresql-common age
          sudo /usr/share/postgresql-common/pgdg/apt.postgresql.org.sh -y
          sudo apt-get install -y postgresql-client-17
      - name: Dump and encrypt
        env:
          DATABASE_URL: ${{ secrets.BACKUP_DATABASE_URL }}
          AGE_RECIPIENT: ${{ secrets.BACKUP_AGE_RECIPIENT }}
        run: |
          pg_dump "$DATABASE_URL" --format=custom --no-owner --file=amberx.dump
          age -r "$AGE_RECIPIENT" -o "amberx-$(date +%F).dump.age" amberx.dump
          rm amberx.dump
      - name: Upload to R2
        env:
          AWS_ACCESS_KEY_ID: ${{ secrets.R2_BACKUP_ACCESS_KEY_ID }}
          AWS_SECRET_ACCESS_KEY: ${{ secrets.R2_BACKUP_SECRET_ACCESS_KEY }}
          AWS_DEFAULT_REGION: auto
        run: aws s3 cp amberx-*.dump.age s3://amberx-backups/db/ --endpoint-url "${{ secrets.R2_ENDPOINT }}"
```

- The `age` decryption (private) key does **not** live in GitHub — keep it offline or in a secret manager only operators can reach.
- If you consider GitHub's runner outside the production boundary (it sees the unencrypted dump for a few seconds), run the same script from cron on production infrastructure instead of GitHub Actions.
- Add a lifecycle rule on the backup bucket to delete after N days — N matching the erasure policy.

## 7. Roadmap by stage

| Stage | On Neon | Expected cost |
|---|---|---|
| **P0** | Free: `amberx-prod` + `amberx-dev`; nightly backup to R2 | $0 |
| **P1** (analytics, accumulating data) | Move to Launch when longer PITR is needed or 0.5 GB is exceeded | A few USD/month |
| **P1.5** (multi-user) | No infrastructure change; add RESTRICTIVE policies ([04 §7.3](04-postgres-implementation-guide.md#73-authorisation-within-an-organisation-p15--not-needed-at-p0)) | Same as P1 |
| **Multi-tenant** | Pool in `amberx-prod`; large customers → their own project via API; add `tenant_directory` | Usage-based |
| **Customer needing CMK / data in Vietnam** | Don't place that customer on Neon — silo on RDS/Azure/a Vietnamese cloud, same schema ([50](50-migration-and-exit-paths.md)) | That provider's pricing |

## 8. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Neon changes pricing/free tier (it has several times; now owned by Databricks) | Standard Postgres + daily `pg_dump` = an exit that is always ready |
| 100 free CU-hours run out mid-month | Batches close connections when done; enable usage alerts; move to Launch (no minimum) |
| Data loss from an operator mistake noticed after more than 6 hours | Independent nightly backup + snapshot before migrations |
| Real data leaking into dev via a branch | Two separate projects ([§5.5](#55-branching-and-env-1)) |
| An enterprise customer requires CMK | Place that customer's silo on a provider with CMK |

## 9. Setup checklist

- [ ] Create `amberx-prod` and `amberx-dev` in `aws-ap-southeast-1`
- [ ] Run the role/schema script in [04 §2](04-postgres-implementation-guide.md#2-schemas-and-roles), passwords stored in a secret manager
- [ ] `CREATE EXTENSION vector`, confirm version ≥ 0.8
- [ ] Five environment variables: three via the pooler, two direct
- [ ] Seed synthetic data into `amberx-dev`
- [ ] CI creates a branch from `amberx-dev` per PR, runs RLS + invariant tests, deletes the branch
- [ ] Nightly backup job to R2 (different account) + lifecycle deletion after N days
- [ ] Usage alerts (CU-hours, storage)
- [ ] Restore drill of the first dump into a scratch database

## 10. Sources

- Neon pricing: <https://neon.com/pricing> (verified 2026-09-11)
- Neon regions: <https://neon.com/docs/introduction/regions> (verified 2026-09-11)
- Neon multi-tenancy: <https://neon.com/docs/guides/multitenancy> (verified 2026-09-11)
