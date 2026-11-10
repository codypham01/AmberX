# Epic 14 — Recruiter Copilot

Maps to: [01-TA-Requirements/14-recruiter-copilot.md](../01-TA-Requirements/14-recruiter-copilot.md)

## Epic goal

Proactively tell the recruiter what's worth their attention right now, always linking straight to the relevant action.

---

### US-COPILOT-001 — Proactive suggestions on the dashboard
As a TA Specialist
I want to see proactive suggestions like "40 new candidates match this JD" or "12 candidates unreviewed for 5+ days"
So that I don't have to remember to go check

Satisfies: FR-COPILOT-001, FR-COPILOT-002
Priority: P2

Acceptance Criteria:
- AC1 — Given new data since my last visit (new matches, aging unreviewed candidates, a JD's dropping Strong Match rate), when I open the dashboard, then relevant suggestions appear.
- AC2 — Given a suggestion, when I click it, then I land directly on the filtered/relevant screen, not a generic notification page.

### US-COPILOT-002 — Dismiss suggestions
As a TA Specialist
I want to dismiss a suggestion or a whole category of suggestions
So that Copilot doesn't become noise

Satisfies: FR-COPILOT-003
Priority: P2

Acceptance Criteria:
- AC1 — Given a suggestion, when I dismiss it, then it doesn't reappear for that specific trigger.
- AC2 — Given a suggestion category, when I disable it in settings, then no suggestions of that category appear again until re-enabled.

### US-COPILOT-003 — Copilot never auto-executes
As a TA Specialist
I want any Copilot suggestion involving a bulk action to always require my confirmation
So that I stay in control of my pipeline

Satisfies: BR-COPILOT-01
Priority: P0

Acceptance Criteria:
- AC1 — Given a suggestion proposing a bulk action (e.g. pre-filtering candidates sharing a rejection reason), when I click it, then I land on a confirmation screen showing what would be affected — nothing executes until I explicitly confirm.
