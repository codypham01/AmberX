# 04 — Building Postgres for AmberX (common to every provider)

Everything in this file works the same on Neon, Supabase, RDS, Aurora, Azure, PlanetScale, a Vietnamese cloud or a self-hosted server. What differs between providers (creating a project, connection strings, poolers, backups) lives in each provider's own file.

**Guiding principle:** any invariant the spec calls "must" is enforced by the database itself, not by application code remembering to check.

> The SQL below is **reference material** written against [02-data-model-spec](../../02-BA-Specification/02-data-model-spec.md) — not yet a runnable migration. When coding, turn it into migration files and run them against a dev database first.

---

## 1. Version and extensions

| Item | Recommendation | Notes |
|---|---|---|
| Postgres version | **17** (or 18 if every environment offers it) | Keep dev, staging and production on the same major version. PG 18 ships `uuidv7()` — time-ordered IDs, more compact indexes than `gen_random_uuid()` |
| `vector` (pgvector) | Required | Semantic search — [§8](#8-vector-search-with-pgvector) |
| `pgcrypto` | Optional | Only for `digest()`/checksums. **Not** for encrypting PII — see [§5](#5-identity-store-c1-and-encryption) |
| `pg_stat_statements` | Recommended | Find slow queries. Enabled by most providers |
| `pg_partman` | Later | Only when partitioning is needed — [§9](#9-retention-and-deletion) |

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

## 2. Schemas and roles

### 2.1 Four schemas matching the data classes

| Schema | Holds | Class | Who may enter |
|---|---|---|---|
| `app` | Requisitions, criteria, candidates (professional profile), AI analyses, scores, decisions, pipeline, job queue | C2, C3 | `amberx_app`, `amberx_ai_worker` (restricted) |
| `identity` | Encrypted candidate identity, data keys | **C1** | **Only** `amberx_identity` |
| `audit` | `audit_entry`, `privacy_processing_record` | C4 | `amberx_app` INSERT + SELECT only |
| `public` | Unused | — | Default privileges revoked |

### 2.2 Roles — one role per access path

```sql
-- Run once with the provider's admin account (e.g. neondb_owner, postgres).
-- Set passwords via the console / secret manager — NEVER put passwords in migration files.

CREATE ROLE amberx_migrator  LOGIN;   -- owns every object; used only by CI migrations
CREATE ROLE amberx_app       LOGIN;   -- API + regular workers; always subject to RLS
CREATE ROLE amberx_ai_worker LOGIN;   -- the AI path; can never read identity (SPEC-PRIV-001)
CREATE ROLE amberx_identity  LOGIN;   -- identity service; the only role allowed into the identity schema
CREATE ROLE amberx_retention LOGIN;   -- retention/erasure job

CREATE SCHEMA app      AUTHORIZATION amberx_migrator;
CREATE SCHEMA identity AUTHORIZATION amberx_migrator;
CREATE SCHEMA audit    AUTHORIZATION amberx_migrator;

REVOKE ALL ON SCHEMA public FROM PUBLIC;

GRANT USAGE ON SCHEMA app   TO amberx_app, amberx_ai_worker, amberx_retention;
GRANT USAGE ON SCHEMA audit TO amberx_app, amberx_ai_worker, amberx_retention;
GRANT USAGE ON SCHEMA identity TO amberx_identity, amberx_retention;
-- amberx_app and amberx_ai_worker have NO USAGE on identity:
-- a stray SELECT against identity fails with a permission error instead of returning data.
```

**Don't use `ALTER DEFAULT PRIVILEGES` to hand out `UPDATE`/`DELETE` wholesale.** Each migration that creates a table grants privileges on that table explicitly — many AmberX tables have special rules (append-only, immutable columns) that default grants would silently defeat.

### 2.3 Mapping roles to the architecture

| Component ([01 §2](../../02-BA-Specification/01-functional-architecture-overview.md)) | Database role |
|---|---|
| API, Document Intake, Scoring Engine, Decision & Audit, Batch Orchestrator | `amberx_app` |
| Claude Connector, AI Response Validator | `amberx_ai_worker` — only `SELECT` on `ai_cv`, `requisition`, `criterion`; `INSERT` on `ai_analysis` |
| Re-identification at display, erasure | `amberx_identity` |
| Daily retention job | `amberx_retention` |
| CI migrations | `amberx_migrator` |

## 3. Tenant-owned tables

The pattern for **every** table holding customer data (rules T-1 to T-7 in [01 §3](01-tenancy-and-user-models.md#3-designing-to-run-in-all-four-cells)):
- `organization_id uuid NOT NULL`
- primary key `(organization_id, <id>)`
- foreign keys always include `organization_id`
- enums stored as `text` + `CHECK` (easier to add/remove values than Postgres `ENUM` types)

```sql
CREATE TABLE app.organization (
  organization_id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name                     text NOT NULL,
  default_locale           text NOT NULL DEFAULT 'vi' CHECK (default_locale IN ('en','vi')),
  data_region              text NOT NULL,
  retention_days_candidate integer NOT NULL DEFAULT 365
                           CHECK (retention_days_candidate BETWEEN 30 AND 3650),
  created_at               timestamptz NOT NULL DEFAULT now()
);

-- "user" is an SQL keyword, hence app_user
CREATE TABLE app.app_user (
  organization_id uuid NOT NULL REFERENCES app.organization,
  user_id         uuid NOT NULL DEFAULT gen_random_uuid(),
  display_name    text NOT NULL,
  email           text NOT NULL,
  role            text NOT NULL CHECK (role IN ('recruiter','ta','hr','head_ta','admin')),
  status          text NOT NULL DEFAULT 'active' CHECK (status IN ('active','suspended','disabled')),
  last_login_at   timestamptz,
  PRIMARY KEY (organization_id, user_id),
  UNIQUE (organization_id, email)
);

CREATE TABLE app.location_reference (   -- global reference data, not tenant-owned: no RLS, read-only to amberx_app
  location_id    text PRIMARY KEY,         -- 'VN-HCM'
  country_code   char(2) NOT NULL,
  admin_unit     text NOT NULL,            -- current first-level unit (Vietnam after 2025-07-01: 34 units)
  city_label_vi  text NOT NULL,
  city_label_en  text NOT NULL,
  macro_region   text,                     -- 'north' / 'central' / 'south'
  market         text,
  aliases        text[] NOT NULL DEFAULT '{}',
  legacy_units   jsonb NOT NULL DEFAULT '[]',   -- [{"name":"Bình Dương","valid_to":"2025-06-30"}]
  effective_from date,
  effective_to   date
);

CREATE TABLE app.requisition (
  organization_id  uuid NOT NULL REFERENCES app.organization,
  requisition_id   uuid NOT NULL DEFAULT gen_random_uuid(),
  owner_user_id    uuid NOT NULL,
  title            text NOT NULL,
  status           text NOT NULL DEFAULT 'draft'
                   CHECK (status IN ('draft','active','on_hold','closed')),
  criteria_version integer NOT NULL DEFAULT 1 CHECK (criteria_version >= 1),
  -- posting metadata (spec 14 §4.3): capture from P0, cannot be back-filled
  location_id      text REFERENCES app.location_reference,   -- job-location lens
  work_mode        text NOT NULL DEFAULT 'not_stated'
                   CHECK (work_mode IN ('onsite','hybrid','remote','not_stated')),
  posted_at        timestamptz,                               -- distinct from opened_at
  posting_channels text[] NOT NULL DEFAULT '{}',
  intake_completeness text NOT NULL DEFAULT 'unknown'
                   CHECK (intake_completeness IN ('all_applicants','pre_screened','unknown')),
  opened_at        timestamptz,
  closed_at        timestamptz,
  created_at       timestamptz NOT NULL DEFAULT now(),
  updated_at       timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (organization_id, requisition_id),
  FOREIGN KEY (organization_id, owner_user_id)
    REFERENCES app.app_user (organization_id, user_id)
);

CREATE TABLE app.criterion (
  organization_id   uuid NOT NULL,
  criterion_id      uuid NOT NULL DEFAULT gen_random_uuid(),
  requisition_id    uuid NOT NULL,
  criteria_version  integer NOT NULL,
  name              text NOT NULL,
  metric_type       text NOT NULL CHECK (metric_type IN ('experience','technical_skills','industry',
                      'education','certification','location','language','soft_skills','custom')),
  classification    text NOT NULL CHECK (classification IN ('mandatory','preferred','optional')),
  weight_pct        numeric(5,2) NOT NULL CHECK (weight_pct BETWEEN 0 AND 100),
  expected_value    jsonb,
  evidence_required boolean NOT NULL DEFAULT false,
  display_order     integer NOT NULL,
  PRIMARY KEY (organization_id, criterion_id),
  FOREIGN KEY (organization_id, requisition_id)
    REFERENCES app.requisition (organization_id, requisition_id)
);
CREATE INDEX criterion_by_version ON app.criterion (organization_id, requisition_id, criteria_version);

CREATE TABLE app.candidate (
  organization_id      uuid NOT NULL REFERENCES app.organization,
  candidate_id         uuid NOT NULL DEFAULT gen_random_uuid(),
  candidate_code       text NOT NULL,        -- 'CAND-000123' for display, unique within the organisation
  professional_profile jsonb NOT NULL,
  location_id          text REFERENCES app.location_reference,  -- candidate-location lens; city level only, never place of origin
  relocation_willingness text NOT NULL DEFAULT 'not_stated'
                       CHECK (relocation_willingness IN ('yes','no','conditional','not_stated')),  -- cv_explicit only, never inferred
  field_conflicts      jsonb NOT NULL DEFAULT '[]',
  dedup_status         text NOT NULL DEFAULT 'unreviewed'
                       CHECK (dedup_status IN ('unreviewed','merged','kept_separate')),
  last_activity_at     timestamptz NOT NULL DEFAULT now(),   -- retention clock
  created_at           timestamptz NOT NULL DEFAULT now(),
  updated_at           timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (organization_id, candidate_id),
  UNIQUE (organization_id, candidate_code)
);
```

**Deliberate difference from the spec:** `candidate` does **not** hold an `identity_ref`. Identity is looked up by `(organization_id, candidate_id)` from the `identity` side. The `app` schema therefore contains no pointer into C1 at all — the `amberx_app` role has nothing to follow.

### 3.1 Per-organisation display codes (`CAND-000123`)

```sql
CREATE TABLE app.org_counter (
  organization_id uuid NOT NULL REFERENCES app.organization,
  counter_name    text NOT NULL,
  value           bigint NOT NULL DEFAULT 0,
  PRIMARY KEY (organization_id, counter_name)
);

-- Next number — UPDATE locks the row, so it is safe with parallel workers
UPDATE app.org_counter
SET value = value + 1
WHERE organization_id = app.current_org() AND counter_name = 'candidate'
RETURNING 'CAND-' || lpad(value::text, 6, '0') AS candidate_code;
```

No global `SEQUENCE`: it would expose the total candidate count across all customers, and it can't be split out when a tenant moves to a silo.

## 4. Invariants enforced by the database

### 4.1 `INV-CRIT-01` — a version's weights sum to 100

A **deferrable** constraint trigger: checked at the end of the transaction, so several criteria can be edited in one save without being blocked midway.

```sql
CREATE FUNCTION app.enforce_weight_sum() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  r     app.criterion;
  total numeric;
BEGIN
  IF TG_OP = 'DELETE' THEN r := OLD; ELSE r := NEW; END IF;

  SELECT COALESCE(SUM(weight_pct), 0) INTO total
  FROM app.criterion
  WHERE organization_id  = r.organization_id
    AND requisition_id   = r.requisition_id
    AND criteria_version = r.criteria_version;

  -- total = 0 means the whole version was deleted; otherwise it must be exactly 100
  IF total <> 0 AND total <> 100 THEN
    RAISE EXCEPTION 'INV-CRIT-01: criteria_version % of requisition % sums to %',
      r.criteria_version, r.requisition_id, total
      USING ERRCODE = 'check_violation';
  END IF;
  RETURN NULL;
END $$;

CREATE CONSTRAINT TRIGGER criterion_weight_sum
  AFTER INSERT OR UPDATE OR DELETE ON app.criterion
  DEFERRABLE INITIALLY DEFERRED
  FOR EACH ROW EXECUTE FUNCTION app.enforce_weight_sum();
```

Two notes:
- **Versions are immutable.** Changing configuration = `INSERT` a new set of criteria with `criteria_version + 1`, never `UPDATE` an old version (§8 of [03](../../02-BA-Specification/03-scoring-and-weighting-engine-spec.md)). Don't grant `UPDATE (criteria_version, requisition_id)` to the app.
- **Two people editing at once** (P1.5): open the transaction with `SELECT … FROM app.requisition WHERE … FOR UPDATE` to queue configuration saves for the same requisition.

### 4.2 `INV-SCORE-01` — `overall_score` is never overwritten

Column-level privileges: the app may update only `override` and `is_stale`, never the score.

```sql
CREATE TABLE app.match_score (
  organization_id           uuid NOT NULL,
  match_score_id            uuid NOT NULL DEFAULT gen_random_uuid(),
  requisition_id            uuid NOT NULL,
  candidate_id              uuid NOT NULL,
  criteria_version          integer NOT NULL,
  scoring_template_snapshot jsonb NOT NULL,
  overall_score             numeric(5,2) NOT NULL CHECK (overall_score BETWEEN 0 AND 100),
  band                      text NOT NULL CHECK (band IN ('excellent','strong','good','moderate','low')),
  mandatory_status          text NOT NULL CHECK (mandatory_status IN
                              ('passed','failed_hard','failed_penalty','warning','unknown')),
  confidence_score          numeric(5,2) NOT NULL CHECK (confidence_score BETWEEN 0 AND 100),
  evidence_coverage_pct     numeric(5,2) NOT NULL CHECK (evidence_coverage_pct BETWEEN 0 AND 100),
  is_stale                  boolean NOT NULL DEFAULT false,
  ai_analysis_id            uuid NOT NULL,
  engine_version            text NOT NULL,
  override                  jsonb,       -- {value, reason, user_id, timestamp}
  computed_at               timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (organization_id, match_score_id),
  UNIQUE (organization_id, requisition_id, candidate_id, criteria_version),
  FOREIGN KEY (organization_id, requisition_id) REFERENCES app.requisition (organization_id, requisition_id),
  FOREIGN KEY (organization_id, candidate_id)   REFERENCES app.candidate   (organization_id, candidate_id)
);

GRANT SELECT, INSERT              ON app.match_score TO amberx_app;
GRANT UPDATE (override, is_stale) ON app.match_score TO amberx_app;
```

Rescoring under a new version = a new row (the unique key includes `criteria_version`), so there is no legitimate reason to `UPDATE overall_score`.

### 4.3 Append-only table: `pipeline_event`

`INV-PIPE-01`: insert only; a correction is a new event with `metadata.corrects_event_id`. The one exception the spec allows: the retention job replaces `candidate_id` with an irreversible surrogate ([02 §10](../../02-BA-Specification/02-data-model-spec.md)).

```sql
CREATE TABLE app.pipeline_event (
  organization_id     uuid NOT NULL,
  pipeline_event_id   uuid NOT NULL DEFAULT gen_random_uuid(),
  requisition_id      uuid NOT NULL,
  candidate_id        uuid NOT NULL,   -- deliberately NO FK to candidate: must survive erasure
  stage               text NOT NULL CHECK (stage IN ('cv_received','screened','shortlisted',
                        'interviewed','offered','accepted','onboarded','rejected','withdrawn')),
  occurred_at         timestamptz NOT NULL,
  recorded_at         timestamptz NOT NULL DEFAULT now(),
  recorded_by_user_id uuid,
  source              text NOT NULL CHECK (source IN ('system','manual','ats_import')),
  external_ref        text,
  metadata            jsonb,
  PRIMARY KEY (organization_id, pipeline_event_id),
  FOREIGN KEY (organization_id, requisition_id) REFERENCES app.requisition (organization_id, requisition_id)
);

GRANT SELECT, INSERT ON app.pipeline_event TO amberx_app;
GRANT UPDATE (candidate_id) ON app.pipeline_event TO amberx_retention;  -- anonymisation only
```

## 5. Identity store (C1) and encryption

### 5.1 Encrypt in the application, not in SQL

pgcrypto's `pgp_sym_encrypt(data, key)` takes the key **inside the SQL statement** — the key ends up in query logs, `pg_stat_statements` and the provider's "query insights" tooling. That violates `K-3` (no raw key material exposed at the infrastructure logging layer) and `PRO-5`.

Use **envelope encryption** in the application layer:

```text
KMS (AWS KMS / GCP KMS / Azure Key Vault)
  └── KEK — master key, never leaves the KMS
        │  wrap / unwrap
        ▼
      DEK — one key per candidate (AES-256-GCM)
        │  stored wrapped in identity.data_key
        ▼
      Encrypts: the C1 fields in identity.candidate_identity
                + the original CV file before it is uploaded to object storage
```

**Why one DEK per candidate:** erasing a candidate = destroying their DEK → every copy of data encrypted with it (in the database, in object storage, in an export that already left the building) becomes unreadable. This is exactly the "cryptographic erasure" that `K-2` and [02 §10](../../02-BA-Specification/02-data-model-spec.md) require.

### 5.2 Tables

```sql
CREATE TABLE identity.data_key (
  organization_id uuid NOT NULL,
  key_id          uuid NOT NULL DEFAULT gen_random_uuid(),
  candidate_id    uuid NOT NULL,
  wrapped_dek     bytea,               -- NULL once destroyed
  kms_key_ref     text NOT NULL,       -- KEK ID/ARN
  created_at      timestamptz NOT NULL DEFAULT now(),
  destroyed_at    timestamptz,
  PRIMARY KEY (organization_id, key_id),
  UNIQUE (organization_id, candidate_id),
  CHECK ((wrapped_dek IS NULL) = (destroyed_at IS NOT NULL))
);

CREATE TABLE identity.candidate_identity (
  organization_id    uuid NOT NULL,
  identity_id        uuid NOT NULL DEFAULT gen_random_uuid(),
  candidate_id       uuid NOT NULL,
  key_id             uuid NOT NULL,
  full_name_enc      bytea NOT NULL,
  contact_enc        bytea,
  address_enc        bytea,
  social_urls_enc    bytea,
  dob_enc            bytea,
  government_ids_enc bytea,
  photo_ref          jsonb,
  created_at         timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (organization_id, identity_id),
  UNIQUE (organization_id, candidate_id),
  FOREIGN KEY (organization_id, key_id)       REFERENCES identity.data_key (organization_id, key_id),
  FOREIGN KEY (organization_id, candidate_id) REFERENCES app.candidate (organization_id, candidate_id)
);

GRANT SELECT, INSERT, DELETE ON identity.candidate_identity TO amberx_identity, amberx_retention;
GRANT SELECT, INSERT         ON identity.data_key           TO amberx_identity;
GRANT SELECT, UPDATE (wrapped_dek, destroyed_at) ON identity.data_key TO amberx_retention;
```

### 5.3 A limitation to know: backups still hold wrapped DEKs

Database backups contain `wrapped_dek` too. Restoring an old backup while the KEK is still alive makes erased data readable again. Two ways to handle this — pick one and **write it into the backup policy** (`RET-2` requires erasure "including backups per the documented backup-expiry policy"):

| Approach | What it means | Trade-off |
|---|---|---|
| **Bound backup retention** (recommended for P0) | Backups/PITR are kept at most N days (e.g. 7–30). Erasure counts as complete when the last backup containing the data expires | Simple; the N days must be stated in the completion record |
| **Keep keys outside the database** | `data_key` lives in a separate store with a much shorter backup policy than the database | More complex; worth it when an enterprise customer asks |

### 5.4 When to move the identity store to its own instance

At P0, **same database, different schema, different role** is enough for `K-2` (the separate key is the DEK/KEK, not a separate instance). Split out when:
- a customer requires identity data in Vietnam while the rest stays in Singapore ([60](60-compliance-and-data-residency.md)), or
- physical separation must be demonstrated contractually.

Because code reaches identity only through `amberx_identity` with its own connection string (`IDENTITY_DATABASE_URL`), moving it to another instance is an environment-variable change. The one exception: the foreign key `identity.candidate_identity → app.candidate` must be dropped when split (no cross-database FKs) and replaced by a check in the service.

## 6. Append-only audit

`INV-AUDIT-01`: never updated, never deleted. Enforce with **both privileges and triggers** — privileges stop the app; the trigger stops even higher-privileged roles making a mistake.

```sql
CREATE TABLE audit.audit_entry (
  organization_id uuid NOT NULL,
  audit_id        uuid NOT NULL DEFAULT gen_random_uuid(),
  actor_user_id   uuid,
  actor_system    text,
  event_type      text NOT NULL,
  subject_type    text NOT NULL,
  subject_id      text NOT NULL,
  before_value    jsonb,        -- PII-free representations only (AU-3)
  after_value     jsonb,
  context         jsonb NOT NULL DEFAULT '{}',
  occurred_at     timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (organization_id, audit_id),
  CHECK (actor_user_id IS NOT NULL OR actor_system IS NOT NULL)
);

GRANT SELECT, INSERT ON audit.audit_entry TO amberx_app, amberx_ai_worker, amberx_retention;

CREATE FUNCTION audit.reject_mutation() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'INV-AUDIT-01: % on %.% is not allowed (append-only)',
    TG_OP, TG_TABLE_SCHEMA, TG_TABLE_NAME;
END $$;

CREATE TRIGGER audit_entry_no_update_delete
  BEFORE UPDATE OR DELETE ON audit.audit_entry
  FOR EACH ROW EXECUTE FUNCTION audit.reject_mutation();

-- TRUNCATE does not fire row-level triggers — it needs a statement-level trigger
CREATE TRIGGER audit_entry_no_truncate
  BEFORE TRUNCATE ON audit.audit_entry
  FOR EACH STATEMENT EXECUTE FUNCTION audit.reject_mutation();
```

Apply the same to `audit.privacy_processing_record`.

**Long-term archiving:** when old audit data needs cheaper storage, export it to object storage (Parquet/JSONL with checksums) and only then remove it from the database through an audited maintenance operation — never an app `DELETE`. Once the audit table is big enough to need this, partition by month and `DETACH PARTITION` is the cleanest route.

**Optional (P1+): tamper evidence with a hash chain** — each row stores `hash(previous row ‖ this row's content)`, so editing an old row breaks the chain. Useful when a customer asks for proof that audit has not been altered.

## 7. Row-Level Security

### 7.1 Tenant context

```sql
-- No missing_ok argument: if context was never set, the query ERRORS instead of returning nothing.
-- An error is noticed immediately; an empty result looks like "no data".
CREATE FUNCTION app.current_org() RETURNS uuid
LANGUAGE sql STABLE AS $$
  SELECT current_setting('app.current_org_id')::uuid
$$;
```

Every application transaction:

```sql
BEGIN;
SELECT set_config('app.current_org_id', '6f1c…-org-uuid', true);  -- true = this transaction only
-- … queries …
COMMIT;
```

The `true` argument matters: context dies with the transaction, so a connection returned to the pool never carries the previous request's tenant. This is what makes transaction-mode poolers (Neon, Supabase Supavisor, PgBouncer) safe to use.

### 7.2 Policies

```sql
ALTER TABLE app.requisition ENABLE ROW LEVEL SECURITY;
ALTER TABLE app.requisition FORCE  ROW LEVEL SECURITY;   -- applies to the owner as well

CREATE POLICY tenant_isolation ON app.requisition
  USING      (organization_id = (SELECT app.current_org()))
  WITH CHECK (organization_id = (SELECT app.current_org()));
```

- Repeat for **every** table in `app`, `identity`, `audit`. Add a migration check: any table with an `organization_id` column but without RLS fails CI.
- `(SELECT app.current_org())` rather than a bare call: the planner evaluates it once per query instead of once per row.
- `WITH CHECK` blocks writing rows carrying another organisation's `organization_id`.

### 7.3 Authorisation within an organisation (P1.5 — not needed at P0)

With multiple users, add **RESTRICTIVE** policies (ANDed with the tenant policy) for `AC-2`:

```sql
CREATE POLICY recruiter_sees_own ON app.requisition AS RESTRICTIVE
  USING (
    current_setting('app.current_role') <> 'recruiter'
    OR owner_user_id = current_setting('app.current_user_id')::uuid
  );
```

The app sets `app.current_role` and `app.current_user_id` alongside `app.current_org_id`. At P0 this policy is not created — a single `admin` account doesn't need it. Adding it later touches no schema.

### 7.4 Where RLS is silently bypassed

| Where | Why | Fix |
|---|---|---|
| **Plain views** | Views run with the owner's privileges → bypass the caller's RLS | `CREATE VIEW … WITH (security_invoker = true)` (PG 15+) |
| **Materialized views** | No RLS support; refreshed with owner privileges → contain every tenant's data | Don't use them for tenant data; use aggregate tables with `organization_id` + RLS ([§10](#10-analytics-store)) |
| **`SECURITY DEFINER` functions** | Run with the owner's privileges | Avoid; if unavoidable, filter `organization_id` inside and pin `search_path` |
| **Roles with `BYPASSRLS` or superuser** | Skip all policies | The app never connects with these roles |
| **Foreign-key checks** | FK checks ignore RLS (by Postgres design) | Not a read leak, but the reason FKs must include `organization_id` (rule T-2) |

### 7.5 Isolation tests — run in CI

```sql
-- Setup: two organisations A and B, each with requisitions
SET ROLE amberx_app;

BEGIN;
SELECT set_config('app.current_org_id', :'org_a', true);
SELECT count(*) FROM app.requisition WHERE organization_id = :'org_b';   -- expect: 0
INSERT INTO app.requisition (organization_id, owner_user_id, title)
VALUES (:'org_b', :'user_b', 'cross-tenant write');                      -- expect: ERROR (WITH CHECK)
ROLLBACK;

BEGIN;
SELECT count(*) FROM app.requisition;                                    -- expect: ERROR (no context set)
ROLLBACK;
```

## 8. Vector search with pgvector

### 8.1 Where the embedding lives

On `app.ai_cv` — **not** on `candidate`:
- the embedding must be computed from the **anonymised view** (`ai_cv.content`), never the original CV, or the vector encodes PII too;
- deleting `ai_cv` under retention/erasure takes the embedding with it — nothing separate to remember.

```sql
ALTER TABLE app.ai_cv ADD COLUMN embedding vector(1024);   -- dimensions = the embedding model's dimensions

CREATE INDEX ai_cv_embedding_hnsw ON app.ai_cv
  USING hnsw (embedding vector_cosine_ops);
```

### 8.2 Querying within one tenant

```sql
BEGIN;
SELECT set_config('app.current_org_id', :'org_id', true);
SET LOCAL hnsw.ef_search = 100;
SET LOCAL hnsw.iterative_scan = relaxed_order;   -- pgvector ≥ 0.8

SELECT candidate_id, embedding <=> :'jd_embedding' AS distance
FROM app.ai_cv
ORDER BY embedding <=> :'jd_embedding'
LIMIT 20;
COMMIT;
```

- RLS adds the `organization_id` condition automatically — similarity search **never** returns another organisation's candidates. This is how the "tenant-isolated by default" position in [`05-Product-Strategy/01` §5](../../05-Product-Strategy/01-own-data-asset-and-vector-search.md) is met.
- The HNSW index is shared across tenants; with a filter, HNSW can return too few results. `iterative_scan` (pgvector 0.8+) keeps scanning until `LIMIT` is filled. Check the provider's pgvector version: `SELECT extversion FROM pg_extension WHERE extname = 'vector';`
- Use `SET LOCAL` (not `SET`) to stay safe with transaction-mode poolers.

### 8.3 Limits to know

| Limit | Value |
|---|---|
| Max dimensions with an HNSW index on `vector` | 2,000 |
| With `halfvec` (float16) | 4,000 |
| Operators | `<=>` cosine · `<->` L2 · `<#>` (negative) inner product |

Choosing an embedding model while keeping it behind the Privacy Gate: [30-vector-search-options.md](30-vector-search-options.md).

## 9. Retention and deletion

### 9.1 Daily retention job

Runs as `amberx_retention`, **looping over organisations and setting tenant context for each** — RLS still applies; no RLS-bypassing role is needed.

> **Important — new law:** under the recruitment provision of Vietnam's 2025 Personal Data Protection Law, data of candidates who are **not hired** must be deleted unless otherwise agreed. The "expired" condition below must therefore combine **events** (requisition closed, candidate rejected, consent withdrawn) with a `candidate_consent` table — `retention_days_candidate` is only an upper bound. Details and SQL: [60 §4](60-compliance-and-data-residency.md#4-proposed-data-model-changes).

```text
for each organization:
  set_config('app.current_org_id', org.organization_id, true)
  expired = candidates where last_activity_at < now() - org.retention_days_candidate
  for each expired candidate → run the erasure procedure (below)
```

The erasure procedure (shared by retention and candidate erasure requests — `RET-2`), in **one transaction** per candidate:

| Step | Operation | Data |
|---|---|---|
| 1 | `UPDATE identity.data_key SET wrapped_dek = NULL, destroyed_at = now()` | Destroy the DEK → every encrypted copy for this candidate becomes noise |
| 2 | `DELETE FROM identity.candidate_identity` | C1 |
| 3 | `DELETE` `score_breakdown_item`, `match_score`, `ai_analysis`, `ai_cv`, `raw_candidate`, `candidate_decision` | C2, C3 |
| 4 | `UPDATE app.pipeline_event SET candidate_id = <one fresh UUID for this candidate>` | Keeps funnel counts, severs the link to the person |
| 5 | Delete (or keep as aggregate) `candidate` | C2 |
| 6 | Schedule deletion of object-storage files (lifecycle rule or job) | Original files (already useless since step 1) |
| 7 | `INSERT audit.audit_entry` event `candidate_deleted` | C4 — no PII values |

Step 4 uses **the same** replacement UUID for all of that candidate's events, so the funnel still counts "one person passing through N stages" correctly.

### 9.2 Do you need partitioning?

**At P0: no.** `DELETE` and let autovacuum reclaim the space — tables stop growing and settle at the retention level (see the estimate in [00 §4.3](00-amberx-data-requirements.md#43-under-single-user-usage)).

**Correcting earlier advice:** "partition by month and `DROP PARTITION` on expiry" only holds when *every row in a partition expires at the same time*. That is true in a silo database (one organisation, one retention setting) but **false in a pool** where organisation A keeps 180 days and organisation B keeps 365 — the March partition still holds B's rows that must not be deleted yet.

When and how:

| Situation | Approach |
|---|---|
| Table < a few million rows | No partitioning. `DELETE` + autovacuum |
| Silo database (one organisation), large table | `RANGE (created_at)` monthly partitions, `DROP PARTITION` on expiry |
| Pool database, large table | Collapse retention into a few fixed classes (e.g. 180 / 365 days) and partition `LIST (retention_class)` + `RANGE (created_at)`; or keep deleting in small batches |
| Returning space to the provider after a big purge | `pg_repack` if the provider supports it; avoid `VACUUM FULL` on live tables (it locks the table) |

Prepare from the start (cheap): every large table has `created_at timestamptz NOT NULL`; avoid other tables pointing foreign keys *into* large tables (partitioning makes inbound FKs more complex).

## 10. Analytics store

At P0 **don't split** out an analytics store. Inside the same database:

| Need | Approach | Tenant note |
|---|---|---|
| Funnel and conversion queries on small data | Plain views `WITH (security_invoker = true)` | RLS applies through the view |
| Dashboards that must be fast | Aggregate table `app.metric_daily (organization_id, day, metric, value)` refreshed by a job | Has `organization_id` + RLS like any other table |
| **Don't** | Materialized views for tenant data | No RLS ([§7.4](#74-where-rls-is-silently-bypassed)) |

Move to a separate store (ClickHouse, BigQuery, DuckDB over Parquet…) only when analytics queries start slowing down screening. When you do, `INV-IDENT-01` still applies: no column of `identity` may cross over.

### 10.1 Talent supply, JD effectiveness & CV signal tables (spec 14, 15)

No new store: three more tenant tables plus aggregate rows in `app.metric_daily`. Supply and CV-signal metrics are plain SQL over `candidate.location_id`, `cv_signal_snapshot`, `match_score` and `pipeline_event`; no AI call.

```sql
CREATE TABLE app.jd_feature_snapshot (
  organization_id   uuid NOT NULL,
  jd_feature_snapshot_id uuid NOT NULL DEFAULT gen_random_uuid(),
  jd_document_id    uuid NOT NULL,
  version           integer NOT NULL,
  feature_extractor_version text NOT NULL,
  features          jsonb NOT NULL,      -- word_count, mandatory_requirement_count, salary_disclosed, ...
  jd_check_results  jsonb NOT NULL DEFAULT '[]',  -- [{check_id, severity, acknowledged, acknowledged_reason}]
  computed_at       timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (organization_id, jd_feature_snapshot_id),
  UNIQUE (organization_id, jd_document_id, version)
);

CREATE TABLE app.market_benchmark (    -- admin-curated, never scraped, never joined into own-data metrics
  organization_id uuid NOT NULL REFERENCES app.organization,
  benchmark_id    uuid NOT NULL DEFAULT gen_random_uuid(),
  metric          text NOT NULL,
  dimensions      jsonb NOT NULL DEFAULT '{}',
  value           numeric NOT NULL,
  unit            text,
  period          text NOT NULL,
  source_name     text NOT NULL,
  source_url      text,
  reliability     text NOT NULL CHECK (reliability IN ('platform_data','survey','secondary')),
  retrieved_at    date NOT NULL,
  curated_by      uuid NOT NULL,
  PRIMARY KEY (organization_id, benchmark_id)
);

CREATE TABLE app.cv_signal_snapshot (  -- spec 15 §4.1; written at score time; never read by scoring code
  organization_id  uuid NOT NULL,
  cv_signal_snapshot_id uuid NOT NULL DEFAULT gen_random_uuid(),
  candidate_id     uuid NOT NULL,
  requisition_id   uuid NOT NULL,
  match_score_id   uuid NOT NULL,
  signal_extractor_version text NOT NULL,
  signals          jsonb NOT NULL,      -- content + presentation signals
  proxy_signals    jsonb NOT NULL DEFAULT '{}',  -- gap, photo detected, employer/school tier
  computed_at      timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (organization_id, cv_signal_snapshot_id),
  UNIQUE (organization_id, match_score_id),
  FOREIGN KEY (organization_id, candidate_id) REFERENCES app.candidate (organization_id, candidate_id) ON DELETE CASCADE
);
REVOKE SELECT (proxy_signals) ON app.cv_signal_snapshot FROM amberx_app;  -- fairness view reads it through its own role
```

`cv_signal_snapshot` (spec 15) follows the same pattern: one row per `match_score`, erased with the candidate (`ON DELETE CASCADE`). Its `proxy_signals` column is not readable by the ordinary app role: grant column-level `SELECT` only to the fairness-view role. Note that a column `REVOKE` only works if the table-level `SELECT` grant to `amberx_app` is replaced by column-level grants.

All three carry `organization_id` + RLS like every tenant table. At P0, `supply_configuration` fits as one `jsonb` column on `app.organization`. Cells below `min_cell_size` (default 5) are suppressed in the query layer, not only in the UI.

## 11. Migrations

| Recommendation | Reason |
|---|---|
| **Plain SQL migration files**, numbered in order | RLS policies, triggers, column privileges, constraint triggers — ORMs model these poorly or not at all |
| Lightweight tools: `dbmate`, `sqitch`, `Flyway`, `Atlas` | Work with any Postgres, not tied to a language |
| Use an ORM (Drizzle, Prisma, SQLAlchemy) for **queries**, not for **schema** | If you do use ORM migrations, you still need hand-written SQL for policies/triggers/grants |
| Run as `amberx_migrator` over a **direct connection**, not through the pooler | DDL and transaction-mode poolers don't mix |
| **Expand → migrate → contract** | `ENV-4`: add the new column → deploy code that reads/writes both → backfill → drop the old column. Never rename/drop a column in one step |
| Every migration includes the RLS check (see [§7.2](#72-policies)) | A new table without RLS is the easiest mistake to make when adding features |

With multiple silo databases: the migration runner reads `tenant_directory` ([01 §4.1](01-tenancy-and-user-models.md#41-tenant-routing-once-hybrid-exists)) and runs through them in turn, recording `schema_version` for each. Code must work with both schema version N and N+1 while the runner is part-way through.

## 12. Connections and pooling

### 12.1 Environment variables

| Variable | Role | Through the pooler? | Used by |
|---|---|---|---|
| `DATABASE_URL` | `amberx_app` | Yes | API, regular workers |
| `AI_WORKER_DATABASE_URL` | `amberx_ai_worker` | Yes | Claude Connector |
| `IDENTITY_DATABASE_URL` | `amberx_identity` | Yes | Identity service |
| `RETENTION_DATABASE_URL` | `amberx_retention` | No | Retention job (long-running) |
| `MIGRATION_DATABASE_URL` | `amberx_migrator` | **No** | CI migrations |

Separate connection strings per role mean a bug in the Claude Connector **cannot** read identity, however hard the code tries — it has no credential for it. That is how `SPEC-PRIV-001` ("enforced by service boundary and data access policy, not by convention") is realised at the database layer.

### 12.2 Transaction-mode poolers — what doesn't work

| Doesn't work | Use instead |
|---|---|
| Session-level `SET` | `SET LOCAL` / `set_config(…, true)` inside the transaction |
| Session-level advisory locks | `pg_advisory_xact_lock()` (released at transaction end) |
| Long-lived `LISTEN` / `NOTIFY` | A separate direct connection for the listener |
| Temp tables spanning transactions | Regular tables, or do the work in one transaction |

Prepared statements: PgBouncer ≥ 1.21 supports them in transaction mode; drivers usually cope. If you see "prepared statement does not exist", disable prepared statements in the driver for pooled connections.

### 12.3 Tenant helper — TypeScript (`pg`)

```ts
import { Pool, type PoolClient } from "pg";

const pool = new Pool({ connectionString: process.env.DATABASE_URL });

export async function withTenant<T>(
  organizationId: string,
  fn: (client: PoolClient) => Promise<T>,
): Promise<T> {
  const client = await pool.connect();
  try {
    await client.query("BEGIN");
    await client.query("SELECT set_config('app.current_org_id', $1, true)", [organizationId]);
    const result = await fn(client);
    await client.query("COMMIT");
    return result;
  } catch (err) {
    await client.query("ROLLBACK");
    throw err;
  } finally {
    client.release();
  }
}
```

### 12.4 Tenant helper — Python (`psycopg` 3)

```python
import os
from contextlib import contextmanager
from psycopg_pool import ConnectionPool

pool = ConnectionPool(os.environ["DATABASE_URL"], open=True)

@contextmanager
def tenant_tx(organization_id: str):
    with pool.connection() as conn:
        with conn.transaction():
            conn.execute(
                "SELECT set_config('app.current_org_id', %s, true)", (organization_id,)
            )
            yield conn
```

All customer-data queries go through `withTenant` / `tenant_tx`. Don't export `pool` from the module — there should be no "convenient" way to query without a tenant.

### 12.5 TLS

| Provider | Parameters |
|---|---|
| Neon | `sslmode=require&channel_binding=require` |
| Supabase | `sslmode=require` |
| RDS / Aurora / Azure / self-hosted with its own CA | `sslmode=verify-full` + the provider's CA file |

## 13. Backups and restore drills

| Layer | What | Why |
|---|---|---|
| 1. Provider PITR | Turn it on and know the restore window (Neon free: only 6 hours) | Fast recovery from operator mistakes |
| 2. Independent logical backup | Daily `pg_dump`, encrypted, pushed to object storage in a **different account** | Survives losing the provider account; also your exit route ([50](50-migration-and-exit-paths.md)) |
| 3. Restore drill | Monthly: restore the latest dump into a scratch database and run the RLS + invariant test suite | `OP-5`: "restore procedures … are tested". A backup never restored is a backup not known to work |

```bash
pg_dump "$MIGRATION_DATABASE_URL" --format=custom --no-owner --file="amberx-$(date +%F).dump"
```

The client `pg_dump` must be at least the server's major version. Backup retention must match the erasure policy in [§5.3](#53-a-limitation-to-know-backups-still-hold-wrapped-deks).

## 14. P0 checklist

- [ ] Postgres 17, Singapore region, `vector` extension enabled
- [ ] Five roles, four schemas, `public` privileges revoked
- [ ] Every tenant table has `organization_id`; primary and foreign keys include it
- [ ] RLS enabled + `FORCE` on every tenant table; CI fails if missing
- [ ] Tenant isolation tests run in CI (even though P0 has one organisation)
- [ ] `INV-CRIT-01` via constraint trigger; no UPDATE privilege on `overall_score`
- [ ] `audit_entry`, `privacy_processing_record` block UPDATE/DELETE/TRUNCATE
- [ ] Identity: own schema, own role, app-level encryption with a per-candidate DEK, KEK in a KMS
- [ ] Embeddings computed from `ai_cv` (anonymised), stored on `ai_cv`
- [ ] Five connection strings by role; migrations over a direct connection
- [ ] Retention job reads `retention_days_candidate` per organisation
- [ ] Daily `pg_dump` to a different account + monthly restore drill
- [ ] Backup retention written into the erasure policy

## 15. Sources

- PostgreSQL — Row Security Policies: <https://www.postgresql.org/docs/current/ddl-rowsecurity.html>
- PostgreSQL — `CREATE TRIGGER` (constraint triggers): <https://www.postgresql.org/docs/current/sql-createtrigger.html>
- PostgreSQL — `CREATE VIEW` (`security_invoker`): <https://www.postgresql.org/docs/current/sql-createview.html>
- pgvector — README (HNSW, iterative scans, dimension limits): <https://github.com/pgvector/pgvector>
- AWS Database Blog — Multi-tenant data isolation with PostgreSQL RLS: <https://aws.amazon.com/blogs/database/multi-tenant-data-isolation-with-postgresql-row-level-security>
