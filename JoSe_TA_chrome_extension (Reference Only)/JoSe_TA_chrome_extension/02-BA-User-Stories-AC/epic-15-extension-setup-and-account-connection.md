# Epic 15 — Extension Setup & Account Connection

Maps to: [04-Integration-Requirements](../04-Integration-Requirements) (extension-side UX for connecting sources)

## Epic goal

Let a recruiter install JoSe and connect the platforms they're authorized to use, through official OAuth/API flows or a clearly-scoped browser-assisted session — never by pasting a raw token/cookie into a form that then hands it to a backend crawler.

---

### US-SETUP-001 — Install and first-run
As a TA Specialist
I want a clear first-run experience after installing the extension
So that I understand what JoSe can and can't do before connecting anything

Satisfies: (Integration Requirements — see [04-Integration-Requirements/00-integration-overview-and-principles.md](../04-Integration-Requirements/00-integration-overview-and-principles.md))
Priority: P0

Acceptance Criteria:
- AC1 — Given a fresh install, when I open the extension for the first time, then I see an explanation of the "authorized and connected sources" model before being asked to connect anything.
- AC2 — Given first-run, when I choose to skip connecting any source, then I can still use JD analysis, manual CV upload/parsing, matching, and scoring (fully local/no-integration MVP path).

### US-SETUP-002 — Connect an official-API source (e.g. an ATS)
As a TA Specialist
I want to connect a platform via its official login/OAuth flow
So that JoSe accesses only what I'm authorized to see, the standard secure way

Satisfies: (see [04-Integration-Requirements/02-ats-integration.md](../04-Integration-Requirements/02-ats-integration.md))
Priority: P1

Acceptance Criteria:
- AC1 — Given a supported ATS with an official API, when I click "Connect," then I'm sent through that platform's own OAuth consent screen, not an in-extension form asking for my password.
- AC2 — Given a successful OAuth connection, when I return to JoSe, then the connection shows as Active with the scope of access granted.

### US-SETUP-003 — Connect a browser-assisted source (no official API)
As a TA Specialist
I want to use a platform that has no official API by simply being logged into it in my browser
So that I can still source from it without handing JoSe my credentials directly

Satisfies: (see [04-Integration-Requirements/01-linkedin-integration.md](../04-Integration-Requirements/01-linkedin-integration.md), [03-job-board-integration.md](../04-Integration-Requirements/03-job-board-integration.md))
Priority: P1

Acceptance Criteria:
- AC1 — Given a platform without an official API, when I navigate to it in my browser while logged in, then JoSe detects the active session and offers to "connect" using that session — no token/cookie is ever displayed to me or asked of me directly.
- AC2 — Given a browser-assisted connection, when my session on that platform expires or I log out, then JoSe's connection status updates to "disconnected — please log in" rather than silently failing.

### US-SETUP-004 — See and manage all connections
As a TA Specialist
I want a single settings screen listing every connected source, its type (official API vs. browser-assisted), and its status
So that I always know what JoSe can currently access

Satisfies: (see [04-Integration-Requirements/00-integration-overview-and-principles.md](../04-Integration-Requirements/00-integration-overview-and-principles.md))
Priority: P0

Acceptance Criteria:
- AC1 — Given any number of connected sources, when I open Settings → Connections, then each is listed with its type, status (Active/Expired/Disconnected), and a Disconnect action.
- AC2 — Given I click Disconnect on a source, when confirmed, then JoSe immediately stops accessing that source and any locally cached session reference is cleared.

### US-SETUP-005 — RecOps manages team-level connections
As a RecOps / Extension Admin
I want to configure which platforms are available for my team and manage the underlying integration credentials centrally
So that individual recruiters don't each have to set up complex integrations themselves

Satisfies: (see [04-Integration-Requirements/05-authentication-and-credential-handling.md](../04-Integration-Requirements/05-authentication-and-credential-handling.md))
Priority: P2

Acceptance Criteria:
- AC1 — Given an admin console, when I enable a platform integration for the team, then it becomes available for individual recruiters to connect their own accounts to (never a shared/pooled login).
- AC2 — Given a team-level integration, when I revoke it, then all recruiters' connections to that platform are disconnected.
