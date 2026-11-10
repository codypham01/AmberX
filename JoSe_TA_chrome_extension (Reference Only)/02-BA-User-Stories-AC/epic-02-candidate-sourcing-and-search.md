# Epic 02 — Candidate Sourcing & Search

Maps to: [01-TA-Requirements/02-candidate-sourcing-and-search.md](../01-TA-Requirements/02-candidate-sourcing-and-search.md)

## Epic goal

Let a recruiter find candidates across every authorized, connected source without hand-writing Boolean strings — while keeping the product honest about the fact that it only searches what it's actually connected to.

---

### US-SRC-001 — Natural-language candidate search
As a TA Specialist
I want to describe the candidate I need in plain language
So that I don't have to construct Boolean search strings myself

Satisfies: FR-SRC-004, FR-SRC-005
Priority: P1

Acceptance Criteria:
- AC1 — Given a search box, when I type "5–8 year SAP EAM consultants in Vietnam with S/4HANA experience, preferably manufacturing background," then the system shows the structured criteria it derived (role/skill, experience range, location, required vs. preferred) before running anything.
- AC2 — Given the derived criteria preview, when I edit any field, then the edit is reflected before I confirm the search.
- AC3 — Given a query the system can't confidently parse, when I submit it, then I'm shown which parts were understood and asked to clarify the rest — never silently dropped.

### US-SRC-002 — Structured filter search
As a TA Specialist
I want to filter candidates by skill, title, company, industry, location, seniority, and years of experience
So that I can search precisely when I already know exactly what I want

Satisfies: FR-SRC-003
Priority: P1

Acceptance Criteria:
- AC1 — Given the search screen, when I set two or more filters, then results satisfy all of them (AND logic) by default.
- AC2 — Given active filters, when I clear one, then results update without re-running the whole search from scratch.

### US-SRC-003 — Search across connected sources
As a TA Specialist
I want one search to cover every source I'm connected to (LinkedIn, job boards, internal DB, uploaded CVs, referrals)
So that I don't have to repeat the same search per platform

Satisfies: FR-SRC-001, FR-SRC-002
Priority: P1

Acceptance Criteria:
- AC1 — Given I am connected to 3 of 5 supported sources, when I search, then results are pulled from those 3, and the other 2 are shown as "not connected" rather than silently omitted.
- AC2 — Given results from multiple sources, when displayed, then each candidate card shows which source(s) it came from.

### US-SRC-004 — Connection status and graceful degradation
As a TA Specialist
I want to clearly see whether each source is connected and get a real error (not an empty result) when it isn't
So that I never mistake "not connected" for "no matching candidates"

Satisfies: FR-SRC-008
Priority: P0

Acceptance Criteria:
- AC1 — Given a source's session has expired, when I run a search including that source, then I see a distinct "reconnect required" state for that source, not zero results.
- AC2 — Given a source is fully disconnected, when I open search, then that source is visibly marked disconnected before I even search.

### US-SRC-005 — De-duplicated search results
As a TA Specialist
I want the same person found on multiple sources to appear once, not as duplicate cards
So that my results list reflects actual candidate count, not raw record count

Satisfies: FR-SRC-007
Priority: P1

Acceptance Criteria:
- AC1 — Given a candidate matched on both LinkedIn and the internal DB, when results are shown, then they appear as one card citing both sources (full merge behavior: see Epic 12).

### US-SRC-006 — Authorized-sources-only sourcing
As a TA Specialist
I want every search to only use sources I'm authorized to access, via official APIs or my own logged-in session
So that I'm never exposed to a compliance or ToS violation without knowing it

Satisfies: BR-SRC-03, BR-SRC-04
Priority: P0

Acceptance Criteria:
- AC1 — Given no connected source supports a requested platform via official API or authorized session, when I try to search it, then the system refuses and explains why, rather than attempting a workaround.
- AC2 — Given any active source connection, when I inspect its status (see Epic 15), then I can see whether it's an official API integration or a browser-assisted session-scoped connection.
