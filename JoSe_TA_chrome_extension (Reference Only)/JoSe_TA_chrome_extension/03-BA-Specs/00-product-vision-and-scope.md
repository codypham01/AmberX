# 00 — Product Vision & Scope

## Vision statement

> JoSe is an **AI Talent Intelligence Platform**, delivered as a Chrome extension, that turns a Job Description into an explainable, ranked shortlist of candidates drawn from whatever recruiting sources a TA team is actually authorized to use — with the recruiter always in control of the final call.

JoSe is explicitly **not** positioned as "an AI CV scanner." A CV scanner reads one document and spits out keywords. JoSe understands a role, finds and reads candidates at scale, explains *why* each one fits (with confidence and evidence, not just a percentage), and keeps proposing what to do next — while never taking a hiring decision out of human hands.

## Problem statement

Recruiters currently:
- Re-read dozens to hundreds of CVs manually per requisition, with inconsistent, undocumented screening logic between recruiters.
- Cannot easily justify to a hiring manager *why* a given candidate was shortlisted over another.
- Lose time reconciling the same candidate appearing across LinkedIn, a job board, and an internal database as if they were three different people.
- Have no early signal that a JD's requirements are unrealistic for the market until weeks into a stalled search.

## Solution scope

| In scope | Out of scope (this version) |
|---|---|
| JD analysis, weighting, matching, scoring, explainability | Candidate outreach / messaging automation |
| CV parsing (upload, batch, OCR) | Interview scheduling |
| Sourcing across **authorized/connected** sources | Full ATS replacement (JoSe augments an existing ATS, doesn't replace it) |
| Candidate research, dedup/merge, comparison, summary | Payroll, onboarding, or any post-offer HR process |
| Recruiter dashboard, human-in-the-loop controls | Market-wide "scan every CV that exists" claims — explicitly rejected, see [01-TA-Requirements/02-candidate-sourcing-and-search.md](../01-TA-Requirements/02-candidate-sourcing-and-search.md) |
| Talent Market Map, JD Optimization, Recruiter Copilot (P2) | Automated bulk outreach/email generation (P2, future) |

## Users

See [01-TA-Requirements/00-overview-and-personas.md](../01-TA-Requirements/00-overview-and-personas.md) for full persona definitions: TA Specialist (primary), TA Manager (secondary), RecOps/Extension Admin (tertiary).

## Success looks like

- A recruiter can go from JD upload to a defensible Top 10 shortlist inside one browser session.
- Every score a recruiter sees can be explained in one sentence, backed by evidence, without opening a second tool.
- A hiring manager who challenges "why this candidate" gets an answer immediately, not after the recruiter goes back and re-reads the CV.

Full KPI targets: [09-success-metrics-and-kpis.md](09-success-metrics-and-kpis.md).

## Guiding constraints

1. Human-in-the-loop is non-negotiable — see [01-TA-Requirements/10-human-in-the-loop-controls.md](../01-TA-Requirements/10-human-in-the-loop-controls.md).
2. Integration is authorized-sources-only — official API first, browser-assisted session second, never backend credential harvesting. See [04-Integration-Requirements/00-integration-overview-and-principles.md](../04-Integration-Requirements/00-integration-overview-and-principles.md).
3. Every AI output must be explainable and provenance-labeled — see [04-ai-ml-and-explainability-spec.md](04-ai-ml-and-explainability-spec.md).

## MVP cut

See [01-TA-Requirements/15-mvp-prioritization-and-roadmap.md](../01-TA-Requirements/15-mvp-prioritization-and-roadmap.md) for the full P0/P1/P2 breakdown. In one sentence: **P0 proves the core JD→score→explain→shortlist loop using only manually uploaded JDs/CVs, with zero external platform integration required** — integrations are P1+ so integration risk never blocks validating the core product.
