# 30 — Vector search

**Purpose:** semantic search for talent pool matching (P2) — find candidates already in the database who fit a new JD, without calling Claude again ([`05-Product-Strategy/01` §3](../../05-Product-Strategy/01-own-data-asset-and-vector-search.md)).

**Recommendation:** `pgvector` inside Postgres, with embeddings computed by an **open-source model running inside AmberX's own workers**. No dedicated vector database needed for years.

## 1. Two separate decisions

| Decision | Question | Recommendation |
|---|---|---|
| **Where vectors are stored and searched** | pgvector or a dedicated vector DB? | pgvector ([§2](#2-where-to-store-vectors)) |
| **Who computes the embeddings** | Which model, running where? | An open model, run locally — for **privacy** reasons, not cost ([§3](#3-who-computes-embeddings--the-more-important-decision)) |

## 2. Where to store vectors

### 2.1 Comparison

| Option | Free tier (verified 2026-09-11 unless noted) | Tenant isolation | Erasure | Remarks |
|---|---|---|---|---|
| **pgvector in Postgres** | Per the database (Neon 0.5 GB…) | **RLS applies automatically** | Deleting `ai_cv` deletes the vector | AmberX default |
| `pgvectorscale` (StreamingDiskANN) | On PlanetScale, self-hosted | RLS | Same | When the index outgrows RAM |
| Azure `pg_diskann` | On Azure Flexible Server | RLS | Same | If the database is on Azure |
| Qdrant Cloud | 1 node 0.5 vCPU / 1 GB RAM / 4 GB disk; **suspended after 1 week unused, deleted after 4 weeks** (secondary source) | Filter by payload yourself | Must be erased separately | Capable, but the free tier deletes data |
| Pinecone Starter | 2 GB, **us-east-1 only**, paused after 3 weeks unused (secondary source) | Namespaces | Must be erased separately | Data in the US — a legal issue ([60](60-compliance-and-data-residency.md)) |
| Cloudflare Vectorize | Not verified | Metadata filters | Must be erased separately | Only if the whole app is on Workers |

### 2.2 Why pgvector wins for AmberX

1. **Free tenant isolation.** RLS on `ai_cv` applies to vector queries too ([04 §8.2](04-postgres-implementation-guide.md#82-querying-within-one-tenant)). With a separate vector DB, every query must add its own tenant filter — forget it once and another company's candidates come back.
2. **Erasure in one place.** `RET-2` requires removing a candidate's data "across every store". The vector lives on the `ai_cv` row → one `DELETE` does it.
3. **Relational filters combined.** "Candidates similar to this JD, ≥ 5 years' experience, in Ho Chi Minh City, not rejected" = one SQL query.
4. **Scale.** An organisation with tens of thousands of candidates = tens of thousands of 1024-dimension vectors — tiny for HNSW.

### 2.3 When splitting becomes necessary

| Signal | Typically occurs at |
|---|---|
| Tens of millions of vectors | Not AmberX for years |
| Vector queries slow down screening despite HNSW tuning | Very many tenants in one pool |
| Complex hybrid search features Postgres handles poorly | Rarely |

Before splitting, try in order: tune `hnsw.ef_search` → `halfvec` (half the memory) → `pgvectorscale` → move large tenants to their own silo.

## 3. Who computes embeddings — the more important decision

### 3.1 The problem

An embedding API (OpenAI, Voyage, Cohere…) is **a second AI provider** receiving CV content. But the AmberX spec says:
- `SPEC-ARCH-006`: *only the Claude Connector* has egress to the AI provider; all other components are blocked at the network layer.
- `P-5`: changing or adding a provider is a **governance decision requiring recorded approval**, not a configuration.
- `P-1`: only anonymised content may be sent.

Calling an embedding API means opening another egress path, adding a sub-processor, and updating the spec, the DPIA and the cross-border transfer assessment ([60](60-compliance-and-data-residency.md)).

### 3.2 Two options

| | **A — Open model inside the worker** (recommended) | B — Hosted embedding API |
|---|---|---|
| Examples | `BAAI/bge-m3` (1024 dims, multilingual incl. Vietnamese); `intfloat/multilingual-e5-large` (1024 dims) | Voyage AI (Anthropic's suggested embeddings provider — Claude has no embeddings API of its own); OpenAI `text-embedding-3-small` (1536 dims); Cohere multilingual |
| New egress | No | Yes — `SPEC-ARCH-006` must change |
| New sub-processor | No | Yes — needs `P-5` approval, DPIA update |
| Cost | Worker CPU (a few hundred CVs/month: negligible) | Per token — cheap, but not zero |
| Quality | Good for Vietnamese + English | Often slightly better |
| Operations | Download the model (~a few GB), needs RAM | None |

At single-user volume (~300 CVs/month), running `bge-m3` on CPU is entirely feasible — a few seconds per CV, in the background as part of the batch.

### 3.3 Rules regardless of A or B

| Rule | Reason |
|---|---|
| **Embed only `ai_cv.content`** (the anonymised view), never the original CV | A vector computed from text containing PII carries identity information with it |
| Embed JDs with **the same model** | Vectors from two different models are not comparable |
| Store `embedding_model` and `embedding_version` next to the vector | Changing models means re-embedding everything; you need to know which row used which model |
| Never mix two models' vectors in one index | Search results become meaningless |
| Embeddings are C2/C3 → follow the candidate's retention | Deleted with `ai_cv` |

```sql
ALTER TABLE app.ai_cv
  ADD COLUMN embedding         vector(1024),
  ADD COLUMN embedding_model   text,          -- e.g. 'BAAI/bge-m3'
  ADD COLUMN embedding_version text,
  ADD COLUMN embedded_at       timestamptz;
```

## 4. Hybrid search (vector + keywords)

Certification names and technology codes ("S/4HANA", "PMP") often match better exactly than semantically. Combine both scores:

```sql
-- Keyword side: Postgres full-text. Vietnamese has no built-in dictionary → use the 'simple' configuration
ALTER TABLE app.ai_cv ADD COLUMN search_tsv tsvector
  GENERATED ALWAYS AS (to_tsvector('simple', content::text)) STORED;
CREATE INDEX ai_cv_search_tsv ON app.ai_cv USING gin (search_tsv);
```

Then merge the two rankings (e.g. Reciprocal Rank Fusion) in one query or in the app layer. Not needed at P0 — recorded here for P2.

## 5. Quality checks

Before shipping talent pool matching: a set of ~50 pairs (JD, a known-good candidate); measure how often the right candidate lands in the top 10. Re-run whenever the model or index parameters change. This is a natural extension of the AI evaluation set already in the spec ([10 §10](../../02-BA-Specification/10-system-architecture-and-data-flow-spec.md)).

## 6. Sources

- pgvector: <https://github.com/pgvector/pgvector>
- Turso vectors (for comparison): <https://docs.turso.tech/features/ai-and-embeddings> (verified 2026-09-11)
- Qdrant pricing: <https://qdrant.tech/pricing/>
- Pinecone — free plan update: <https://www.pinecone.io/blog/updated-free-plan/>
- BAAI/bge-m3: <https://huggingface.co/BAAI/bge-m3>
- intfloat/multilingual-e5-large: <https://huggingface.co/intfloat/multilingual-e5-large>
