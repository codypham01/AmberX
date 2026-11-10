# Epic 08 — Candidate Summary & Interview Prep

Maps to: [01-TA-Requirements/08-candidate-summary-and-interview-prep.md](../01-TA-Requirements/08-candidate-summary-and-interview-prep.md)

## Epic goal

Give recruiters and hiring managers a one-page brief and a starting set of interview questions, so nobody has to re-read a full CV to act.

---

### US-SUM-001 — One-page AI candidate summary
As a TA Specialist
I want a one-page AI summary for each candidate
So that I (or a hiring manager) can decide quickly without reading the full CV

Satisfies: FR-SUM-001, FR-SUM-002, FR-SUM-003
Priority: P0

Acceptance Criteria:
- AC1 — Given a scored candidate, when I open "Summary," then it includes Candidate Overview, Key Strengths, Relevant Experience, Match with JD, Key Gaps, Risks/Concerns, and a Recommendation.
- AC2 — Given the summary, when compared to the candidate's score breakdown/explanation, then nothing in the summary contradicts it.

### US-SUM-002 — Suggested interview questions
As a TA Specialist
I want AI-suggested interview questions tailored to the JD and this candidate's specific gaps
So that I walk into the interview prep already knowing what to probe

Satisfies: FR-SUM-004
Priority: P1

Acceptance Criteria:
- AC1 — Given a candidate summary, when I open "Suggested Interview Questions," then each question is traceable to a specific gap, risk, or unconfirmed claim on that candidate.
- AC2 — Given generic candidates with no notable gaps, when questions are generated, then they still relate to the JD's must-have criteria rather than being boilerplate.

### US-SUM-003 — Export/share a summary
As a TA Specialist
I want to export or copy a candidate summary
So that I can send it to a hiring manager over email or Slack

Satisfies: FR-SUM-005
Priority: P1

Acceptance Criteria:
- AC1 — Given a generated summary, when I click "Copy" or "Export," then a clean, shareable version (no internal UI chrome) is produced.

### US-SUM-004 — Edit the AI summary before sharing
As a TA Specialist
I want to edit the AI-generated summary
So that I can add my own judgment before it reaches a hiring manager

Satisfies: FR-SUM-006
Priority: P1

Acceptance Criteria:
- AC1 — Given a generated summary, when I edit any section, then my edited version is what gets exported/shared, with the original AI version still retrievable.
