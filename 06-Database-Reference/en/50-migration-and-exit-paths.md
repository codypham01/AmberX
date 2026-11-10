# 50 — Migration and exit paths

**Principle:** any provider is acceptable as long as **the way out is always ready**. For AmberX the way out is: standard Postgres + a provider-neutral schema + a daily `pg_dump` + restore drills somewhere else.

Within roughly the last two years alone, providers have kept changing policy (Oracle halved its free tier, Render cut free databases from 90 to 30 days, MinIO dropped its community edition, AWS ended 12 months of free RDS for new accounts, Neon changed owners). A plan without an exit is a bet that this won't happen to you.

## 1. What moves and what doesn't

| Component | Portable? | Notes |
|---|---|---|
| Tables, data, indexes, constraints, triggers, RLS policies | **Yes** — all in `pg_dump` | Which is why all important logic lives in the database ([04](04-postgres-implementation-guide.md)) |
| Roles and passwords | No | Recreate at the target with the script in [04 §2.2](04-postgres-implementation-guide.md#22-roles--one-role-per-access-path) |
| GRANTs | Yes, but better re-applied from migrations | Dump with `--no-acl` then run `grants.sql` — avoids dragging provider-specific roles along |
| Extensions | Must be reinstalled at the target | Check `pgvector` version compatibility; HNSW indexes are rebuilt on restore |
| Object-storage files | Yes (S3-compatible) | `rclone` — [§4](#4-moving-object-storage) |
| Encryption keys (KEK in KMS) | Not directly | Re-wrap the DEKs with a new KEK — [§5](#5-moving-kms) |
| Branching (Neon), Auth/Storage/Data API (Supabase) | No | Use only for dev workflows, or wrap behind an adapter layer |

## 2. Lock-in risk by provider

| Provider | Level | Where you get tied |
|---|---|---|
| Neon | Low | The branching workflow; the HTTP serverless driver (swap drivers and done) |
| Supabase | Medium | `auth`, `storage` schemas; extensions in the `extensions` schema; clients using the Data API |
| RDS / Aurora / Azure / Google | Low | IAM auth; `rds_*`/`azure_*` roles in dumps if `--no-acl` isn't used |
| PlanetScale Postgres, Railway, Render | Low | Standard Postgres |
| Self-hosted | None | — |
| Nile | Medium–high | Tenant-aware schema following Nile's conventions |
| Turso, D1, TiDB, MongoDB | High | A different dialect/API — leaving means rewriting |

## 3. Moving a database between two Postgres providers

### 3.1 The simple way: dump / restore (a few minutes' pause)

Suits small databases — at single-user scale (a few hundred MB) it takes minutes.

```bash
# 1. Put the app in maintenance mode (stop writes)
# 2. Dump from the source
pg_dump "$SOURCE_URL" --format=custom --no-owner --no-acl --file=amberx.dump

# 3. Prepare the target: roles, schema owners, extensions (with the target provider's admin account)
psql "$TARGET_ADMIN_URL" -f 00-roles-and-extensions.sql

# 4. Restore as amberx_migrator so objects get the right owner
pg_restore --dbname="$TARGET_ADMIN_URL" --role=amberx_migrator --no-owner --no-acl --jobs=4 amberx.dump

# 5. Re-apply privileges from migrations
psql "$TARGET_ADMIN_URL" -f grants.sql

# 6. Verify: row counts per table on both sides, run the RLS + invariant tests (04 §7.5)
# 7. Point the 5 environment variables at the target, leave maintenance mode
```

### 3.2 The near-zero-downtime way: logical replication

```sql
-- At the source (Neon: enable logical replication in project settings first)
CREATE PUBLICATION amberx_all FOR ALL TABLES;

-- At the target: build the schema first with pg_dump --schema-only, then
CREATE SUBSCRIPTION amberx_move
  CONNECTION 'host=<source> dbname=amberx user=<replicator> password=<…> sslmode=require'
  PUBLICATION amberx_all;
```

Then: wait for the initial sync → stop writes for a few seconds → confirm lag = 0 → switch environment variables → `DROP SUBSCRIPTION`.

| Caveat | Detail |
|---|---|
| DDL isn't replicated | Freeze migrations during the move |
| Every table needs a primary key | Already true by design ([04 §3](04-postgres-implementation-guide.md#3-tenant-owned-tables)) |
| Sequences aren't replicated | No impact — AmberX uses UUIDs (rule T-6) |
| RLS at the target | The apply process runs as the subscription owner — use a provider role that may bypass RLS for this, or temporarily turn off `FORCE ROW LEVEL SECURITY` at the target during sync. **Turn it back on and run the RLS tests before cutover** |
| Triggers at the target | Ordinary triggers don't fire during replication apply (by default) — as intended; the source data is already valid |

### 3.3 Provider-specific traps

| Source/target | Trap |
|---|---|
| From Supabase | `vector` lives in the `extensions` schema → create an `extensions` schema at the target first, or change the column types; skip the `auth`, `storage` schemas if unused |
| To Azure | Add `vector` to `azure.extensions` **before** restoring |
| To RDS / Aurora | Dump with `--no-acl` to avoid pulling in `rds_*` roles; the target must have encryption at rest enabled at creation |
| From Neon | Enable logical replication in project settings if using §3.2 |

## 4. Moving object storage

```bash
# rclone with two configured S3-type remotes (e.g. r2 and s3)
rclone sync r2:amberx-files s3:amberx-files --checksum --progress
rclone check r2:amberx-files s3:amberx-files --one-way
```

Files are already encrypted with DEKs in the app ([40 §4](40-object-storage.md#4-file-encryption-vs-signed-urls--a-tension-to-know-about)) → moving is just copying bytes, no decryption needed. Moving one tenant: `rclone sync r2:amberx-files/org/<organization_id> …`.

## 5. Moving KMS

The data needs no re-encryption — only **re-wrapping the DEKs**:

```text
for each live identity.data_key row (wrapped_dek IS NOT NULL):
  dek         = old_KMS.Decrypt(wrapped_dek, context)
  new_wrapped = new_KMS.Encrypt(dek, context)
  UPDATE identity.data_key SET wrapped_dek = new_wrapped, kms_key_ref = <new KEK>
  wipe dek from memory
```

Run it as an audited job; keep the old KEK disabled (not deleted) until the last backup that depends on it expires.

## 6. AmberX's expected path

```text
P0            Neon Free (Singapore) + R2
  │           nightly pg_dump to R2 in a different account
  ▼
P1            Neon Launch (nothing changes but the plan)
  │
  ├──► Enterprise customer on AWS/Azure  → silo on RDS/Aurora/Azure, same schema (§3.1)
  ├──► Customer needing data in Vietnam  → self-hosted / Vietnamese cloud silo (13, 14 §6)
  └──► Whole SaaS must move              → logical replication (§3.2)
```

## 7. Exit drill — every quarter

1. Take the latest `pg_dump`.
2. Restore it into Postgres running in Docker on a local machine ([13 §4.1](13-self-hosted-postgres.md#41-dev-with-docker-compose)).
3. Run the RLS + invariant tests.
4. Record the restore time and every step that needed a manual fix.

Step 4 matters most: every manual fix is an undocumented dependency on the provider.

## 8. Sources

- PostgreSQL — `pg_dump`: <https://www.postgresql.org/docs/current/app-pgdump.html> · `pg_restore`: <https://www.postgresql.org/docs/current/app-pgrestore.html>
- PostgreSQL — Logical replication: <https://www.postgresql.org/docs/current/logical-replication.html>
- rclone — S3 providers (incl. Cloudflare R2): <https://rclone.org/s3/>
