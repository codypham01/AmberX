# 06 — Candidate Research & Verification

## Purpose

A CV is a self-reported document. This area covers JoSe's ability to look beyond the CV using public professional information to add context, verify plausibility, and flag inconsistencies — without ever passing off inference as confirmed fact.

## Actors

- TA Specialist (primary)

## Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-RSCH-001 | The system shall research publicly available professional information about a candidate (e.g. public profile pages) to supplement CV data. | P1 |
| FR-RSCH-002 | The system shall research current/previous companies, relevant projects, technologies, industries, and public certifications where discoverable. | P1 |
| FR-RSCH-003 | The system shall attempt to verify career progression (title/seniority trajectory over time) when sufficient data is available. | P1 |
| FR-RSCH-004 | The system shall identify and surface potential inconsistencies (e.g. overlapping employment dates, title/seniority mismatch between CV and a public profile). | P1 |
| FR-RSCH-005 | The system shall never present an assumption or inference as a confirmed fact — every researched data point must carry a source reference or an explicit confidence/uncertainty note. | P0 |
| FR-RSCH-006 | The recruiter shall be able to trigger research on-demand per candidate, and shall be able to disable/skip external research for a given candidate or requisition (e.g. for privacy-sensitive searches). | P1 |
| FR-RSCH-007 | The system shall only use data sources the recruiter's account/session is entitled to access (no credential sharing or unauthorized scraping) — see [04-Integration-Requirements](../04-Integration-Requirements). | P0 |

## Business Rules

- BR-RSCH-01: Research results are additive context, never a silent input that changes the Overall Match Score without appearing in the explanation ([05-explainability-and-why-not.md](05-explainability-and-why-not.md)).
- BR-RSCH-02: An identified inconsistency must be shown as a flag for recruiter judgment, not as an automatic disqualification.
- BR-RSCH-03: Research must respect candidate privacy — only professional/public information is in scope; no personal social media, no background-check-equivalent data (see [03-BA-Specs/06-security-privacy-and-compliance-spec.md](../03-BA-Specs/06-security-privacy-and-compliance-spec.md)).

## Dependencies

- Depends on: [03-cv-parsing-and-normalization.md](03-cv-parsing-and-normalization.md), platform connections in [04-Integration-Requirements](../04-Integration-Requirements).
- Feeds: [05-explainability-and-why-not.md](05-explainability-and-why-not.md).
