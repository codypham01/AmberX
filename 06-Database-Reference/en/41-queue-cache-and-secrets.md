# 41 — Queue, cache and secrets/KMS

The remaining three stores from [10 §6](../../02-BA-Specification/10-system-architecture-and-data-flow-spec.md). The P0 principle: **add no service Postgres can already do** — the queue lives in Postgres, a cache isn't needed yet, and a KMS is the only thing that must come from outside.

| Store | P0 | When to change |
|---|---|---|
| Queue / job store | A job table in Postgres (`FOR UPDATE SKIP LOCKED`) | Thousands of jobs/second, or several different services consuming one queue |
| Cache | None | Dashboards slow despite indexes and aggregate tables |
| Secret store | Environment variables from the deploy platform's secret manager | Many environments, many operators |
| KMS | **Required**: one KEK in AWS KMS / GCP KMS / Azure Key Vault | Enterprise customers bringing their own keys (BYOK/CMK) |

---

## 1. A queue in Postgres

### 1.1 Why not Redis/SQS right away

| Benefit | Traces to |
|---|---|
| **Creating a batch and enqueuing its jobs in one transaction** — never a batch without jobs, never a job pointing at a missing batch | `REL-1`, `REL-4` |
| The idempotency key is a database `UNIQUE` constraint — retries never create duplicate analyses or double Claude charges | `REL-3` |
| No extra service, no extra bill, nothing extra to back up | P0 |
| Batch progress counted straight from job states | [01 §5.2](../../02-BA-Specification/01-functional-architecture-overview.md): "aggregate progress is derived from candidate states, never tracked separately" |

### 1.2 The job table

In its own `queue` schema, **without RLS**: workers must see every organisation's jobs to pick them up. In exchange, this table **never contains PII** — IDs only.

```sql
CREATE SCHEMA queue AUTHORIZATION amberx_migrator;
GRANT USAGE ON SCHEMA queue TO amberx_app;

CREATE TABLE queue.job (
  job_id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id uuid NOT NULL,
  job_type        text NOT NULL,          -- 'parse_cv' | 'anonymize' | 'ai_analyze' | 'score' | 'embed' …
  subject_id      uuid NOT NULL,          -- e.g. raw_candidate_id — IDs ONLY, never content
  batch_id        uuid,
  idempotency_key text NOT NULL,
  status          text NOT NULL DEFAULT 'queued'
                  CHECK (status IN ('queued','running','succeeded','failed','cancelled')),
  priority        smallint NOT NULL DEFAULT 100,
  attempts        smallint NOT NULL DEFAULT 0,
  max_attempts    smallint NOT NULL DEFAULT 3,
  run_after       timestamptz NOT NULL DEFAULT now(),
  locked_at       timestamptz,
  last_error_code text,                   -- an error code, NOT the error message (which may contain PII — X-3)
  created_at      timestamptz NOT NULL DEFAULT now(),
  UNIQUE (organization_id, idempotency_key)
);

CREATE INDEX job_ready ON queue.job (priority, run_after) WHERE status = 'queued';
GRANT SELECT, INSERT, UPDATE ON queue.job TO amberx_app;
```

### 1.3 Claiming work

```sql
WITH next AS (
  SELECT job_id
  FROM queue.job
  WHERE status = 'queued' AND run_after <= now()
  ORDER BY priority, run_after
  FOR UPDATE SKIP LOCKED
  LIMIT 10
)
UPDATE queue.job j
SET status = 'running', locked_at = now(), attempts = j.attempts + 1
FROM next
WHERE j.job_id = next.job_id
RETURNING j.job_id, j.organization_id, j.job_type, j.subject_id;
```

- `SKIP LOCKED`: parallel workers never fight over the same job.
- Each claimed job → processed inside `withTenant(job.organization_id, …)` ([04 §12.3](04-postgres-implementation-guide.md#123-tenant-helper--typescript-pg)) — from there, RLS applies again.
- Jobs stuck in `running` (a dead worker) → a sweeper returns them to `queued` when `locked_at < now() - interval '15 minutes'`.
- Failures: `attempts < max_attempts` → `run_after = now() + backoff`; out of attempts → `failed`, the candidate moves to `ai_failed`/`parse_failed` and stays visible in the list (`SPEC-DATA-001`).

### 1.4 Idempotency with Claude

`idempotency_key` = the work item's key (e.g. `ai_analyze:{ai_cv_id}:{criteria_version}:{prompt_version}`). Use that same key as the `custom_id` when submitting Claude Message Batches ([04-claude-integration-spec](../../02-BA-Specification/04-claude-integration-spec.md) §6) — results map back to the right job, and retries never create a second request.

### 1.5 Existing libraries

| Language | Libraries |
|---|---|
| Node/TypeScript | `pg-boss`, `graphile-worker` |
| Python | `procrastinate` |
| Go | `river` |

Use a library if it fits the stack; keep the rule regardless: payloads hold IDs only, no PII.

## 2. Cache

**P0: none.** When needed:

| Rule | Traces to |
|---|---|
| **Never cache identity data** | [10 §6](../../02-BA-Specification/10-system-architecture-and-data-flow-spec.md): "Never caches identity data" |
| Keys prefixed by organisation: `org:{organization_id}:dashboard:…` | Rule T-9 |
| Invalidate when `criteria_version` changes | Avoid showing stale scores (`SPEC-SCORE-008`) |
| Short TTLs; the cache is only a copy — the database is the source of truth | [08](../../02-BA-Specification/08-analytics-and-reporting-spec.md): analytics must never become a second source of truth |

Options when needed: Upstash Redis (serverless, has a free tier), self-hosted Valkey, Redis Cloud. Try aggregate tables in Postgres first ([04 §10](04-postgres-implementation-guide.md#10-analytics-store)).

## 3. Secrets

| Secret | Stored in | Read by |
|---|---|---|
| Claude API key | The deploy platform's secret manager | The Claude Connector only (`P-3`, `SPEC-ARCH-006`) |
| The five per-role database connection strings | Secret manager | Each service receives only the string for the role it needs |
| R2 credentials (app, backup) | Secret manager | App / backup job — kept separate |
| Neon API key (creating silo tenants) | Secret manager | The provisioning service only |
| Backup decryption key (`age` private key) | **Offline** or a vault only operators can reach | People, not machines |

Rules: never commit `.env` (only a value-free `.env.example`); rotate the Claude key and database passwords on a schedule; secrets never appear in logs, including error logs.

## 4. KMS — for C1 envelope encryption

### 4.1 Why it's mandatory

`K-3`: "Keys are managed in a KMS; application code never handles raw key material." Generating a master key yourself and keeping it in an environment variable **does not** meet this. KMS costs are tiny, so there's no reason to skip it.

| KMS | Reference price | Nearest region |
|---|---|---|
| **AWS KMS** | ~$1/key/month + ~$0.03 per 10,000 requests (reference only) | ap-southeast-1 (Singapore) |
| GCP Cloud KMS | Similar, per key version + operations (reference only) | asia-southeast1 |
| Azure Key Vault | Per operation; HSM keys billed separately (reference only) | Southeast Asia |

P0: **one KEK in AWS KMS in Singapore** ≈ $1/month. Use whichever cloud you already have an account with; keep the KEK in the same area as the database.

### 4.2 Encryption flow (TypeScript)

```ts
import { KMSClient, GenerateDataKeyCommand, DecryptCommand } from "@aws-sdk/client-kms";
import { randomBytes, createCipheriv, createDecipheriv } from "node:crypto";

const kms = new KMSClient({ region: "ap-southeast-1" });

// Create a DEK for a new candidate. EncryptionContext is recorded in CloudTrail and must match on decrypt.
export async function newDataKey(organizationId: string, candidateId: string) {
  const out = await kms.send(new GenerateDataKeyCommand({
    KeyId: process.env.KMS_KEK_ARN!,
    KeySpec: "AES_256",
    EncryptionContext: { organization_id: organizationId, candidate_id: candidateId },
  }));
  return { dek: Buffer.from(out.Plaintext!), wrappedDek: Buffer.from(out.CiphertextBlob!) };
}

export async function unwrapDataKey(wrappedDek: Buffer, organizationId: string, candidateId: string) {
  const out = await kms.send(new DecryptCommand({
    CiphertextBlob: wrappedDek,
    EncryptionContext: { organization_id: organizationId, candidate_id: candidateId },
  }));
  return Buffer.from(out.Plaintext!);
}

// AAD binds the ciphertext to its organisation/candidate/field — it can't be swapped onto another row
export function seal(dek: Buffer, plaintext: Buffer, aad: string): Buffer {
  const iv = randomBytes(12);
  const cipher = createCipheriv("aes-256-gcm", dek, iv);
  cipher.setAAD(Buffer.from(aad));
  const body = Buffer.concat([cipher.update(plaintext), cipher.final()]);
  return Buffer.concat([iv, cipher.getAuthTag(), body]);      // 12-byte IV + 16-byte tag + data
}

export function open(dek: Buffer, sealed: Buffer, aad: string): Buffer {
  const decipher = createDecipheriv("aes-256-gcm", dek, sealed.subarray(0, 12));
  decipher.setAAD(Buffer.from(aad));
  decipher.setAuthTag(sealed.subarray(12, 28));
  return Buffer.concat([decipher.update(sealed.subarray(28)), decipher.final()]);
}

// Example: seal(dek, Buffer.from(fullName), `${orgId}:${candidateId}:full_name`)
```

### 4.3 Python (equivalent)

```python
import os, boto3
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

kms = boto3.client("kms", region_name="ap-southeast-1")

def new_data_key(org_id: str, candidate_id: str) -> tuple[bytes, bytes]:
    out = kms.generate_data_key(
        KeyId=os.environ["KMS_KEK_ARN"], KeySpec="AES_256",
        EncryptionContext={"organization_id": org_id, "candidate_id": candidate_id},
    )
    return out["Plaintext"], out["CiphertextBlob"]

def seal(dek: bytes, plaintext: bytes, aad: str) -> bytes:
    iv = os.urandom(12)
    return iv + AESGCM(dek).encrypt(iv, plaintext, aad.encode())   # the tag sits at the end of the ciphertext
```

(The Python byte layout differs from the TypeScript one — pick one language for the identity service; don't mix.)

### 4.4 Operating rules

| Rule | Reason |
|---|---|
| Plaintext DEKs live only in memory, for a few minutes at most | Never written to disk, logs, cache or Redis |
| Enable automatic KEK rotation | `K-4`; KMS keeps old versions for decryption — no data re-encryption needed |
| IAM `kms:Decrypt` granted only to the identity service and the retention job | The Claude Connector lacks it — one more barrier for `SPEC-PRIV-001` |
| Enterprise customers bringing their own key: `identity.data_key.kms_key_ref` points to their KEK | The column already exists in [04 §5.2](04-postgres-implementation-guide.md#52-tables) |

## 5. Sources

- PostgreSQL — `SELECT … FOR UPDATE SKIP LOCKED`: <https://www.postgresql.org/docs/current/sql-select.html#SQL-FOR-UPDATE-SHARE>
- pg-boss: <https://github.com/timgit/pg-boss> · graphile-worker: <https://github.com/graphile/worker> · Procrastinate: <https://github.com/procrastinate-org/procrastinate> · River: <https://github.com/riverqueue/river>
- AWS KMS — envelope encryption: <https://docs.aws.amazon.com/kms/latest/developerguide/kms-cryptography.html#enveloping>
