# JoSe — AI Talent Intelligence Platform (Chrome Extension)

**JoSe** is a Chrome extension that gives Talent Acquisition (TA) professionals an AI co-pilot for the full sourcing-to-shortlist workflow — analyzing job descriptions, sourcing and parsing candidates from whatever authorized platforms a recruiter already uses, scoring and explaining JD↔CV matches with stated confidence and evidence coverage, and keeping a human reviewer in control of every decision. JoSe is positioned as an **AI Talent Intelligence Platform**, not "an AI CV scanner" — the extension is the interface; a backend AI platform (JD Intelligence, Talent Discovery, Candidate Intelligence, Matching & Ranking, and Recruiter Copilot engines) does the heavy lifting behind it.

This repository is the **requirements and specification package** for JoSe, written from the combined perspective of a Business Analyst (BA) and a senior Talent Acquisition (TA) practitioner. It is documentation-only: no extension source code is included yet. It is the input a product/engineering team would use to scope, design, and build the actual `manifest.json`-based Chrome extension (loaded via *Developer Mode → Load unpacked*).

## Source material

This package is derived from and extends three source documents:

1. `AI_Talent_Acquisition_Candidate_Intelligence_Checklist.docx` — the original functional checklist.
2. `AI_Talent_Intelligence_Platform_Product_Concept.docx` — product concept and architecture, which sharpens the compliance posture (authorized/official integrations only — see below), and adds Confidence/Evidence Coverage, candidate deduplication & merge, Talent Market Map, JD Optimization, and the Five Core Engines model.
3. `Work Flow.docx` — a full end-to-end Mermaid flowchart of the product, reproduced in [03-BA-Specs/10-system-architecture-and-data-flow.md](03-BA-Specs/10-system-architecture-and-data-flow.md).

These are reorganized into a structured BA/TA deliverable set and expanded with items the source material implies but does not fully spell out — chiefly the non-functional, security, privacy, and compliance requirements that come with handling candidate PII and third-party platform sessions.

## A note on platform integration

An earlier framing of this product assumed the extension would take a platform's URL, user ID, token, and cookie and use them to directly "control the account" and crawl it. **This package deliberately does not build that.** Per the Product Concept source, JoSe's integration model instead prioritizes official APIs/authorized integrations first, and — only where no API exists — a browser-assisted read scoped to the recruiter's own already-authenticated session, never independent backend crawling using harvested credentials, and never bypassing authentication, CAPTCHA, or rate limits. See [04-Integration-Requirements/00-integration-overview-and-principles.md](04-Integration-Requirements/00-integration-overview-and-principles.md) for the full model.

## Who this is for

| Role | How to use this package |
|---|---|
| Product Owner / Sponsor | Start with [03-BA-Specs/00-product-vision-and-scope.md](03-BA-Specs/00-product-vision-and-scope.md) and [01-TA-Requirements/12-mvp-prioritization-and-roadmap.md](01-TA-Requirements/12-mvp-prioritization-and-roadmap.md) |
| Business Analyst | [01-TA-Requirements](01-TA-Requirements) for the "what and why", [02-BA-User-Stories-AC](02-BA-User-Stories-AC) for dev-ready stories |
| Engineering / Tech Lead | [03-BA-Specs](03-BA-Specs) and [04-Integration-Requirements](04-Integration-Requirements) |
| Recruiter / TA (end user) | [01-TA-Requirements](01-TA-Requirements) describes the day-to-day workflow in business language |
| Security / Legal / Compliance | [03-BA-Specs/06-security-privacy-and-compliance-spec.md](03-BA-Specs/06-security-privacy-and-compliance-spec.md) and [04-Integration-Requirements/06-integration-risk-tos-and-compliance.md](04-Integration-Requirements/06-integration-risk-tos-and-compliance.md) |

## Folder structure

```
01-TA-Requirements/           Business/functional requirements from the recruiter's point of view
                               (what the tool must let a TA do, and why — organized by feature area)

02-BA-User-Stories-AC/        User stories + Given/When/Then acceptance criteria, organized by epic,
                               traceable back to the TA requirements above

03-BA-Specs/                  BA/product specs: vision & scope, data model, scoring engine, AI/ML
                               behavior, UX flows, security & compliance, extension architecture, KPIs

04-Integration-Requirements/  How JoSe connects to LinkedIn, ATS platforms, job boards, and internal
                               candidate databases using user-supplied URL / user ID / token / cookie,
                               and the guardrails that come with that
```

Every file is Markdown. Requirement IDs are stable and are reused across folders so a requirement, its user story, and its spec can be traced to each other:

- `FR-<AREA>-###` — functional requirement (01-TA-Requirements)
- `US-<AREA>-###` — user story (02-BA-User-Stories-AC), each `US` maps to one or more `FR`
- `INT-<PLATFORM>-###` — integration requirement (04-Integration-Requirements)
- `NFR-###` — non-functional requirement

## Personas

| Persona | Summary |
|---|---|
| **Primary — TA Specialist / Recruiter** | Owns requisitions end-to-end: reads JDs, sources and screens candidates, builds shortlists, preps hiring managers. JoSe's main user. |
| **Secondary — TA Manager / Hiring Manager** | Reviews shortlists and dashboards, approves criteria/weighting for senior or high-stakes roles, does not do the raw sourcing. |
| **Tertiary — RecOps / Extension Admin** | Configures which platforms are connected, manages tokens/sessions at a team level, owns compliance and audit posture. |

## Product vision in one line

> Upload a JD → JoSe understands it → searches and reads hundreds of candidates → scores each one against configurable, explainable criteria → surfaces a ranked, compared, summarized Top 10 → the recruiter reviews, adjusts, and decides. AI proposes; the recruiter always disposes.

## Status

Draft v0.1 — requirements and specs only, pending stakeholder review before engineering scoping.
