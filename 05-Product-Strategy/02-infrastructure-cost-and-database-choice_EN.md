# 02 — Infrastructure Cost: Database vs. AI API

> English version of [02-infrastructure-cost-and-database-choice.md](02-infrastructure-cost-and-database-choice.md) (Vietnamese). Both versions carry the same content.

## 1. Starting question

Having established that a separate DB is needed to store extracted data ([01](01-own-data-asset-and-vector-search_EN.md)), the practical question: does that DB cost money, and how much?

## 2. A DB is a fundamentally different kind of cost from the Claude API

| | Claude API | Database |
|---|---|---|
| Pricing model | Per token, varying strongly with processing volume | By storage + read/write requests; linear, easy to predict |
| Risk of an unexpected "burn" | Yes (see `04-claude-integration-spec.md §8` and [00 §5.1](00-strategic-direction-decision-log_EN.md)) | Almost none: normalized CV data (JSON text) is very light |
| Free starting tier? | No (always paid per call) | **Yes**, many options |

Conclusion: AI cost is the variable to watch closely; DB cost is almost a constant and is not a bottleneck for the business model at first-step scale.

## 3. Options by stage

### 3.1 MVP stage (matching the first build slice in [00 §6.1](00-strategic-direction-decision-log_EN.md)) — can be $0/month

| Service | Free tier | Notes |
|---|---|---|
| **Supabase** | 500 MB DB, `pgvector` built in, plus Storage | Enough for a few thousand candidate profiles as structured JSON; vector search free on the free tier. **Warning:** free projects are *paused* after ~1 week of inactivity and must be restored manually from the dashboard |
| **Neon** | Serverless Postgres, free tier, auto scale-to-zero when idle | Similar to Supabase, different in its serverless model. Autosuspend **wakes up by itself** on a query (cold start ~1 s), not a "pause" that needs manual action as on Supabase |

Both are standard Postgres, with no vendor lock-in, and can be self-hosted later if needed.

**Hard constraint: do not choose SQLite-based options.** "Cheap and light" SQLite options (Turso/libSQL, Cloudflare D1) are excluded because they **have no Row-Level Security and no roles inside the DB**, which AmberX needs when moving to multi-user / multi-tenant, and because leaving them means rewriting the schema. *(Correction 2026-09-11: the previous version gave the reason as "no pgvector equivalent", which is wrong for Turso, which has native DiskANN vector search. D1 indeed has none and must be paired with Vectorize.)* Postgres is a requirement, not a preference. Full analysis and scorecard: [`06-Database-Reference`](../06-Database-Reference/README.md).

### 3.1.1 Object storage — the cost line that gets missed and is often heavier than the DB

The table above counts only the DB. But **original** CV/JD files (PDFs, scans, up to 25 MB per file per [10 §7](../02-BA-Specification/10-system-architecture-and-data-flow-spec.md)) are not in the DB. They live in an object store, and this is usually the largest share of storage.

| Option | Free tier | Notes |
|---|---|---|
| **Supabase Storage** | 1 GB | Convenient because it is the same account as the DB |
| **Cloudflare R2** | 10 GB, **no egress fees** | Much more generous; pairs with Neon |
| **Garage / SeaweedFS** (self-hosted) | Unlimited (by disk) | Use when self-hosting or when files must stay in Vietnam. *(Correction 2026-09-11: the previous version recommended MinIO; MinIO Community Edition was archived in April 2026 and no longer receives security patches.)* |

### 3.1.2 Retention is the biggest cost lever

Setting `organization.retention_days_candidate` = **180–365 days** ([07 §5](../02-BA-Specification/07-security-compliance-and-data-governance-spec.md) `RET-1`) keeps storage almost flat over time instead of growing without bound:

- What gets deleted is the heaviest part: original files in the object store, `extracted_text`, `ai_cv.content`, `ai_analysis`.
- What is **not** deleted: `audit_entry`, `privacy_processing_record` (`INV-AUDIT-01`, append-only, kept under compliance retention). But they are light because they hold no PII.
- **Technical note:** at P0 scale, `DELETE` + autovacuum is enough; tables stop growing and stay level at the retention horizon. Monthly partitions with `DROP PARTITION` only work when every row in a partition expires at the same time (a single-organization silo DB); in a pooled DB of many organizations with different retention they do not apply directly. Details: [`06-Database-Reference/en/04` §9](../06-Database-Reference/en/04-postgres-implementation-guide.md#9-retention-and-deletion). *(Correction 2026-09-11: the previous version recommended partitioning from the start.)*
- **New law (2026):** Personal Data Protection Law 91/2025/QH15 has a specific clause on recruitment: data of candidates not hired must be deleted unless agreed otherwise. 180–365 days is therefore an **upper bound**; retention must be counted from the end of the recruitment event and must have consent. See [`06-Database-Reference/en/60` §4](../06-Database-Reference/en/60-compliance-and-data-residency.md#4-proposed-data-model-changes).

### 3.1.3 If "never paused, not dependent on free-tier policy" is the priority

**Oracle Cloud Always Free** with self-hosted Postgres + `pgvector` + Garage. It currently offers **2 OCPU / 12 GB RAM** (Oracle halved it from 4 OCPU / 24 GB in 2026, with almost no notice) and may reclaim instances it considers idle. In exchange for handling patches and backups yourself, you control `organization.data_region` directly.

*(Correction 2026-09-11: the previous version described Oracle Always Free as "free forever by contract" and "completely removing the risk of the provider tightening the free tier", which is wrong; Oracle itself just tightened it. No free tier removes this risk; only an independent backup gives a way out. The legal basis has also changed: Decree 13/2023 was replaced by Law 91/2025/QH15 + Decree 356/2025; see [`06-Database-Reference/en/60`](../06-Database-Reference/en/60-compliance-and-data-residency.md).)*

### 3.2 Stage with real traffic, a few thousand to tens of thousands of profiles

- Upgrade to a paid plan: Supabase Pro **$25/month**; Neon Launch is billed by actual use with **no minimum fee** (a few to a few tens of USD/month at this scale; a concrete estimate is in [`06-Database-Reference/en/10` §2.1](../06-Database-Reference/en/10-neon.md#21-cost-estimates-for-amberx-computed-from-the-unit-prices-above)). Enough for a real early-stage product.
- This is a **fixed, predictable** cost, quite unlike Claude API cost, which varies with the number of CVs processed each month.

### 3.3 When vector search needs to be separated (large DB, performance)

- Qdrant Cloud / Pinecone: free starting tier, paid by number of stored vectors beyond the threshold.
- Still a cost linear in storage; no "running out mid-way" as with a per-call AI API whose volume fluctuates.

## 4. Summary by scale

| Scale | Estimated profiles | Estimated DB cost / month |
|---|---|---|
| MVP / first step | A few hundred to a few thousand | $0 (free tier) |
| Early product with real customers | A few thousand to tens of thousands | ~$25–30 |
| Scale, many tenants | Tens to hundreds of thousands | Grows linearly with storage + a separate vector store if needed |

## 5. Conclusion

At the settled "first step" scale, the DB **can start completely free**. When payment is needed, it is a fixed line of a few tens of dollars per month, much smaller and far more stable than Claude API cost. Concern about DB cost should not slow down the decision to build; the variable that really needs close watching is still AI cost ([00 §5.1](00-strategic-direction-decision-log_EN.md)).

**Concrete recommendation for single-user P0** ([00 §8](00-strategic-direction-decision-log_EN.md)): **Neon + Cloudflare R2**. Reasons: Neon is real Postgres (keeping `pgvector` and every FK / invariant constraint in [02-data-model-spec](../02-BA-Specification/02-data-model-spec.md)); autosuspend wakes up by itself, so there is none of Supabase's manual-pause problem; and R2 gives 10 GB of object storage with no egress fees. Choose Supabase if one combined account is the priority and you accept restoring the project manually after long periods of non-use.

Because P0 has **one user**, concerns about concurrent writes, many app instances, and high throughput don't arise yet. The free tier is more than enough, and the storage limit (0.5–1 GB) is the only real constraint, handled by retention in §3.1.2.

## 6. Related

- [00-strategic-direction-decision-log_EN.md](00-strategic-direction-decision-log_EN.md): Claude API cost and risk, for comparison
- [01-own-data-asset-and-vector-search_EN.md](01-own-data-asset-and-vector-search_EN.md): why this DB is needed and how it works without depending on Claude
- [`06-Database-Reference`](../06-Database-Reference/README.md): full reference (VI + EN): 16 scored DB options, prices verified 2026-09-11, Postgres build guide, object storage, legal
