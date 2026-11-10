# TA Requirements — Overview & Personas

## Purpose of this folder

These documents describe **what a Talent Acquisition professional needs the JoSe extension to do**, written in business/functional language, independent of implementation. Each file covers one feature area of the recruiting workflow. Requirements are numbered `FR-<AREA>-###` and are the source of truth that [02-BA-User-Stories-AC](../02-BA-User-Stories-AC) and [03-BA-Specs](../03-BA-Specs) trace back to.

## Feature areas (map of this folder)

| # | File | Feature Area | Source |
|---|---|---|---|
| 1 | [01-jd-analysis.md](01-jd-analysis.md) | JD upload & AI extraction, must-have vs nice-to-have, weighting | Checklist §1 |
| 2 | [02-candidate-sourcing-and-search.md](02-candidate-sourcing-and-search.md) | Sourcing across authorized platforms, Boolean/semantic/NL search | Checklist §2, §13; Product Concept §2, §4 |
| 3 | [03-cv-parsing-and-normalization.md](03-cv-parsing-and-normalization.md) | CV upload, parsing, OCR, normalization | Checklist §3 |
| 4 | [04-jd-cv-matching-and-scoring.md](04-jd-cv-matching-and-scoring.md) | Match score, Confidence, Evidence Coverage, 6-stage ranking engine | Checklist §4; Product Concept §11, §12 |
| 5 | [05-explainability-and-why-not.md](05-explainability-and-why-not.md) | Why-this-candidate, Why-NOT-as-validation, evidence provenance | Checklist §5, §14; Product Concept §7, §8 |
| 6 | [06-candidate-research-and-verification.md](06-candidate-research-and-verification.md) | External research, verification, inconsistency flags | Checklist §6 |
| 7 | [07-shortlist-ranking-and-comparison.md](07-shortlist-ranking-and-comparison.md) | Ranking, filtering, side-by-side comparison | Checklist §7, §8 |
| 8 | [08-candidate-summary-and-interview-prep.md](08-candidate-summary-and-interview-prep.md) | One-page AI summary, suggested interview questions | Checklist §9 |
| 9 | [09-batch-processing-and-dashboard.md](09-batch-processing-and-dashboard.md) | Bulk CV processing, recruiter dashboard, talent/skill/sourcing analytics | Checklist §10, §11 |
| 10 | [10-human-in-the-loop-controls.md](10-human-in-the-loop-controls.md) | Override, manual adjustment, audit trail, AI feedback loop | Checklist §12; Work Flow (feedback loop) |
| 11 | [11-end-to-end-workflow.md](11-end-to-end-workflow.md) | The 12-step journey from JD to interview, plus the 3 feedback loops | Checklist §15; Product Concept (E2E Flow); Work Flow.docx |
| 12 | [12-candidate-aggregation-and-deduplication.md](12-candidate-aggregation-and-deduplication.md) | Cross-source duplicate detection, merge/keep-separate, Unified Candidate Profile | Product Concept §9 |
| 13 | [13-talent-market-intelligence-and-jd-optimization.md](13-talent-market-intelligence-and-jd-optimization.md) | Talent Market Map, addressable pool estimation, JD-too-restrictive detection | Product Concept §10, §13, §14 |
| 14 | [14-recruiter-copilot.md](14-recruiter-copilot.md) | Proactive next-best-action suggestions | Product Concept §16 (5th engine) |
| 15 | [15-mvp-prioritization-and-roadmap.md](15-mvp-prioritization-and-roadmap.md) | P0/P1/P2 scope, five core engines, product vision | Checklist §16, §17; Product Concept §15–17 |
| 16 | [16-non-functional-requirements.md](16-non-functional-requirements.md) | Privacy, security, performance, compliance, localization, fairness | New (BA addition); Product Concept §2 (compliance) |
| 17 | [17-glossary.md](17-glossary.md) | Shared vocabulary | New (BA addition) |

Two additional source documents extend the original checklist: `AI_Talent_Intelligence_Platform_Product_Concept.docx` ("Product Concept") and `Work Flow.docx` (a Mermaid end-to-end flowchart, reproduced in [03-BA-Specs/10-system-architecture-and-data-flow.md](../03-BA-Specs/10-system-architecture-and-data-flow.md)).

## Personas

### P1 — TA Specialist / Recruiter (primary user)

- Owns 5–15 open requisitions at a time, across multiple JDs and seniority levels.
- Spends the majority of the day sourcing, screening, and shortlisting — not writing Boolean strings.
- Success is measured by time-to-shortlist, quality of shortlist (hiring manager acceptance rate), and requisitions closed per month.
- Pain today: manually re-reading dozens of CVs per JD, inconsistent screening criteria between recruiters, no explainable way to justify "why did you pick this person" to a hiring manager.

### P2 — TA Manager / Hiring Manager (secondary user)

- Reviews shortlists, approves scoring criteria/weights for critical or senior roles, consumes the recruiter dashboard.
- Cares about consistency across recruiters on their team and defensibility of screening decisions (bias, fairness, audit).
- Does not source or parse CVs directly but may override weighting policy or reject a shortlist.

### P3 — RecOps / Extension Admin (tertiary user)

- Configures which external platforms (LinkedIn, ATS, job boards, internal CV database) are connected for the team.
- Owns credential/token lifecycle (issuing, rotating, revoking access) and compliance posture — see [04-Integration-Requirements](../04-Integration-Requirements).
- Is the escalation point when a platform integration breaks (session expired, ToS rate-limit hit, layout change).

## Guiding principles (apply to every requirement in this folder)

1. **AI proposes, recruiter disposes.** No AI output silently changes a shortlist or auto-rejects a candidate without a human-visible, human-overridable action.
2. **Every score must be explainable.** A percentage without a criteria → evidence → weight breakdown is not an acceptable output anywhere in the product — and it must come with a Confidence Score and Evidence Coverage so the recruiter knows how much to trust it (see [04-jd-cv-matching-and-scoring.md](04-jd-cv-matching-and-scoring.md)).
3. **Provenance must be labeled.** Information must always be traceable to one of: CV-confirmed, externally researched, or AI inference — never blended into an unqualified "fact."
4. **Configurability over hard-coding.** Criteria and weights are recruiter-editable per requisition; nothing about scoring is a fixed black box.
5. **Authorized sources only, never mass credential harvesting.** JoSe searches and analyzes candidates across *connected and authorized* talent sources — official APIs where available, browser-assisted reads scoped to the recruiter's own session otherwise. It never ingests a platform's user ID/token/cookie into a backend to crawl that platform at scale, and never bypasses authentication, CAPTCHA, or rate limits. See [02-candidate-sourcing-and-search.md](02-candidate-sourcing-and-search.md) and [04-Integration-Requirements](../04-Integration-Requirements).
6. **Missing data means "validate," not "reject."** An absent data point is a gap to check, never grounds by itself for the system to imply a candidate is unsuitable (see [05-explainability-and-why-not.md](05-explainability-and-why-not.md)).
