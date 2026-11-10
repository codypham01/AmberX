# 11 — Supabase

| | P0 single-user | Production multi-tenant | **Universal** | Band |
|---|---:|---:|---:|---|
| Score ([03](03-scorecard.md)) | 79.0 | 82.2 | **79.0** | good |

**Role in AmberX:** the number-one alternative to Neon. A platform bundling Postgres + Auth + Storage + an auto-generated Data API + Edge Functions. Strongest on RLS; weak on silo cost and on its free tier pausing.

## 1. When to choose Supabase over Neon

| Choose Supabase if… | Choose Neon if… |
|---|---|
| You want **one account** covering database, sign-in and file storage | You want an independent database and to pick auth and storage yourself |
| You accept paying $25/month from the start (Pro) to avoid pausing | You want a genuine $0 at P0 with no pausing to worry about |
| Multi-tenancy will be mostly **pool** (shared database, RLS) | You want to keep **cheap silos** as an option |

## 2. Pricing (verified 2026-09-11)

| Item | Free | Pro | Team |
|---|---|---|---|
| Fixed fee | $0 | **$25/month** | $599/month |
| Database | 500 MB (shared CPU, 500 MB RAM) | 8 GB/project, then $0.125/GB | |
| File storage | 1 GB | 100 GB, then $0.0213/GB | |
| Egress | 5 GB + 5 GB cached | Overage: $0.09/GB; cached $0.03/GB | |
| Monthly active users (Auth) | 50,000 | | |
| Active projects | **2** | | |
| Compute | Shared | $10/month credit (covers one Micro instance) | |
| **Pause on inactivity** | **After 1 week** | No | No |
| Backups | **None** | Daily, 7-day retention | |
| PITR | — | Add-on $100/month per 7 days of retention | |
| Spend cap | — | On by default | |

Compute add-ons (Pro/Team): Micro $10 · Small $15 · Medium $60 · Large $110 · XL $210 … up to 16XL $3,730/month.

### 2.1 Estimates for AmberX

| Scenario | ≈ / month |
|---|---:|
| P0 on Free | $0 — but the project pauses after 1 week unused and has **no backups** |
| P0 on Pro (Micro, within the 8 GB + 100 GB storage allowance) | **$25** (the $10 credit covers the Micro compute) |
| Each additional silo tenant as its own project | +$10 and up (Micro compute for the new project) |

## 3. Which cells it fits

| Cell | Fit | Notes |
|---|---|---|
| A — P0 | Good on Pro; tolerable on Free | Free: 1-week pause, no backups |
| B — dedicated enterprise | Good | A dedicated project, ~$25+/month |
| C — many headhunters | Excellent | Pool + RLS is its core strength |
| D — full SaaS | Good for pool, expensive for silo | Each silo customer needs a project with its own compute |

## 4. Pros and cons

| Pros | Cons |
|---|---|
| RLS deeply integrated with Auth (`auth.uid()`, JWT claims) | Free pauses after 1 week, no backups |
| Storage with RLS and signed URLs, same account | Silos are expensive (one compute per project) |
| Docker-based local dev CLI, close to production | The Data API auto-exposes the `public` schema — easy to leak data if misconfigured ([§5.3](#53-the-data-api--the-biggest-risk-for-amberx)) |
| Pro has a flat, predictable price with a default spend cap | The more you use Auth/Storage/Data API, the harder it is to leave |
| Singapore region | No Vietnam region |

## 5. Connecting and integrating

### 5.1 Creating projects and local development

```bash
npm i -g supabase            # or: brew install supabase/tap/supabase
supabase login
supabase init                # creates a supabase/ folder in the repo
supabase start               # runs the local stack in Docker (Postgres, Auth, Storage, Studio)
supabase migration new create_core_tables
# … put SQL from 04-postgres-implementation-guide into the new migration file …
supabase db reset            # rebuilds the local database from migrations + seed
supabase link --project-ref <project-ref>
supabase db push             # pushes migrations to the real project
```

Create projects in **Southeast Asia (Singapore)**. Two projects: one for production, one for dev/staging with synthetic data — for the same reason as Neon ([10 §5.5](10-neon.md#55-branching-and-env-1)): real data must not leave production.

### 5.2 Connection strings

Supabase offers two routes into Postgres:

| Route | For | Notes |
|---|---|---|
| **Direct** — `db.<project-ref>.supabase.co:5432` | Migrations, long-running jobs | **IPv6 only** by default. Machines/CI without IPv6 need the IPv4 add-on or the pooler |
| **Supavisor pooler** — transaction mode (port 6543) and session mode (port 5432) | The app | Supports IPv4. User looks like `postgres.<project-ref>` |

Copy the exact string from the dashboard's **Connect** button — pooler hostnames vary by region and across infrastructure upgrades. Transaction mode requires `set_config(…, true)` as in [04 §7.1](04-postgres-implementation-guide.md#71-tenant-context).

Create the five AmberX roles ([04 §2.2](04-postgres-implementation-guide.md#22-roles--one-role-per-access-path)) in the SQL editor or a migration. Never use the `postgres` or `service_role` roles in the app.

### 5.3 The Data API — the biggest risk for AmberX

Supabase auto-generates a REST/GraphQL API (PostgREST) for "exposed" schemas — `public` by default. Browser clients call it with the public **anon key**; at that point **RLS is the only barrier** between the internet and the data.

For AmberX this conflicts directly with `AC-1` ("the client never decides what a user may see") and `SPEC-PRIV-001`. Recommendations:

| Action | How |
|---|---|
| Turn off the Data API, or | Project Settings → Data API → off; or leave the *exposed schemas* list empty |
| If you must use it: expose only an `api` schema of pre-filtered views | **Never** expose `app`, `identity`, `audit` |
| Keep the `service_role` key nowhere but the server | This key bypasses RLS entirely |
| Reach the database from the server with per-role connection strings | Same as every other provider — [04 §12](04-postgres-implementation-guide.md#12-connections-and-pooling) |

A table created in an exposed schema with RLS forgotten = readable by anyone holding the anon key. Supabase warns about this in the dashboard (Security Advisor) — check it after every migration.

### 5.4 Auth (optional)

If you use Supabase Auth for sign-in:
- Store `organization_id` and `role` in the user's `app_metadata` (not user-editable).
- Use a **Custom Access Token Hook** to put those claims into the JWT.
- Server side: verify the JWT, read `organization_id` from the claim, then `set_config('app.current_org_id', …, true)` as usual.

This keeps the RLS design of [04 §7](04-postgres-implementation-guide.md#7-row-level-security) intact — Auth only issues identity; it is not where permissions are decided.

### 5.5 Storage

```ts
import { createClient } from "@supabase/supabase-js";

// Server side only
const supabase = createClient(process.env.SUPABASE_URL!, process.env.SUPABASE_SERVICE_ROLE_KEY!);

await supabase.storage
  .from("cv-originals")                                   // private bucket
  .upload(`org/${orgId}/raw/${rawCandidateId}.pdf.enc`, encryptedBytes, { upsert: false });
```

- **Private** bucket; the original CV is encrypted in the app before upload ([04 §5.1](04-postgres-implementation-guide.md#51-encrypt-in-the-application-not-in-sql)).
- `upsert: false` — never overwrite an original (the spec says immutable).
- Downloading originals: the server decrypts and streams, auditing first — see the trade-off with signed URLs in [40 §4](40-object-storage.md#4-file-encryption-vs-signed-urls--a-tension-to-know-about).

### 5.6 pgvector

Supabase's convention is to install extensions into the `extensions` schema:

```sql
CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA extensions;
-- when declaring columns: embedding extensions.vector(1024)
```

## 6. Backup and restore

| Plan | Included | AmberX adds |
|---|---|---|
| Free | **No backups** | Mandatory daily `pg_dump` (as in [10 §6](10-neon.md#6-backup-and-restore)) |
| Pro | Daily backups, 7-day retention | Still worth a `pg_dump` to a different account |
| Pro + PITR | $100/month per 7 days | Only when you truly need to-the-second recovery |

Backup retention must match the erasure policy ([04 §5.3](04-postgres-implementation-guide.md#53-a-limitation-to-know-backups-still-hold-wrapped-deks)).

## 7. Roadmap by stage

| Stage | On Supabase |
|---|---|
| **P0** | Free to try (accept pausing, back up yourself) → Pro once real data is involved |
| **P1** | Pro; watch the 8 GB allowance |
| **P1.5** | No infrastructure change; add RESTRICTIVE policies; roles in `app_metadata` |
| **Multi-tenant** | Pool inside the production project; RLS |
| **Customer needing a silo** | Its own project (~$25–35+/month), or a silo at another provider, same schema |

## 8. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Free project pauses, service stops | Use Pro for real data. Keeping a project "alive" with periodic queries sidesteps the policy and is fragile — not recommended |
| Data API exposes data | [§5.3](#53-the-data-api--the-biggest-risk-for-amberx): turn it off or expose only filtered views |
| Leaked `service_role` key | Server only, rotate periodically |
| Lock-in via Auth/Storage | Keep authorisation logic in RLS + the database; Auth only issues identity; access Storage through an S3-compatible adapter layer |

## 9. Setup checklist

- [ ] Two projects in Singapore: production and dev (synthetic data)
- [ ] Data API: off, or exposed schemas exclude `app`/`identity`/`audit`
- [ ] Five AmberX roles, schemas, RLS per [04](04-postgres-implementation-guide.md)
- [ ] `CREATE EXTENSION vector WITH SCHEMA extensions`
- [ ] Private bucket for CVs, app-side encryption, no upsert
- [ ] Security Advisor clean after every migration
- [ ] Backups: Pro, or a daily `pg_dump`
- [ ] `service_role` key only on the server

## 10. Sources

- Supabase pricing: <https://supabase.com/pricing> (verified 2026-09-11)
- Supabase docs — Row Level Security: <https://supabase.com/docs/guides/database/postgres/row-level-security>
- Supabase docs — pgvector: <https://supabase.com/docs/guides/database/extensions/pgvector>
