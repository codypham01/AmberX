# 12 — Candidate Aggregation & Deduplication

## Purpose

The same person can show up on LinkedIn, in a job board application, in the internal ATS, and as an uploaded CV — often with slightly different or conflicting details. JoSe must recognize this is one candidate, not up to four, and give the recruiter a single, trustworthy Unified Candidate Profile instead of duplicate, fragmented records.

## Actors

- TA Specialist (primary)

## Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-DEDUP-001 | The system shall detect when a newly sourced or newly uploaded candidate likely matches an existing candidate record, using signals including: name, email, phone, LinkedIn profile URL, employment history, education, career timeline, and CV text similarity. | P1 |
| FR-DEDUP-002 | When a likely duplicate is detected, the system shall present the recruiter with a side-by-side comparison and a choice: **Merge** or **Keep Separate.** | P1 |
| FR-DEDUP-003 | On Merge, the system shall combine records into a single **Unified Candidate Profile**, retaining links back to every contributing source record (never discarding the originals). | P1 |
| FR-DEDUP-004 | Where merged sources disagree on a field (e.g. different "Current Company" values), the system shall surface the conflict rather than silently picking one value. | P1 |
| FR-DEDUP-005 | The recruiter shall be able to un-merge a Unified Candidate Profile back into its source records if a merge turns out to be incorrect. | P2 |
| FR-DEDUP-006 | A Unified Candidate Profile shall show which source(s) it was assembled from (e.g. "LinkedIn + Internal ATS + Uploaded CV"), feeding Source Distribution reporting ([09-batch-processing-and-dashboard.md](09-batch-processing-and-dashboard.md)). | P2 |
| FR-DEDUP-007 | Deduplication shall run automatically during batch processing ([09-batch-processing-and-dashboard.md](09-batch-processing-and-dashboard.md)) and during ad-hoc sourcing/upload ([02-candidate-sourcing-and-search.md](02-candidate-sourcing-and-search.md)), with the same matching logic in both paths. | P1 |

## Unified Candidate Profile contents

Current role, total/relevant experience, skills, industries, projects, career trajectory, and an estimated JD fit — assembled from every merged source, each field still traceable to CV-confirmed / externally researched / AI-inference provenance per [05-explainability-and-why-not.md](05-explainability-and-why-not.md).

## Business Rules

- BR-DEDUP-01: A merge suggestion below a configurable confidence threshold must never auto-merge — it always requires explicit recruiter confirmation.
- BR-DEDUP-02: Merging must not silently overwrite the Match Score history of either source record; scores are recalculated fresh against the Unified Candidate Profile.
- BR-DEDUP-03: Field-level conflicts from a merge remain visible on the profile (not just resolved-and-hidden) so a recruiter can revisit the decision later.

## Dependencies

- Depends on: [03-cv-parsing-and-normalization.md](03-cv-parsing-and-normalization.md), [02-candidate-sourcing-and-search.md](02-candidate-sourcing-and-search.md).
- Feeds: [04-jd-cv-matching-and-scoring.md](04-jd-cv-matching-and-scoring.md) (scores a single unified record, not duplicates).
