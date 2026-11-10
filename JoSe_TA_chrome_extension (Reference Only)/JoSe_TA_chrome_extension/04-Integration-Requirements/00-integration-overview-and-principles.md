# 00 — Integration Overview & Principles

## Purpose

Defines how JoSe connects to external recruiting platforms at all — the model every platform-specific file in this folder must follow. This is the most consequential decision in this entire package: get it wrong and JoSe is a ToS-violating scraper wearing a Chrome extension; get it right and it's a legitimate, defensible productivity tool.

## The model: authorized sources, in priority order

| Priority | Integration type | How it works | When used |
|---|---|---|---|
| 1 (preferred) | **Official API / Authorized Integration** | Recruiter (or RecOps admin) connects via the platform's own OAuth/API-key flow; JoSe calls the platform's documented API within the scopes granted | Whenever the platform offers one — most ATS platforms (Greenhouse, Lever, Workday, SmartRecruiters, iCIMS), and LinkedIn Recruiter/Talent Hub where available |
| 2 (fallback) | **Browser-assisted, session-scoped read** | A content script, running only on a page the recruiter is already viewing while logged in, reads what that page renders — the same data the recruiter can already see with their own eyes | Platforms with no practical official API for this use case (some job boards) |
| 3 (always available) | **Manual upload / export-import** | Recruiter exports a CV/candidate list from a platform themselves and uploads it to JoSe, or uploads a CV file directly | Universal fallback; also the entire P0/MVP path — see [01-TA-Requirements/15-mvp-prioritization-and-roadmap.md](../01-TA-Requirements/15-mvp-prioritization-and-roadmap.md) |

## What this explicitly rules out (anti-patterns)

> "Should not design the core system as feeding a platform's User ID + Token + Cookie into a backend and then crawling all its CVs." — source: Product Concept doc, §2.

Concretely prohibited, for every platform, no exceptions:

- **Credential harvesting for backend crawling.** JoSe never asks a recruiter to hand over a platform's raw session cookie, bearer token, or password for the purpose of an independent backend process crawling that platform at scale, unattended.
- **Bypassing authentication, CAPTCHA, or rate limits.** If a platform gates access behind a CAPTCHA or throttles requests, JoSe respects that — it does not attempt to work around it.
- **Impersonating the recruiter's account for actions they didn't initiate.** No auto-messaging, auto-connecting, auto-applying, or any write action the recruiter didn't explicitly trigger in the moment.
- **Claiming market-wide coverage.** JoSe is positioned as searching and analyzing candidates *across connected and authorized talent sources* — never "every CV on the market." See [01-TA-Requirements/02-candidate-sourcing-and-search.md](../01-TA-Requirements/02-candidate-sourcing-and-search.md).

## Browser-assisted integration — precise definition

Because "browser-assisted" is the integration type most likely to be misread as "the old model with extra steps," its boundaries are explicit:

1. The content script only runs on an origin the recruiter has explicitly connected (per-platform opt-in — see [05-authentication-and-credential-handling.md](05-authentication-and-credential-handling.md)).
2. It only activates while that tab is open and the recruiter is actively using JoSe on it — no persistent background polling of the platform.
3. It reads data already rendered in the DOM, or calls the page's own already-authenticated in-page requests the same way the page itself would — it does not independently authenticate as the user via a stored credential.
4. It never extracts and forwards the session cookie or auth token itself to the backend. What gets sent to the backend is the *already-extracted, structured candidate/JD data* — never the credential that produced it.
5. It respects the platform's own rate limiting and pacing; it does not simulate rapid automated browsing to maximize throughput.

## Read-only by default

Every integration in this folder is read-only unless a specific file states otherwise (none currently do). JoSe does not post, message, apply, or modify anything on a connected platform. See [01-TA-Requirements/02-candidate-sourcing-and-search.md](../01-TA-Requirements/02-candidate-sourcing-and-search.md) BR-SRC-02.

## Per-recruiter, never pooled

Every connection is tied to the individual recruiter who authorized it (NFR-SEC-003, [02-data-model-spec.md `Source Connection`](../03-BA-Specs/02-data-model-spec.md)). RecOps can enable/disable a platform integration at the team level, but cannot create or use a connection on a recruiter's behalf, and does not have access to individual recruiters' tokens — see [05-authentication-and-credential-handling.md](05-authentication-and-credential-handling.md).

## Files in this folder

| File | Covers |
|---|---|
| [01-linkedin-integration.md](01-linkedin-integration.md) | LinkedIn — browser-assisted model, LinkedIn Recruiter/Talent Hub API where available |
| [02-ats-integration.md](02-ats-integration.md) | ATS platforms — Greenhouse, Lever, Workday, SmartRecruiters, iCIMS, SAP SuccessFactors |
| [03-job-board-integration.md](03-job-board-integration.md) | TopCV, VietnamWorks, ITviec, CareerBuilder, JobStreet, Indeed |
| [04-internal-database-and-crm-integration.md](04-internal-database-and-crm-integration.md) | Internal CV database, candidate pool, referral database |
| [05-authentication-and-credential-handling.md](05-authentication-and-credential-handling.md) | How connections are established, stored, rotated, revoked |
| [06-integration-risk-tos-and-compliance.md](06-integration-risk-tos-and-compliance.md) | Per-platform ToS risk posture, rate-limit/compliance handling |
