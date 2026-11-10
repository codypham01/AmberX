# 00 — Strategic Direction Decision Log

> English version of [00-strategic-direction-decision-log.md](00-strategic-direction-decision-log.md) (Vietnamese). Both versions carry the same content; when one changes, the other changes in the same pass.

## 1. Purpose of this document

Records the chain of reasoning that led to choosing **AmberX** (not a JoSe-style sourcing direction) as the guide for scope, and to choosing a first build slice smaller than the official P0. This is a decision log, not a spec. The spec lives in [`02-BA-Specification`](../02-BA-Specification).

## 2. Starting context

The project folder already held two document sets describing the same core idea in two forms:

| Document set | Form | Status |
|---|---|---|
| `01-User-Requirements` + `02-BA-Specification` (AmberX) | Standalone web platform / SaaS | Main spec, in development |
| [`JoSe_TA_chrome_extension (Reference Only)`](../JoSe_TA_chrome_extension%20(Reference%20Only)) | Chrome extension | Reference only, not the direction being followed |

The initial question: from everything available, which direction could be exploited — app, service, extension, solution?

## 3. Three directions considered

| # | Direction | Description | Assessment |
|---|---|---|---|
| 1 | Chrome Extension (JoSe) | Light MVP, manual JD/CV upload, no platform integration needed, fast to market, distributed through the Chrome Web Store | Good for go-to-market speed, but JoSe's long-term vision (5 core engines) has **Talent Discovery** + **Talent Market Intelligence**, i.e. sourcing / finding candidates, as P1/P2 pillars |
| 2 | SaaS Platform (AmberX) | Full platform: JD/CV upload, Privacy Gate, scoring engine, explainability, analytics accumulating over time | Heavier to build, but **removes sourcing from scope permanently** in the product definition itself |
| 3 | Resold API/engine (white-label) | Package just the Privacy Gate + Scoring/Explainability engine and sell it to ATSs that already have customers | Low effort, but needs an ATS partner first; kept for later or in parallel |

**Decision:** follow direction 2 (AmberX) as the scope guide. From direction 1, keep only the **extension form factor** (not its sourcing vision) as a distribution channel to consider later. Keep direction 3 for later.

## 4. Why automated sourcing was excluded (even though it is very attractive as a product)

Three independent reasons, each strong enough on its own to exclude it:

### 4.1 AI cost has no ceiling

- **Upload-first**: cost is bounded by the number of CVs the recruiter chooses to put in (e.g. 50–300 CVs per batch). It is known in advance, can be priced per CV or batch, and margins are predictable.
- **Automated sourcing**: to find 10 good candidates, the AI must scan and filter hundreds to thousands of raw profiles. Most are rejected at the first step but still cost tokens to read. There is no cost ceiling, and it cannot be priced as a fixed package without the risk of losing money.

### 4.2 Incumbents' data moat is a battle lost in advance

LinkedIn, large ATSs, and job boards (VietnamWorks, TopCV...) have network effects built up over years. JDs and CVs *flow into* their systems through the original recruiting workflow; they don't have to "go looking". Competing on "having the data" against those who already hold the database is an unwinnable fight for a new product.

### 4.3 Legal risk / API lock-out

- **Data ownership (data controller)**: when a candidate uploads a CV to LinkedIn, LinkedIn is the direct collector with its own legal basis. When a third party uses an API to "retrieve" that data, it becomes a processor with no direct relationship to the candidate. That breaches the spirit of the GDPR and of Decree 13/2023/NĐ-CP (Vietnam) on processing PII without a direct basis or consent.
- Conversely, when **the recruiter uploads CVs they received themselves** (submitted directly by candidates, or exported from their company's ATS), the recruiter is already the lawful data controller, and the product is only a data processor acting on their behalf. That is a much safer legal position.
- **LinkedIn's API is closed to independent third parties**: Recruiter System Connect is granted only to ATS partners with a formal contract, with no self-serve signup. Scraping has legal precedent (hiQ Labs v. LinkedIn), and the terms of service keep tightening (rate limits, bot detection, account bans). It is not a stable foundation for a long-term product.

**Conclusion:** the product should sit at the layer of "processing data the recruiter lawfully owns", not "fetching data on their behalf". This is the boundary that [`02-BA-Specification/00-product-vision-and-scope.md` §4.2](../02-BA-Specification/00-product-vision-and-scope.md) already draws ("External candidate sourcing / web crawling of profiles": out of scope, not only at P0 but permanently).

## 5. Claude API architecture — clearing up an early misunderstanding

The question asked: "if we use the Claude API directly, must users have Claude?"

**Answer:** No. The distinction:

| | Claude.ai (consumer) | Claude API (Anthropic API) |
|---|---|---|
| Who pays | The end user, with their own account | The product owner (you), one account for all users |
| Does the end user need to know what Claude is? | Yes | No, they only see your app / extension |
| Where the API key is kept | — | Only on the backend, never in a client or extension (matches `CI-5` in [`04-claude-integration-spec.md`](../02-BA-Specification/04-claude-integration-spec.md)) |

The right architecture: `Extension/Web UI → Your backend (holds the key, runs the Privacy Gate) → Anthropic API`.

### 5.1 The risk of the product owner's account "running out of tokens"

Follow-up question: if my account runs out of tokens, can users still use it?

- The API is **billed by top-up** (prepaid credit / auto-recharge), not a fixed subscription-style quota, so it is under control if spending is monitored.
- It is still a real single point of failure, and the spec already accounts for it:
  - **Budget controls** (`ai_configuration.monthly_budget`, see [`04-claude-integration-spec.md §8`](../02-BA-Specification/04-claude-integration-spec.md)): warning thresholds before the limit is reached; the hard stop **pauses batches without crashing the app**, jobs keep a waiting state and can resume.
  - **Rate limit / 429**: usage tiers rise with steady spending; retry with backoff + fallback model when needed (§7).
  - **Prompt caching + Batch API** cut costs by ~50%, already in the spec (§5–6), which lowers the risk of "burning the budget" at small scale.
- This is a normal operating risk for every SaaS that resells AI (Notion AI, Perplexity...), not a defect specific to this architecture. It is handled by pricing with a margin over API cost plus early billing alerts (50% / 80%), not by avoiding the API.

## 6. Decision on the "first step" (first build)

**Conclusion:** AmberX is the right guide for scope and architecture, but the "first step" **should not be building the whole official P0** (which already includes full RBAC, a resumable batch orchestrator, dashboards). That is still a whole platform. Cut one more level, keeping only the core loop on which all product value depends.

### 6.1 What the first build should have

| # | Item | Notes |
|---|---|---|
| 1 | Upload 1 JD + many CVs | Single / multi-file first; ZIP / folder not needed yet |
| 2 | Basic CV parsing | Normalize into a candidate record |
| 3 | Minimal anonymization | Hide name, email, phone, address, photo; full multi-country NER not needed yet |
| 4 | **Privacy Gate as a hard stop** | Must not be dropped even in the smallest build. It is the reason the product exists (§4.3) |
| 5 | Call Claude with the specified system prompt + schema | Evidence + provenance; the AI **does not** return a score (see [`04-claude-integration-spec.md`](../02-BA-Specification/04-claude-integration-spec.md)) |
| 6 | Scoring Engine computes the score from evidence | The platform computes it, not the model (AD-1) |
| 7 | UI: ranked list + explanatory breakdown | Enough to prove the loop "JD in → explained shortlist out" |

### 6.2 What should be deferred

| # | Item | Why deferred |
|---|---|---|
| 1 | Multi-role RBAC (P4 HRBP, P5 Admin) | **Settled in §8**: exactly 1 account (`admin`) for the first build, not "1–2 roles"; see the reasons there |
| 2 | Resumable batch orchestrator / complex queue | Small batches can run sequentially in the first build |
| 3 | TA performance analytics / dashboards (all of P1) | Only trustworthy once real screening data exists (principle in [`01-User-Requirements/00-overview-and-personas.md` §3](../01-User-Requirements/00-overview-and-personas.md)) |
| 4 | Deduplication service, multi-JD matching (P2) | Outside the scope of proving the core loop |
| 5 | Full-format PDF/Excel export | Simple CSV is enough for testing |

### 6.3 On the interface form (web app vs. extension)

The scope decision (§3–4) and the interface-form decision are two independent axes. AmberX can stay the core spec (backend, Privacy Gate, Scoring Engine, Explainability) while still considering a thin extension as a later distribution channel (recruiters work in the browser all day), as long as it only calls the same backend and does not inherit JoSe's sourcing vision. This decision **does not need to be settled for the first build**.

## 7. Next step

When ready to code, turn §6.1 into a concrete technical plan: proposed stack, folder structure, implementation order, following [`02-BA-Specification`](../02-BA-Specification) and [`03-Workflows`](../03-Workflows) for detailed behavior.

## 8. Settled: single-user, not "1–2 roles" (2026-09-10)

Starting from a seemingly unrelated question (picking a cheap/free DB for AmberX), the discussion tightened the decision in §6.2 item 1:

| Question | Conclusion |
|---|---|
| Which cheap/free DB fits? | **Neon + Cloudflare R2** for P0; details and alternatives in [02 §3.1](02-infrastructure-cost-and-database-choice_EN.md). Note: SQLite-based options (Turso, Cloudflare D1) are **excluded** because they have no in-database RLS/roles and are hard to leave *(correction 2026-09-11: previously written as "because they have no `pgvector`", which is wrong for Turso)*. Full scorecard: [`06-Database-Reference`](../06-Database-Reference/README.md) |
| Does 180–365-day retention keep the DB light? | Yes, especially original CV files in object storage; deletes must actually free space, not just mark rows deleted |
| Is multi-user or single-user better for the build? | **Single-user**, because that is how the product is actually used (1 person), and the schema already supports `organization_id` / `role`, so keeping it costs nothing |
| Does single-user cost effort to "fix" later? | No. With no code yet, single-user means *less work* (no RBAC enforcement, team scoping, or role-based UI), not rework |

**Final decision:** P0 runs exactly **one account** (`admin`), not "1–2 roles" as in the original wording of §6.2. The schema, privacy controls, and audit trail stay exactly as in the original spec; only multi-user enforcement and UI are deferred. Reflected in [`02-BA-Specification/00-product-vision-and-scope.md` §8.1](../02-BA-Specification/00-product-vision-and-scope.md), with matching notes in [07](../02-BA-Specification/07-security-compliance-and-data-governance-spec.md), [01](../02-BA-Specification/01-functional-architecture-overview.md), [09](../02-BA-Specification/09-ux-ui-and-screen-spec.md), workflow [03-Workflows/04](../03-Workflows/04-timeframe-reporting-workflow.md), the persona doc [01-User-Requirements/00](../01-User-Requirements/00-overview-and-personas.md), and both [User Guide](../04-User-Guide) versions.

The move to multi-user (named **P1.5 — Multi-user**) happens when a second user genuinely needs access, not on a set date.

## 9. Talent supply & JD effectiveness: does it break the "no sourcing" decision? (2026-11-09)

Question: we want to know which jobs have many or few candidates in which city, region, or country; which jobs are easy or hard to fill; whether supply is rising or falling; and how to write a JD that attracts many candidates. That sounds like JoSe's "Talent Market Intelligence", which §4 excluded.

| Question | Conclusion |
|---|---|
| Do we need to crawl job boards / LinkedIn to answer it? | **No.** Every number is computed from CVs the organization **has received** (upload-first), so cost stays bounded as in §4.1 |
| Then where do "whole market" figures come from? | A `market_benchmark` table that an admin **enters by hand** from published reports (TopDev, VietnamWorks/Navigos...), always with source, period, and reliability; shown separately and **never** blended into internal formulas |
| Does it add AI cost? | No. Supply analytics are pure SQL / aggregates. The JD Check is rule-based; a Claude JD rewrite suggestion is optional and sends only the JD (after a PII scan), never candidate data |
| Legal / privacy risk? | Only the current city of residence (generalized) is used; place of origin / household registration is removed entirely; groups < 5 people are hidden; supply figures **never** affect a candidate's score |
| Does it need history before it is usable? | Yes, for the analytics part (P1). That is why posting date, posting channels, work mode, and "all applicants or pre-screened" must be **recorded** from P0; they cannot be back-filled |

**Decision:** include the feature as **analytics on the organization's own data + hand-curated reference benchmarks**, not sourcing. Spec: [`02-BA-Specification/14`](../02-BA-Specification/14-talent-supply-and-jd-effectiveness-spec.md); requirements FR-020 – FR-022; workflow [`03-Workflows/05`](../03-Workflows/05-talent-supply-and-jd-check-workflow.md); reference figures and sources: [03](03-talent-supply-and-jd-market-reference_EN.md). Phasing: data fields in P0, JD Check in P0.5, analytics in P1, statistical models in P2.

## 10. Which CVs get offers: is it used for scoring? (2026-11-09)

Question: we want to know how CVs that get offers are written, and how CVs that don't are written. The risk is that this turns into a hidden "CV quality score" that penalizes people who write weak CVs despite being qualified, or that it amplifies bias (career gaps, photos, employer / school names).

| Question | Conclusion |
|---|---|
| Does it add AI cost? | **No.** CV signals are computed deterministically from data that exists after scoring; the report is SQL over `cv_signal_snapshot` × `pipeline_event` |
| Are CV signals used to add or subtract points? | **Never** (`SPEC-CVS-007`, `SPEC-SCORE-010`). If a content signal looks important, the recruiter adds a criterion through the versioned, audited configuration flow |
| Is a "CV quality score" shown per candidate? | **No** (`SPEC-CVS-008`): it would be a hidden score outside the explainability chain |
| How do we separate "well-written CV" from "strong candidate"? | Always compare **within the same score band** (score-adjusted lift), shown next to the raw figure and the sample size |
| How are gaps, photos, and well-known employers / schools used? | As "proxy" signals, only in the bias-check panel for admins; ≤ 0.8× at equal score is a fairness finding and is audited |
| Is CV-writing feedback sent to candidates? | No. The product sends nothing outward (§4) |
| When is it usable? | `cv_signal_snapshot` is written from P0; the report is P1. Offers are rare, so a single user typically needs 6–12 months of data per job category |

**Decision:** include it as **group analytics on the organization's own data + a bias check**, not a CV-scoring tool. Spec: [`02-BA-Specification/15`](../02-BA-Specification/15-cv-signals-and-hiring-outcome-spec.md); requirements FR-023 – FR-024; workflow [`03-Workflows/06`](../03-Workflows/06-cv-signals-and-outcome-workflow.md); research reference: [04](04-cv-signals-and-offer-reference_EN.md).
