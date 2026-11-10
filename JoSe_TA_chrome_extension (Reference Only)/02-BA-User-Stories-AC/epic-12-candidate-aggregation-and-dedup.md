# Epic 12 — Candidate Aggregation & Deduplication

Maps to: [01-TA-Requirements/12-candidate-aggregation-and-deduplication.md](../01-TA-Requirements/12-candidate-aggregation-and-deduplication.md)

## Epic goal

Recognize the same person across sources and give the recruiter a single Unified Candidate Profile instead of fragmented duplicates.

---

### US-DEDUP-001 — Detect a likely duplicate
As a TA Specialist
I want the system to flag when a new candidate is likely the same person as an existing record
So that I don't waste time re-screening someone I've already evaluated

Satisfies: FR-DEDUP-001
Priority: P1

Acceptance Criteria:
- AC1 — Given a new candidate whose name, email, phone, LinkedIn URL, or employment history closely matches an existing record, when added, then I'm shown a "possible duplicate" prompt before it's added as a new, separate candidate.
- AC2 — Given a below-confidence-threshold match, when added, then it is added as a new candidate without a prompt (no false-positive interruption).

### US-DEDUP-002 — Merge or keep separate
As a TA Specialist
I want to review a side-by-side comparison and choose Merge or Keep Separate
So that the final decision is mine, not an automatic guess

Satisfies: FR-DEDUP-002
Priority: P1

Acceptance Criteria:
- AC1 — Given a possible-duplicate prompt, when I open it, then I see both records side by side with differing fields highlighted.
- AC2 — Given the comparison, when I choose Merge, then a Unified Candidate Profile is created; when I choose Keep Separate, then both records remain independent and won't be re-flagged against each other.

### US-DEDUP-003 — Unified Candidate Profile with source traceability
As a TA Specialist
I want a merged profile to show which sources it was built from and to resolve field conflicts visibly
So that I can trust the merged data and see what disagreed

Satisfies: FR-DEDUP-003, FR-DEDUP-004, FR-DEDUP-006
Priority: P1

Acceptance Criteria:
- AC1 — Given a merged profile, when I view it, then I see "Sources: LinkedIn + Internal ATS + Uploaded CV" (or whichever applies).
- AC2 — Given a field where sources disagreed (e.g. different "Current Company"), when viewed, then the conflict is shown, not silently resolved to one value.

### US-DEDUP-004 — Un-merge an incorrect merge
As a TA Specialist
I want to undo a merge if it turns out to be wrong
So that I can correct a mistake without losing data

Satisfies: FR-DEDUP-005
Priority: P2

Acceptance Criteria:
- AC1 — Given a merged profile, when I click "Un-merge," then it splits back into its original source records with their original data intact.
