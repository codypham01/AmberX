# 15 — MVP Prioritization & Roadmap

## Purpose

Not everything in this folder ships at once. This file is the single source of truth for what's P0 (MVP/must-have), P1 (high-value fast-follow), and P2 (advanced/platform), and states the product vision that all of it serves.

## Product vision

> Position JoSe as an **AI Talent Intelligence Platform**, not "an AI CV scanner." Flow: Upload JD → AI understands the JD → search candidates across authorized sources → normalize CVs → research → score → explain the score → produce a Top 10 → compare → recommend a Top 3. Match % must always be configurable and explainable: Criteria + Weight + Evidence → Score. The recruiter always keeps the right to review and override the AI — the AI never decides alone.

The extension itself is the interface / entry point; the core intelligence (JD parsing, CV parsing, entity extraction, semantic matching, scoring, research, ranking) runs in a backend AI platform behind it — see [03-BA-Specs/10-system-architecture-and-data-flow.md](../03-BA-Specs/10-system-architecture-and-data-flow.md). The extension is designed to extend later into ATS integration, internal recruitment database sync, analytics, outreach, and interview intelligence — those are explicitly out of scope for the current roadmap below (P2 at the earliest).

## Five core engines

| # | Engine | What it does | Primary requirement files |
|---|---|---|---|
| 1 | JD Intelligence | Understands the JD | [01-jd-analysis.md](01-jd-analysis.md), [13-talent-market-intelligence-and-jd-optimization.md](13-talent-market-intelligence-and-jd-optimization.md) |
| 2 | Talent Discovery | Finds candidates | [02-candidate-sourcing-and-search.md](02-candidate-sourcing-and-search.md) |
| 3 | Candidate Intelligence | Understands candidates | [03-cv-parsing-and-normalization.md](03-cv-parsing-and-normalization.md), [06-candidate-research-and-verification.md](06-candidate-research-and-verification.md), [12-candidate-aggregation-and-deduplication.md](12-candidate-aggregation-and-deduplication.md) |
| 4 | Matching & Ranking | JD ↔ Candidate | [04-jd-cv-matching-and-scoring.md](04-jd-cv-matching-and-scoring.md), [05-explainability-and-why-not.md](05-explainability-and-why-not.md), [07-shortlist-ranking-and-comparison.md](07-shortlist-ranking-and-comparison.md) |
| 5 | Recruiter Copilot | Recommends what the TA should do next | [14-recruiter-copilot.md](14-recruiter-copilot.md) |

## MVP Feature Checklist

| Priority | Feature | Priority Level | Status |
|---|---|---|---|
| P0 | JD & CV parsing | Must Have | ☐ |
| P0 | JD ↔ CV matching (incl. 6-stage ranking pipeline) | Must Have | ☐ |
| P0 | Configurable weighting | Must Have | ☐ |
| P0 | Match % + Confidence + Evidence Coverage, explainability | Must Have | ☐ |
| P0 | Candidate ranking | Must Have | ☐ |
| P0 | AI candidate summary | Must Have | ☐ |
| P0 | Shortlist / Reject (human-in-the-loop) | Must Have | ☐ |
| P0 | Manual/uploaded CV + authorized-source-only sourcing posture | Must Have | ☐ |
| P1 | Candidate sourcing (LinkedIn, job boards, ATS via official/authorized integration) | High Value | ☐ |
| P1 | Natural-language search | High Value | ☐ |
| P1 | External candidate research | High Value | ☐ |
| P1 | Candidate comparison | High Value | ☐ |
| P1 | Why Yes / Why NOT (validation framing) | High Value | ☐ |
| P1 | Interview questions | High Value | ☐ |
| P1 | Candidate database, search/filter, duplicate detection & merge | High Value | ☐ |
| P1 | AI feedback loop (recruiter decisions inform re-ranking) | High Value | ☐ |
| P2 | ATS / job-board deep integrations, internal recruitment database sync | Advanced | ☐ |
| P2 | Automated outreach, email generation | Advanced | ☐ |
| P2 | Recruitment analytics, Talent Market Map, JD Optimization | Advanced | ☐ |
| P2 | Recruiter Copilot (proactive next-best-action) | Advanced | ☐ |
| P2 | Interview scheduling, candidate pipeline management, interview intelligence | Advanced | ☐ |
| P2 | Learning from recruiter feedback (beyond in-requisition re-ranking) | Advanced | ☐ |

## Rationale for P0 cut line

The MVP is scoped to prove the core loop — JD in, explainable ranked shortlist out, recruiter always in control — using data JoSe can access without any platform integration at all (manual JD upload + manual/batch CV upload). Everything that depends on a live external connection (LinkedIn, ATS, job boards — see [04-Integration-Requirements](../04-Integration-Requirements)) is P1 by design, so the core scoring/explainability engine can be validated before taking on integration risk.
