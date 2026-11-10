# Epic 07 — Shortlist, Ranking & Comparison

Maps to: [01-TA-Requirements/07-shortlist-ranking-and-comparison.md](../01-TA-Requirements/07-shortlist-ranking-and-comparison.md)

## Epic goal

Turn a scored candidate pool into a manageable, defensible shortlist through ranking, filtering, and side-by-side comparison.

---

### US-RANK-001 — Ranked candidate list
As a TA Specialist
I want candidates ranked by Match % by default
So that the strongest fits are always at the top

Satisfies: FR-RANK-001, FR-RANK-003
Priority: P0

Acceptance Criteria:
- AC1 — Given a scored candidate pool, when I open the requisition, then candidates are listed in descending Match % order.
- AC2 — Given a large pool, when I open the list, then a "Top 10" (or configurable N) view is available as a one-click filter.

### US-RANK-002 — Filter the ranked list
As a TA Specialist
I want to filter by location, salary, availability, skills, seniority, and experience
So that I can narrow to candidates who are actually workable, not just high-scoring

Satisfies: FR-RANK-002, FR-RANK-004, BR-RANK-01
Priority: P1

Acceptance Criteria:
- AC1 — Given the ranked list, when I apply a location filter, then results narrow instantly without changing anyone's underlying Match Score.
- AC2 — Given multiple filters, when combined, then results satisfy all of them.

### US-CMP-001 — Compare candidates side by side
As a TA Specialist
I want to select several candidates and see them in one comparison table
So that I can make a final call without flipping between profiles

Satisfies: FR-CMP-001, FR-CMP-002
Priority: P1

Acceptance Criteria:
- AC1 — Given 2–6 selected candidates, when I open "Compare," then a table shows Overall Match, Key Skills, Relevant Experience, Industry, Language, Seniority, and Main Gaps for each.
- AC2 — Given the comparison table, when I remove or add a candidate, then the table updates without restarting the comparison.

### US-CMP-002 — AI recommendation in comparison
As a TA Specialist
I want the AI to suggest which compared candidate looks like the best fit, with reasons
So that I have a starting point for my own judgment

Satisfies: FR-CMP-003, BR-CMP-01
Priority: P1

Acceptance Criteria:
- AC1 — Given a comparison table, when displayed, then an AI recommendation appears naming one candidate and citing reasons traceable to their existing score breakdown (no new unexplained reasoning).
- AC2 — Given the AI recommendation, when I disagree, then I can select a different candidate as my shortlist choice with no extra friction.
