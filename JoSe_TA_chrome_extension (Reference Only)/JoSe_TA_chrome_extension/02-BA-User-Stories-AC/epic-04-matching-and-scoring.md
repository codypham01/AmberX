# Epic 04 — JD ↔ CV Matching & Scoring

Maps to: [01-TA-Requirements/04-jd-cv-matching-and-scoring.md](../01-TA-Requirements/04-jd-cv-matching-and-scoring.md)

## Epic goal

Score every candidate against a JD's weighted criteria and surface a trustworthy, explainable Match %, Confidence Score, and Evidence Coverage — never a bare number.

---

### US-MATCH-001 — See a candidate's Overall Match Score
As a TA Specialist
I want to see a 0–100% match score for each candidate against my JD
So that I can quickly triage a large candidate list

Satisfies: FR-MATCH-001, FR-MATCH-002
Priority: P0

Acceptance Criteria:
- AC1 — Given a candidate and a JD with confirmed weights, when scoring runs, then an Overall Match Score between 0–100% is shown.
- AC2 — Given two JDs with different weights, when the same candidate is scored against both, then the scores differ according to each JD's own criteria/weights.

### US-MATCH-002 — Configure match-band thresholds
As a TA Specialist
I want to set my own Strong/Good/Potential/Low Match thresholds
So that the bands match how my team actually talks about candidates

Satisfies: FR-MATCH-003
Priority: P0

Acceptance Criteria:
- AC1 — Given the default thresholds (90/80/70), when I open threshold settings, then I can adjust each cutoff for this requisition.
- AC2 — Given adjusted thresholds, when candidates are displayed, then their band labels (Strong/Good/Potential/Low) reflect the new cutoffs immediately.

### US-MATCH-003 — View the score breakdown
As a TA Specialist
I want to see exactly how a candidate's score was built, criterion by criterion
So that I can defend or question the score

Satisfies: FR-MATCH-005, FR-MATCH-006, FR-MATCH-011
Priority: P0

Acceptance Criteria:
- AC1 — Given a scored candidate, when I open the breakdown, then I see, for each criterion: its weight, the evidence used, and its contribution to the overall score.
- AC2 — Given the breakdown, when I trace any line, then I can see which of the six ranking-engine stages (Hard Filter, Semantic, Experience, Industry, Career Fit, Candidate Quality) produced it.
- AC3 — Given any displayed Match %, when I look for an explanation, then one is always present — the UI has no code path that shows a percentage with no breakdown link.

### US-MATCH-004 — See Confidence Score and Evidence Coverage
As a TA Specialist
I want to see how confident the system is and how much evidence backs a score
So that I don't rank a thin-evidence 91% above a well-supported 89%

Satisfies: FR-MATCH-010, FR-MATCH-012
Priority: P0

Acceptance Criteria:
- AC1 — Given any Match Score display (list or detail), when shown, then Confidence Score and Evidence Coverage are shown alongside it, not hidden behind an extra click.
- AC2 — Given two candidates with similar Match % but different Evidence Coverage, when sorted by default view, then the coverage difference is visually obvious (not just a number to compare manually).

### US-MATCH-005 — Real-time recalculation
As a TA Specialist
I want scores to update when I change weights or criteria
So that I'm always looking at current, not stale, numbers

Satisfies: FR-MATCH-004, BR-MATCH-03
Priority: P0

Acceptance Criteria:
- AC1 — Given a weight change, when saved, then affected candidates are marked stale until recalculated.
- AC2 — Given a stale-marked candidate, when I trigger recalculation, then the new score, breakdown, confidence, and coverage all update together.

### US-MATCH-006 — Re-score a candidate against a different JD
As a TA Specialist
I want to score an existing candidate against a second JD without re-uploading their CV
So that I can consider one candidate for multiple open roles

Satisfies: FR-MATCH-008
Priority: P1

Acceptance Criteria:
- AC1 — Given a parsed candidate already scored on JD A, when I add them to JD B's pipeline, then they're scored against JD B's own criteria without re-parsing the CV.
