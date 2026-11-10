# Epic 11 — Human-in-the-Loop Controls

Maps to: [01-TA-Requirements/10-human-in-the-loop-controls.md](../01-TA-Requirements/10-human-in-the-loop-controls.md)

## Epic goal

Guarantee the recruiter has final say over every AI output, with every override captured for audit and consistency.

---

### US-HITL-001 — Override a Match Score
As a TA Specialist
I want to manually override a candidate's Match Score
So that my own judgment can take precedence when I disagree with the AI

Satisfies: FR-HITL-001
Priority: P0

Acceptance Criteria:
- AC1 — Given a scored candidate, when I set an override score, then the candidate list shows my override value, visually marked as "recruiter override," with the original AI score still viewable.
- AC2 — Given an overridden candidate, when I remove the override, then the original AI score is restored (not lost).

### US-HITL-002 — Adjust criteria and weights after initial analysis
As a TA Specialist
I want to add, remove, or reweight criteria after the JD's initial analysis
So that I can correct a misconfiguration I only notice once I see real candidates

Satisfies: FR-HITL-003, FR-HITL-004
Priority: P0

Acceptance Criteria:
- AC1 — Given an active requisition, when I add/remove a criterion or change a weight, then affected candidates are marked stale for recalculation (see US-MATCH-005).

### US-HITL-003 — Add notes to a candidate
As a TA Specialist
I want to add free-text notes visible to other recruiters/managers on the requisition
So that context isn't lost between people working the same pipeline

Satisfies: FR-HITL-005
Priority: P0

Acceptance Criteria:
- AC1 — Given a candidate profile, when I add a note, then it's visible to anyone else with access to that requisition, timestamped and attributed to me.

### US-HITL-004 — Shortlist or reject with a reason
As a TA Specialist
I want to explicitly shortlist or reject a candidate, giving a reason for rejection
So that the decision and its rationale are captured, not just implied

Satisfies: FR-HITL-006, FR-HITL-007
Priority: P0

Acceptance Criteria:
- AC1 — Given a candidate, when I click Reject, then I'm prompted for a reason (from a configurable list or free text) before the rejection is finalized.
- AC2 — Given a candidate, when I click Shortlist, then it moves to the requisition's shortlist view immediately.

### US-HITL-005 — On-demand recalculation
As a TA Specialist
I want to trigger a recalculation whenever I want, not just automatically
So that I control when scores update, especially mid-review

Satisfies: FR-HITL-008
Priority: P0

Acceptance Criteria:
- AC1 — Given any pending changes affecting scores, when I click "Recalculate," then all stale candidates update together.

### US-HITL-006 — Audit trail of every override/decision
As a TA Manager
I want a full audit log of overrides, weight changes, and shortlist/reject decisions
So that I can review consistency and defend decisions if challenged

Satisfies: FR-HITL-009
Priority: P0

Acceptance Criteria:
- AC1 — Given any override, weight change, or shortlist/reject action, when it happens, then it's logged with recruiter identity, timestamp, and before/after values.
- AC2 — Given the audit log, when a TA Manager opens it for a requisition, then entries are shown chronologically and are exportable.

### US-HITL-007 — Bulk action confirmation
As a TA Specialist
I want to be shown exactly how many candidates a bulk action will affect before it runs
So that I never accidentally reject/shortlist more than intended

Satisfies: BR-HITL-03
Priority: P1

Acceptance Criteria:
- AC1 — Given a bulk action like "reject all below 70%," when I trigger it, then I see a confirmation naming the exact count affected before it executes.

### US-HITL-008 — Override loop back into re-scoring
As a TA Specialist
I want an "Override" decision to route me into adjusting criteria/weights, not just log a number
So that I can fix the actual misconfiguration, not just patch one candidate

Satisfies: FR-HITL-010, BR-HITL-04
Priority: P1

Acceptance Criteria:
- AC1 — Given I select "Override" (as opposed to Shortlist/Reject) on a candidate, when I confirm, then I'm taken to criteria/weight adjustment for the requisition, with a note on why I overrode this candidate pre-filled if provided.
- AC2 — Given the feedback loop has re-ranked remaining candidates based on my decisions, when I view the pool, then re-ranked results are visibly distinguished from the original pass, and no candidate was auto-shortlisted or auto-rejected by the loop itself.
