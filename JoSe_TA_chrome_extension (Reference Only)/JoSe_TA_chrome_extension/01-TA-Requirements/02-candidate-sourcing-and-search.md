# 02 — Candidate Sourcing & Search

## Purpose

Once a JD's criteria are set, the recruiter needs to pull candidates in from wherever they already live — LinkedIn, job boards, the company's own ATS, an internal CV database, a candidate pool, or a referral list — without leaving the browser tab they're working in, and without having to hand-write Boolean strings.

## Positioning: "authorized and connected sources," not "the whole market"

JoSe searches and analyzes candidates **across connected and authorized talent sources** — it does not, and must not be marketed or designed as, a tool that "scans every CV on the market." The candidate pool JoSe can search is bounded by whatever sources are actually connected and by what the recruiter's own account is entitled to see on each one (see [12-talent-market-intelligence-and-jd-optimization.md](12-talent-market-intelligence-and-jd-optimization.md) for how the addressable pool is measured and communicated to the recruiter). This is a product-positioning constraint as much as a technical one — see [04-Integration-Requirements/00-integration-overview-and-principles.md](../04-Integration-Requirements/00-integration-overview-and-principles.md) for the underlying integration model.

## Actors

- TA Specialist (primary)

## Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-SRC-001 | The system shall support sourcing candidates from: LinkedIn, external job boards, an internal CV database, a recruitment/ATS database, manually uploaded CVs, an existing candidate pool, a referral database, and public professional profiles. | P1 |
| FR-SRC-002 | The system shall support keyword search, Boolean search (AND/OR/NOT, exact phrase), and semantic (meaning-based) search across connected sources. | P1 |
| FR-SRC-003 | The system shall support structured filters: skill, job title, company, industry, location, seniority, years of experience. | P1 |
| FR-SRC-004 | The system shall support **natural-language search**: the recruiter describes the candidate they want in plain English/Vietnamese, and the system converts this into structured search criteria automatically. | P1 |
| FR-SRC-005 | The system shall show the recruiter the structured criteria it derived from a natural-language query *before* executing the search, and allow editing prior to running it. | P1 |
| FR-SRC-006 | The system shall let the recruiter save a search (query + filters) for reuse on similar future requisitions. | P2 |
| FR-SRC-007 | The system shall de-duplicate candidates that appear across multiple connected sources (e.g. same person found on LinkedIn and in the internal database) before presenting results. | P1 |
| FR-SRC-008 | Where a source requires an active user session/credentials (LinkedIn, ATS, job board), the system shall clearly indicate connection status and degrade gracefully (informative error, not a silent empty result) when a session is expired or unavailable — see [04-Integration-Requirements](../04-Integration-Requirements). | P0 |
| FR-SRC-009 | The system shall respect and surface each source's usage constraints (e.g. rate limits) to the recruiter rather than silently throttling or failing. | P1 |

## Example (from source checklist)

> "Find me 5–8 year SAP EAM consultants in Vietnam who have S/4HANA implementation experience and preferably manufacturing background."

The system parses this into: Role/Skill = SAP EAM, Experience = 5–8 years, Location = Vietnam, Required = S/4HANA implementation experience, Preferred = manufacturing industry background — then searches, filters, matches, ranks, and explains results (full flow detailed in [11-end-to-end-workflow.md](11-end-to-end-workflow.md)).

## Business Rules

- BR-SRC-01: A search cannot execute against a source the extension is not currently connected/authenticated to; the recruiter must be prompted to (re)connect.
- BR-SRC-02: Sourcing actions must never post, message, or modify anything on a connected platform without explicit recruiter action (read-only by default — see [04-Integration-Requirements/00-integration-overview-and-principles.md](../04-Integration-Requirements/00-integration-overview-and-principles.md)).
- BR-SRC-03: The system shall never require or accept a platform's User ID, API token, or session cookie for the purpose of scraping that platform's data at scale from a backend, independent of the recruiter's own active, authenticated browsing session. Sourcing is limited to: (a) official/authorized APIs, or (b) browser-assisted reads scoped to what the recruiter's own logged-in session already renders. See [04-Integration-Requirements/00-integration-overview-and-principles.md](../04-Integration-Requirements/00-integration-overview-and-principles.md) and [00-integration-overview-and-principles.md §Prohibited patterns](../04-Integration-Requirements/00-integration-overview-and-principles.md).
- BR-SRC-04: The system shall never bypass authentication, CAPTCHA, or a platform's rate limits/security controls to source candidates.

## Dependencies

- Depends on: platform connections defined in [04-Integration-Requirements](../04-Integration-Requirements).
- Feeds: CV Parsing ([03-cv-parsing-and-normalization.md](03-cv-parsing-and-normalization.md)).
