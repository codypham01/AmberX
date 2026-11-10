# Epic 06 — Candidate Research & Verification

Maps to: [01-TA-Requirements/06-candidate-research-and-verification.md](../01-TA-Requirements/06-candidate-research-and-verification.md)

## Epic goal

Add context beyond the CV using public professional information, and flag inconsistencies — without ever presenting an inference as a confirmed fact.

---

### US-RSCH-001 — Trigger research on a candidate
As a TA Specialist
I want to trigger deeper research on a specific candidate
So that I get more context before deciding to shortlist them

Satisfies: FR-RSCH-001, FR-RSCH-002, FR-RSCH-006
Priority: P1

Acceptance Criteria:
- AC1 — Given a candidate profile, when I click "Research this candidate," then the system looks up public professional information (companies, projects, technologies, industries, certifications) and adds it to the profile.
- AC2 — Given a requisition/candidate I mark "skip research" (privacy-sensitive case), when batch or ad-hoc research runs, then that candidate is excluded.

### US-RSCH-002 — Verify career progression
As a TA Specialist
I want the system to check whether a candidate's career progression looks consistent
So that I can spot red flags before an interview

Satisfies: FR-RSCH-003, FR-RSCH-004
Priority: P1

Acceptance Criteria:
- AC1 — Given sufficient public data, when research runs, then a career-progression summary is added to the profile.
- AC2 — Given a detected inconsistency (e.g. overlapping employment dates), when shown, then it appears as a flag for recruiter judgment, not an automatic disqualification.

### US-RSCH-003 — Provenance-safe research results
As a TA Specialist
I want research findings clearly separated from confirmed CV facts and from AI inference
So that I don't misrepresent unverified information as fact

Satisfies: FR-RSCH-005
Priority: P0

Acceptance Criteria:
- AC1 — Given any research-derived data point, when displayed, then it carries the "Externally researched" label and a source reference.
- AC2 — Given a research result the system isn't confident about, when displayed, then it's shown with an explicit uncertainty note rather than as a plain statement.

### US-RSCH-004 — Research respects source authorization
As a TA Specialist
I want research to only use data my account is entitled to access
So that I never inadvertently create a compliance issue

Satisfies: FR-RSCH-007
Priority: P0

Acceptance Criteria:
- AC1 — Given a data source not connected/authorized for my account, when research runs, then that source is skipped, not silently accessed some other way.
