# 20 — Non-Postgres alternatives

| Option | P0 | Production | **Universal** | Band | Main reason it ranks low |
|---|---:|---:|---:|---|---|
| [Turso (libSQL)](#1-turso-libsql) | 67.5 | 47.8 | **47.8** | low | No RLS/roles; SQLite dialect, leaving means rewriting |
| [Cloudflare D1](#2-cloudflare-d1) | 49.3 | 34.2 | **34.2** | low | No in-database vectors; no RLS; tied to Workers |
| [Embedded SQLite](#3-embedded-sqlite-file-in-the-package) | 59.5 | 38.2 | **38.2** | low | Operations, backups and encryption are all on you; can't do multi-tenancy |
| [TiDB Cloud](#4-tidb-cloud-starter) | 68.0 | 50.3 | **50.3** | low | No RLS; RU-based billing is hard to predict |
| [MongoDB Atlas](#5-mongodb-atlas) | 59.0 | 48.5 | **48.5** | low | **No foreign keys** → eliminated by M1 |

**What the whole group shares:** none has Row-Level Security. At single-user scale that doesn't matter (see the P0 column — Turso and TiDB reach the moderate band). But AmberX is heading to multi-user and multi-tenant, and then every "who may see what" rule would live entirely in code — exactly what `X-7` forbids ("no 'internal' bypass path").

**Correction:** it was previously stated that "SQLite options (Turso, D1) have no pgvector equivalent". Wrong for Turso — Turso has native vector search. The right reason this group ranks low is **no RLS and hard to leave**, not missing vectors.

---

## 1. Turso (libSQL)

**What it is:** SQLite forked as libSQL and run as a cloud service; its native model is **database-per-tenant** (thousands of small databases), with embedded replicas (a SQLite copy right inside the app).

### Pricing (verified 2026-09-11)

| | Free | Developer | Scaler | Pro |
|---|---|---|---|---|
| Fee/month | $0 | $4.99 | $24.92 | $416.58 |
| Databases | 100 | Unlimited | Unlimited | Unlimited |
| Storage | 5 GB | 9 GB (+$0.75/GB) | 24 GB (+$0.50/GB) | 50 GB (+$0.45/GB) |
| Rows read/month | 500 million | 2.5 billion | 100 billion | 250 billion |
| Rows written/month | 10 million | 25 million | 100 million | 250 million |
| Syncs/month | 3 GB | 10 GB | 24 GB | 100 GB |
| PITR | 1 day | 10 days | 30 days | 90 days |

(The figures quoted earlier in discussion — "500 databases, 9 GB free" — were out of date.)

### Vector search (verified 2026-09-11)

| | Detail |
|---|---|
| Column types | `F32_BLOB(n)`, `F64_BLOB`, `F16_BLOB`, `FB16_BLOB`, `F8_BLOB`, `F1BIT_BLOB` |
| Distances | `vector_distance_cos`, `vector_distance_l2` |
| Index | DiskANN (approximate) — `libsql_vector_idx(...)` |
| Max dimensions | 65,536 |

```sql
CREATE TABLE ai_cv (
  ai_cv_id        TEXT PRIMARY KEY,
  organization_id TEXT NOT NULL,
  embedding       F32_BLOB(1024)
);
CREATE INDEX ai_cv_vec ON ai_cv (libsql_vector_idx(embedding));

SELECT ai_cv.ai_cv_id
FROM vector_top_k('ai_cv_vec', vector32(?), 20)
JOIN ai_cv ON ai_cv.rowid = id
WHERE ai_cv.organization_id = ?;      -- tenant filtering must be hand-written; no RLS
```

### Why it doesn't fit AmberX

| Problem | Concrete consequence |
|---|---|
| No RLS, no roles inside the database | Every query must add `organization_id` by hand; the Claude Connector and the API share one privilege level |
| SQLite triggers aren't deferrable | `INV-CRIT-01` (weights sum to 100, checked at transaction end) can't be done as in [04 §4.1](04-postgres-implementation-guide.md#41-inv-crit-01--a-versions-weights-sum-to-100) — it must be checked in code |
| Foreign keys depend on connection settings | You must ensure `PRAGMA foreign_keys = ON` on every connection |
| SQLite dialect, loose typing | Moving to Postgres = rewriting the schema and many queries |

### When to reconsider

- AmberX becomes a **desktop/offline application** (one database file per user, synced to the cloud) — embedded replicas are a real strength there.
- You are certain it will be **single-user forever**, never multi-tenant.

### Connecting

```bash
turso db create amberx
turso db show amberx --url
turso db tokens create amberx
```

```ts
import { createClient } from "@libsql/client";

const db = createClient({
  url: process.env.TURSO_DATABASE_URL!,     // libsql://amberx-<org>.turso.io
  authToken: process.env.TURSO_AUTH_TOKEN!,
});
await db.execute({ sql: "SELECT * FROM requisition WHERE organization_id = ?", args: [orgId] });
```

---

## 2. Cloudflare D1

**What it is:** serverless SQLite inside the Cloudflare Workers ecosystem.

### Pricing (verified 2026-09-11)

| | Workers Free | Workers Paid |
|---|---|---|
| Rows read | 5 million/day | 25 billion/month, then $0.001/million |
| Rows written | 100,000/day | 50 million/month, then $1.00/million |
| Storage | 5 GB total | 5 GB, then $0.75/GB-month |
| Egress | Free | Free |

Per-database size limit: see D1's Limits page — it is designed for many small databases, not one large one.

### Why it doesn't fit AmberX

| Problem | Consequence |
|---|---|
| No in-database vectors | Needs **Cloudflare Vectorize** alongside → two stores, two places to erase, two places to filter by tenant (M2) |
| No RLS | As with Turso (M4) |
| Accessed mainly via Workers bindings | Python/OCR workers running outside Cloudflare must use the REST API — slow and roundabout |
| Cloudflare-specific API | K11 = 3 — the hardest to leave on the board |

### When to reconsider

All of AmberX runs on Cloudflare Workers, and the tenant model is database-per-tenant with simple relational logic.

### Connecting

```toml
# wrangler.toml
[[d1_databases]]
binding = "DB"
database_name = "amberx"
database_id = "<database-id>"
```

```ts
export default {
  async fetch(req: Request, env: { DB: D1Database }) {
    const { results } = await env.DB
      .prepare("SELECT * FROM requisition WHERE organization_id = ?")
      .bind(orgId)
      .all();
    return Response.json(results);
  },
};
```

```bash
npx wrangler d1 create amberx
npx wrangler d1 migrations apply amberx --remote
```

---

## 3. Embedded SQLite (file in the package)

**What it is:** a `.db` file shipped alongside the application — the approach discussed earlier ("a database as a folder stored in the package").

### Assessment

| Pros | Cons |
|---|---|
| $0, no service to manage | **Wiped on redeploy** if the file lives in a container without a durable mounted disk |
| Extremely simple local development | One writer at a time |
| | No built-in encryption — needs SQLCipher or disk encryption |
| | Backups are on you — Litestream (continuous WAL shipping to S3/R2) is the best option |
| | Cannot do multi-tenancy safely |

**Vectors:** the `sqlite-vec` extension.

### When to use it

Demos, local tests, personal desktop tools. Not for real candidate data on a server.

---

## 4. TiDB Cloud Starter

**What it is:** a distributed MySQL-compatible database with both row and columnar storage (HTAP). Renamed from "TiDB Cloud Serverless" to "Starter" on 2025-08-12.

### Pricing (verified 2026-09-11)

| Item | Free |
|---|---|
| Free clusters | Up to 5 per organisation |
| Per cluster per month | 5 GiB row + 5 GiB columnar + 50 million Request Units |
| Total | 25 GiB row storage, 250 million RUs |
| Beyond that | Billed by RUs and storage |

RUs (Request Units) meter every query and even data transfer (1 KiB over the public endpoint = 1 RU) — hard to estimate in advance.

### Why it doesn't fit AmberX

| Problem | Consequence |
|---|---|
| No RLS | M4 |
| Foreign keys only in recent versions | Check the cluster version before relying on them |
| MySQL dialect + proprietary vector syntax | K11 = 5 |

**Vectors:** `VECTOR(n)` type, `VEC_COSINE_DISTANCE()`, `VEC_L2_DISTANCE()`; vector index syntax per TiDB docs.

### Connecting

```text
mysql://<prefix>.root:<password>@gateway01.ap-southeast-1.prod.aws.tidbcloud.com:4000/amberx
```

TLS is mandatory. Ordinary MySQL drivers (`mysql2`, `PyMySQL`) and MySQL-capable ORMs all work.

### When to reconsider

Heavy analytics (HTAP) over very large data while wanting a single system — not AmberX's situation for years.

---

## 5. MongoDB Atlas

### Pricing (verified 2026-09-11)

| Tier | Price | Notes |
|---|---|---|
| M0 | Free forever | 512 MB, up to 100 ops/second |
| Flex | ~$8–30/month | ~$8 base, plus by ops/second, capped at $30 |
| Dedicated | From tens of USD/month | |
| Vector Search | Included on every tier, no separate software fee | |

### Why it doesn't fit AmberX

| Problem | Consequence |
|---|---|
| **No foreign keys** | M1 `hard_reject` — every requisition → criterion → match_score relationship must be maintained in code |
| No RLS | M4 |
| Invariants like weights summing to 100 | Only checkable in code |

**A genuine strength:** Queryable Encryption / Client-Side Field Level Encryption — per-field encryption that stays queryable. A great fit for an identity store (C1). But adding a whole second database system just for identity means two places to secure, back up and erase — the approach in [04 §5](04-postgres-implementation-guide.md#5-identity-store-c1-and-encryption) reaches the same goal inside one Postgres.

### Connecting and vectors (reference)

```js
db.ai_cv.aggregate([
  {
    $vectorSearch: {
      index: "ai_cv_vec",
      path: "embedding",
      queryVector: jdEmbedding,
      numCandidates: 200,
      limit: 20,
      filter: { organization_id: orgId },   // the field must be declared as a filter in the index
    },
  },
]);
```

---

## 6. Firestore and PlanetScale MySQL (not scored)

| | Notes | Why not scored |
|---|---|---|
| **Firebase Firestore** | Document database, vector search (KNN), client-side security rules | No SQL, no joins, no foreign keys — the same problems as MongoDB, only more so. Prices not verified this round |
| **PlanetScale MySQL (Vitess)** | Vectors (GA) and foreign keys now available | No RLS; if choosing PlanetScale, use its Postgres offering ([14 §2](14-other-managed-postgres.md#2-planetscale-postgres)) |

## Sources

- Turso pricing: <https://turso.tech/pricing> (verified 2026-09-11)
- Turso — AI & embeddings: <https://docs.turso.tech/features/ai-and-embeddings> (verified 2026-09-11)
- Cloudflare D1 pricing: <https://developers.cloudflare.com/d1/platform/pricing/> (verified 2026-09-11)
- TiDB Cloud — select a plan: <https://docs.pingcap.com/tidbcloud/select-cluster-tier/> (verified 2026-09-11)
- MongoDB pricing: <https://www.mongodb.com/pricing> (verified 2026-09-11)
- PlanetScale vectors GA: <https://planetscale.com/blog/announcing-planetscale-vectors-ga>
