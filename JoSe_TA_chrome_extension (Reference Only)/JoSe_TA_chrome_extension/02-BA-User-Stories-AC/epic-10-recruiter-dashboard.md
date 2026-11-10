# Epic 10 — Recruiter Dashboard

Maps to: [01-TA-Requirements/09-batch-processing-and-dashboard.md](../01-TA-Requirements/09-batch-processing-and-dashboard.md) (dashboard half)

## Epic goal

Give recruiters and TA managers an at-a-glance view of pipeline health per requisition — and across the team, for managers.

---

### US-DASH-001 — Requisition summary metrics
As a TA Specialist
I want to see total candidates, Qualified/Rejected counts, average experience, and distribution breakdowns
So that I understand my pipeline's shape without opening every candidate

Satisfies: FR-DASH-001
Priority: P1

Acceptance Criteria:
- AC1 — Given an active requisition, when I open its dashboard, then I see total candidates, Qualified, Rejected, Match % distribution, Average Experience, Skill/Location/Seniority/Source Distribution.
- AC2 — Given the dashboard, when compared to the candidate list, then all counts match exactly — no divergent numbers.

### US-DASH-002 — Funnel visualization
As a TA Specialist
I want a visual funnel from Total Candidates to Shortlisted
So that I can see where the pipeline is thinning out

Satisfies: FR-DASH-002
Priority: P1

Acceptance Criteria:
- AC1 — Given a requisition with candidates at every stage, when I view the dashboard, then the funnel (Total → Qualified → Relevant → Strong Match → Shortlisted) is shown as a single visual, with each stage's count.

### US-DASH-003 — Filter dashboard by requisition, date, recruiter
As a TA Manager
I want to filter dashboard data by requisition, date range, and recruiter
So that I can review my team's activity, not just one req at a time

Satisfies: FR-DASH-003
Priority: P2

Acceptance Criteria:
- AC1 — Given a TA Manager role, when I open the team dashboard, then I can filter by any combination of requisition, date range, and recruiter.

### US-DASH-004 — Talent Pool, Skill & Sourcing analytics
As a TA Specialist
I want to see how large the addressable talent pool is and which source is producing my strongest candidates
So that I can decide where to focus sourcing effort

Satisfies: FR-DASH-005, FR-DASH-006
Priority: P2

Acceptance Criteria:
- AC1 — Given a requisition, when I open the Talent Pool panel, then I see the estimated addressable pool (see Epic 13) alongside my current pipeline size.
- AC2 — Given multiple connected sources, when I open Sourcing Analytics, then I see which source has produced the highest average Match % candidates.
