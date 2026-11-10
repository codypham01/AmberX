# 08 — Candidate Summary & Interview Prep

## Purpose

Recruiters and hiring managers shouldn't need to re-read a full CV to make a decision or prepare for a screen. JoSe condenses everything already gathered into a one-page brief and a starting set of interview questions.

## Actors

- TA Specialist (primary), TA Manager / Hiring Manager (consumer of the summary)

## Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-SUM-001 | The system shall generate a one-page AI summary for each candidate. | P0 |
| FR-SUM-002 | The summary shall include: Candidate Overview, Key Strengths, Relevant Experience, Match with JD, Key Gaps, Risks/Concerns, and a Recommendation. | P0 |
| FR-SUM-003 | The summary shall be consistent with (and never contradict) the explainability data behind the candidate's score ([05-explainability-and-why-not.md](05-explainability-and-why-not.md)). | P0 |
| FR-SUM-004 | The system shall auto-generate Suggested Interview Questions tailored to the JD and to that specific candidate's gaps/risk areas. | P1 |
| FR-SUM-005 | The recruiter shall be able to export or copy a candidate summary (e.g. to share with a hiring manager over email/Slack). | P1 |
| FR-SUM-006 | The recruiter shall be able to edit/annotate the AI-generated summary before sharing it. | P1 |

## Business Rules

- BR-SUM-01: The "Recommendation" line in a summary is advisory language, never a decision status — the actual shortlist/reject decision lives with the recruiter ([10-human-in-the-loop-controls.md](10-human-in-the-loop-controls.md)).
- BR-SUM-02: Suggested interview questions must be traceable to a specific gap or claim (e.g. a question probing an inferred-but-unconfirmed skill), not generic boilerplate.

## Dependencies

- Depends on: [04-jd-cv-matching-and-scoring.md](04-jd-cv-matching-and-scoring.md), [05-explainability-and-why-not.md](05-explainability-and-why-not.md), [06-candidate-research-and-verification.md](06-candidate-research-and-verification.md).
