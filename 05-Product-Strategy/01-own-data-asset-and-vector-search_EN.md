# 01 — Own Data Asset: Building a DB Independent of Claude

> English version of [01-own-data-asset-and-vector-search.md](01-own-data-asset-and-vector-search.md) (Vietnamese). Both versions carry the same content.

## 1. Starting question

After excluding automated sourcing from scope ([00 §4](00-strategic-direction-decision-log_EN.md)), the next question was: is there a way to build an "own DB", a data asset that accumulates over time, **without depending on Claude** for every query? This is a different axis from sourcing. It is not "going to get data someone else holds", but "keeping and reusing data the system itself has lawfully processed".

## 2. Principle: Claude extracts once, the DB is used forever

```
Raw CV (PDF/DOCX)
     │
     ▼
Claude (once, at ingest) ──► structured evidence JSON
                                {skills[], experience[], education[], evidence quotes...}
                                      │
                                      ▼
                         STORED PERMANENTLY in your own DB (Postgres, etc.)
                                      │
              ┌───────────────────────┼───────────────────────┐
              ▼                       ▼                       ▼
       Scoring Engine          Filter/Search SQL         Vector search
       (no AI)                 (no AI)                   (no Claude needed)
```

Claude touches a profile **once**, at ingest (parse + extract evidence). Every later operation (re-scoring, filtering, searching, matching against a new JD) runs on the extracted data stored in your DB.

`SPEC-ARCH-003` in [`02-BA-Specification/01-functional-architecture-overview.md`](../02-BA-Specification/01-functional-architecture-overview.md) already states this principle in a narrower scope: changing weights or criteria must not call the AI again if the evidence already exists. This document extends that principle into a general data architecture.

## 3. Three ways to query the DB without Claude

| # | Method | Mechanism | AI cost |
|---|---|---|---|
| 1 | **Scoring Engine** (already in [`03-scoring-and-weighting-engine-spec.md`](../02-BA-Specification/03-scoring-and-weighting-engine-spec.md)) | criterion × weight × stored evidence = score; pure arithmetic | Zero |
| 2 | **Filter / SQL on structured fields** | Skills, years of experience, location, education are normalized into structured JSON at ingest, and queried like any ordinary DB | Zero |
| 3 | **Semantic / vector search** | Compute an embedding for each profile **once** at ingest (a cheap embedding model can be used, even an open-source model running locally; it need not be the same provider as Claude), store it in a vector index (`pgvector`, Qdrant, Weaviate); later searches are vector-distance comparisons, pure arithmetic | Zero (after the initial embedding) |

## 4. This is a legitimate way to build a "data moat", unlike sourcing

Unlike sourcing (finding data someone else holds, excluded in [00 §4](00-strategic-direction-decision-log_EN.md)), this is **accumulating data the system's own customers have lawfully put in**. Every CV a recruiter once uploaded to score against JD A stays in the DB and is reused for free when JD B appears.

This is exactly **P2 — "Talent pool matching against the existing candidate database"**, already in the roadmap ([`00-product-vision-and-scope.md` §8](../02-BA-Specification/00-product-vision-and-scope.md)), and [`10-system-architecture-and-data-flow-spec.md:252`](../02-BA-Specification/10-system-architecture-and-data-flow-spec.md) already states: *"Candidate records already carry stored professional profiles and reusable `ai_cv` views"*.

## 5. A legal boundary not yet settled — needs a decision

> **P0 scope note** ([00 §8](00-strategic-direction-decision-log_EN.md)): the first single-user build has exactly one tenant, so the question below **does not need to be settled to start**. It must be answered before implementing P2 (talent pool matching) or before a second tenant joins the system, whichever comes first.

Open question with no answer in the current spec: **is this DB isolated per tenant (company / customer), or shared across tenants?**

| Case | Assessment |
|---|---|
| A headhunter / agency reuses its own candidate pool for many clients (Persona P2 in [`01-User-Requirements/00-overview-and-personas.md`](../01-User-Requirements/00-overview-and-personas.md)) | **Clearly legitimate**: they are the lawful data controller of the whole pool |
| Company A uploads CVs, company B searches that pool | **Falls exactly into the legal trap** analyzed in [00 §4.3](00-strategic-direction-decision-log_EN.md): company B has no direct relationship with that candidate |
| In-house TA: does a CV submitted for company X's JD A automatically "flow" to company X's JD B? | Legitimate in principle (same data controller), but should have an explicit consent / retention mechanism rather than an implicit one |

**Decision to settle before implementing P2:** isolate the DB per tenant by default (the safest legally), and only extend sharing within one tenant (e.g. one agency with many clients) when that tenant confirms it is the lawful data controller of the whole pool.

## 6. Related

- [00-strategic-direction-decision-log_EN.md](00-strategic-direction-decision-log_EN.md): context for excluding sourcing; legal / cost / data-moat reasons
- [02-infrastructure-cost-and-database-choice_EN.md](02-infrastructure-cost-and-database-choice_EN.md): the real cost of running this DB
- [`02-BA-Specification/13-glossary.md`](../02-BA-Specification/13-glossary.md): definition of "Unified candidate profile"
