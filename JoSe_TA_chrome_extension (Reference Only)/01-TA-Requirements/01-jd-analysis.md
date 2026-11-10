# 01 — JD Analysis

## Purpose

Before a recruiter can find or evaluate candidates, JoSe must turn an unstructured Job Description into a structured, weighted set of screening criteria — and let the recruiter correct the AI's read of the JD before it drives any downstream matching.

## Actors

- TA Specialist (primary)
- TA Manager (approves/reviews weighting on senior or critical roles)

## Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-JD-001 | The system shall allow a recruiter to upload a JD as PDF or DOCX, or paste raw JD text directly. | P0 |
| FR-JD-002 | The system shall auto-extract from the JD: Job Title, Seniority, Required Skills, Nice-to-have Skills, Years of Experience, Industry, Education, Certification, Language, Location, Salary Range. | P0 |
| FR-JD-003 | The system shall classify each extracted requirement as **Must-have** or **Nice-to-have**, and display this distinction visibly in the UI. | P0 |
| FR-JD-004 | The system shall highlight/flag the requirements it judges most critical to the role (e.g. the requirements most likely to gate a match). | P1 |
| FR-JD-005 | The recruiter shall be able to manually add, edit, remove, or re-classify (must-have ⇄ nice-to-have) any extracted criterion. | P0 |
| FR-JD-006 | The recruiter shall be able to assign a weight (%) to each criterion, with the system enforcing that all weights for a JD sum to exactly 100%. | P0 |
| FR-JD-007 | The system shall provide a sensible default weighting suggestion (AI-proposed) that the recruiter can accept as-is or adjust. | P1 |
| FR-JD-008 | The system shall persist the finalized criteria + weights against the JD/requisition, versioned, so later edits don't silently invalidate prior scoring without recalculation (see [04-jd-cv-matching-and-scoring.md](04-jd-cv-matching-and-scoring.md)). | P0 |
| FR-JD-009 | The system shall support re-uploading/replacing a JD for an existing requisition and shall prompt the recruiter to confirm whether criteria should be re-derived or kept. | P2 |

## Example (from source checklist)

For a "SAP EAM Consultant" JD, AI-proposed weighting might be: SAP EAM 25%, SAP PM 20%, S/4HANA 15%, Project Experience 15%, English 10%, Industry 10%, Education 5% — summing to 100%.

## Business Rules

- BR-JD-01: A JD cannot proceed to candidate matching until its weights sum to 100%.
- BR-JD-02: At least one criterion must be marked Must-have; a JD with zero must-have criteria should prompt a confirmation warning (unusual for a real role).
- BR-JD-03: Weight changes trigger a recalculation event for any candidates already scored against that JD (see FR-MATCH-004).

## Out of scope for this requirement area

- The actual scoring algorithm (see [04-jd-cv-matching-and-scoring.md](04-jd-cv-matching-and-scoring.md)).
- Multi-JD comparison/templates library (candidate for P2 roadmap, not in current scope).

## Dependencies

- Depends on: file upload/parsing capability shared with CV parsing ([03-cv-parsing-and-normalization.md](03-cv-parsing-and-normalization.md)).
- Feeds: Candidate Sourcing ([02-candidate-sourcing-and-search.md](02-candidate-sourcing-and-search.md)) and Matching ([04-jd-cv-matching-and-scoring.md](04-jd-cv-matching-and-scoring.md)).
