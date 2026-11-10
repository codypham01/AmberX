# Epic 13 — Talent Market Intelligence & JD Optimization

Maps to: [01-TA-Requirements/13-talent-market-intelligence-and-jd-optimization.md](../01-TA-Requirements/13-talent-market-intelligence-and-jd-optimization.md)

## Epic goal

Show a recruiter how large the realistic candidate pool is for a JD, and when the JD itself is the bottleneck, propose specific, impact-estimated adjustments.

---

### US-MKT-001 — See the Talent Market Map for a JD
As a TA Specialist
I want to see an estimated funnel from total addressable candidates down to Top Tier
So that I can set expectations for how hard this search will be

Satisfies: FR-MKT-001, FR-MKT-004
Priority: P2

Acceptance Criteria:
- AC1 — Given an active JD, when I open the Talent Market Map, then I see a funnel like "Potential Candidates 3,842 → Highly Relevant 214 → Strong Match 87 → Interview-worthy 31 → Top Tier 9."
- AC2 — Given the funnel is shown, when I view it, then it states which connected sources the estimate is based on and that it is an estimate, not a guarantee.

### US-MKT-002 — Skill availability and pool concentration
As a TA Specialist
I want to see which required skill is rarest in the market
So that I know which requirement is actually driving difficulty

Satisfies: FR-MKT-002, FR-MKT-003
Priority: P2

Acceptance Criteria:
- AC1 — Given the Talent Market Map, when I open skill availability, then each required skill shows an approximate rarity/availability indicator within the addressable pool.

### US-JDOPT-001 — JD-too-restrictive detection
As a TA Specialist
I want to be told when my JD's requirements are unusually restrictive for the market
So that I can decide whether to adjust before spending weeks searching

Satisfies: FR-JDOPT-001
Priority: P2

Acceptance Criteria:
- AC1 — Given a JD whose Highly Relevant → Strong Match drop-off is unusually steep, when I view the requisition, then a "JD may be too restrictive" flag appears.

### US-JDOPT-002 — Suggested JD adjustments with impact
As a TA Specialist
I want specific suggested changes to my JD with an estimated candidate-pool impact for each
So that I can make an informed trade-off, not guess

Satisfies: FR-JDOPT-002, FR-JDOPT-003
Priority: P2

Acceptance Criteria:
- AC1 — Given a "too restrictive" flag, when I open suggestions, then each proposed change (e.g. "reduce experience 8→5 years") shows an estimated pool-size impact (e.g. "+140 candidates").
- AC2 — Given a suggestion, when I accept it, then I'm routed to JD weighting/criteria (Epic 01) with the change pre-filled for my confirmation — it is never applied automatically.

### US-JDOPT-003 — Dismiss a JD-optimization suggestion
As a TA Specialist
I want to dismiss a suggestion I don't want to see again for this requisition
So that the suggestion panel doesn't nag me about a decision I've already made

Satisfies: FR-JDOPT-005
Priority: P2

Acceptance Criteria:
- AC1 — Given a JD-optimization suggestion, when I dismiss it, then it does not reappear for this requisition, even after data refreshes.
