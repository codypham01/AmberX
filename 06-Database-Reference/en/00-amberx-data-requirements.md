# 00 — What AmberX needs from its data layer

Every score in this folder measures a database option **against the requirements below**, not against "a good database in general". Each requirement traces to a specific clause in the spec — if the spec changes, the scoring criteria must change with it.

## 1. The seven stores in the architecture

Per [`10-system-architecture-and-data-flow-spec.md` §6](../../02-BA-Specification/10-system-architecture-and-data-flow-spec.md), AmberX does not need "a database" — it needs seven stores with distinct roles:

| Store | Holds | Data class | P0 recommendation | Document |
|---|---|---|---|---|
| **Operational DB** | Requisitions (incl. posting metadata), criteria, candidates (professional profile), AI analyses, scores, decisions, JD feature snapshots; reference data: location taxonomy, curated market benchmarks ([spec 14](../../02-BA-Specification/14-talent-supply-and-jd-effectiveness-spec.md)) | C2, C3 | Postgres (Neon) | [04](04-postgres-implementation-guide.md), [10](10-neon.md) |
| **Identity store** | Names, contacts, addresses, dates of birth, IDs — encrypted | **C1** | **Separate schema** in the same Postgres, separate role, application-level encryption | [04 §5](04-postgres-implementation-guide.md#5-identity-store-c1-and-encryption) |
| **Audit store** | `audit_entry`, `privacy_processing_record` — append-only | C4 | Separate schema in the same Postgres, UPDATE/DELETE blocked | [04 §6](04-postgres-implementation-guide.md#6-append-only-audit) |
| **Analytics store** | Aggregates, read models — no identity data | C6 | Not separate yet: views/aggregate tables in the same Postgres | [04 §10](04-postgres-implementation-guide.md#10-analytics-store) |
| **Object store** | Original CV/JD files, extracted text | C1 (original files contain PII) | Cloudflare R2, files encrypted before upload | [40](40-object-storage.md) |
| **Queue / job store** | Batch state, work items, retries | — | A job table inside Postgres | [41](41-queue-cache-and-secrets.md) |
| **Secret store / KMS** | Claude API key, encryption keys | C5 | One cloud's KMS + environment variables | [41](41-queue-cache-and-secrets.md) |

**Key point for P0:** the seven logical stores fit into **two physical services** (one Postgres + one object store) plus a KMS. Splitting into more services is for when there is real load — not a precondition for starting.

## 2. Mandatory requirements

Failing these eliminates an option or costs it heavily — see how they are applied in [02-scoring-methodology.md](02-scoring-methodology.md).

| # | Requirement | Traces to | Why the database must enforce it, not the app |
|---|---|---|---|
| R-1 | Foreign keys, transactions, CHECK constraints | `INV-CRIT-01` (weights sum to 100), `INV-SCORE-02`, FKs throughout [02-data-model-spec](../../02-BA-Specification/02-data-model-spec.md) | An invariant checked only in code is broken by the one write path that forgets to check |
| R-2 | Vector search (in the database, or a first-class companion service) | [`05-Product-Strategy/01` §3](../../05-Product-Strategy/01-own-data-asset-and-vector-search.md) — talent pool matching (P2) | Vectors stored apart from relational data = two places to erase, two places to isolate by tenant |
| R-3 | Encryption at rest | `K-1` ([07 §4](../../02-BA-Specification/07-security-compliance-and-data-governance-spec.md)) | Minimum bar for candidate data |
| R-4 | Isolation/authorisation mechanism at the database layer | `AC-1`, `AC-2`, `X-7` ([01 §6](../../02-BA-Specification/01-functional-architecture-overview.md)): *"there is no 'internal' bypass path"* | Once many organisations share one database, a missing `WHERE organization_id = ...` in the app leaks data between companies |

## 3. Important requirements (not eliminating, but affect scores)

| # | Requirement | Traces to |
|---|---|---|
| R-5 | C1 encryption keys separable from C2/C3; erasure by key destruction (crypto-erasure) | `K-2`, `SPEC-DATA-002`, [06 §8](../../02-BA-Specification/06-privacy-anonymization-engine-spec.md) |
| R-6 | Control over where data is stored | `organization.data_region`, `ENV-5`; Personal Data Protection Law ([60](60-compliance-and-data-residency.md)) |
| R-7 | Truly append-only tables (no update, no delete) | `INV-AUDIT-01`, `INV-PIPE-01` |
| R-8 | Automatic retention, per-candidate deletion | `RET-1`, `RET-2`, [02 §10](../../02-BA-Specification/02-data-model-spec.md) |
| R-9 | Encrypted, restorable backups that preserve access control | `OP-5` |
| R-10 | Dev/test never touches real data | `ENV-1`, `OP-1` |
| R-11 | Parallel batches, resume after restart, no double processing | `REL-3`, `REL-4`, §5 of [10](../../02-BA-Specification/10-system-architecture-and-data-flow-spec.md) |
| R-12 | Go from single-user → multi-user → multi-tenant **without changing platform** | [`00-product-vision-and-scope.md` §8.1](../../02-BA-Specification/00-product-vision-and-scope.md) `SU-2`, `SU-4` |

## 4. Size estimates

Estimates to know how long a free tier lasts. **These are assumptions** based on the table structure in the spec — measure again once real data exists.

### 4.1 Per scored candidate (one CV × one requisition)

| Component | Estimated size | Notes |
|---|---:|---|
| `candidate.professional_profile` (JSON) | 5–15 KB | Every field carries provenance + confidence, so heavier than plain JSON |
| `ai_cv.content` | 5–20 KB | The anonymised view sent to Claude |
| `ai_analysis` | 5–15 KB | Assessments, evidence, strengths/weaknesses |
| `match_score` (incl. `scoring_template_snapshot`) | 3–6 KB | The spec stores a full configuration snapshot |
| `score_breakdown_item` × ~7 | ~7 KB | Each row carries an evidence quote |
| Embedding (1024 dims × float32) + HNSW index | ~8–12 KB | ~12–18 KB at 1536 dims |
| Audit, pipeline event, privacy record | ~3 KB | |
| **Database total** | **~40–80 KB** | Use ~60 KB as the working average |
| Original CV file (object storage) | 100 KB – 2 MB | Scans can reach 25 MB (upload limit) — use ~500 KB as the average |

The spec already places `extracted_text` in object storage (`extracted_text_ref`), so it does not bloat the database.

### 4.2 What a free tier holds

| Limit | Equivalent to |
|---|---|
| Neon free 0.5 GB / project | ~6,000–8,000 scored candidates |
| Supabase free 500 MB | ~6,000–8,000 scored candidates |
| Cloudflare R2 free 10 GB | ~20,000 CV files (500 KB average) |

### 4.3 Under single-user usage

Assuming one user processes **~300 CVs/month**:

| After | Database | Object storage |
|---|---:|---:|
| 6 months | ~110 MB | ~0.9 GB |
| 12 months | ~220 MB | ~1.8 GB |
| 12 months + 365-day retention | **flat at ~220 MB** | **flat at ~1.8 GB** |

Conclusion: at single-user scale, free tiers last indefinitely once retention is on. The first limit you hit will not be capacity but a **feature** — for example, Neon's free plan keeps only 6 hours of restore history, so you need your own backups (see [10 §6](10-neon.md#6-backup-and-restore)).

### 4.4 Talent supply, JD effectiveness & CV signals (spec 14, 15)

Negligible size: one `jd_feature_snapshot` (~2–5 KB) per JD version, a few hundred `location_reference` rows shared by all tenants, and a hand-curated `market_benchmark` list. No new store and no extra AI cost: supply, difficulty, and trend are SQL aggregates over data already stored. The real requirement is **capturing posting metadata from P0** (`posted_at`, `work_mode`, `posting_channels`, `intake_completeness`) — it cannot be back-filled. `cv_signal_snapshot` adds ~1–2 KB per scored candidate (well inside the ~60 KB working average) and must also be written from P0.

## 5. What the data layer does NOT need at P0

To avoid overbuilding (see the "design for the target shape, provision for today" principle in [01](01-tenancy-and-user-models.md)):

| Not needed now | When it becomes needed |
|---|---|
| Read replicas, a separate connection pooler | When there are many app instances or hundreds of concurrent connections |
| A dedicated vector DB (Qdrant, Pinecone) | Past a few million vectors or at high QPS — see [30](30-vector-search-options.md) |
| Redis/cache | When dashboards are slow despite indexes and aggregate tables |
| A separate analytics store (warehouse) | When analytics queries start slowing down screening |
| Table partitioning | When large tables pass a few million rows — see [04 §9](04-postgres-implementation-guide.md#9-retention-and-deletion) |
| A separate instance for the identity store | When a customer requires it, or when C1 must live in a different region — see [60](60-compliance-and-data-residency.md) |
