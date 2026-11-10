# 01 — LinkedIn Integration

## Integration type

LinkedIn does not offer a general-purpose public API for third-party recruiting-search tools; official access exists through **LinkedIn Recruiter / Talent Hub** products under LinkedIn's own partner/API terms. JoSe's LinkedIn integration follows the priority order in [00-integration-overview-and-principles.md](00-integration-overview-and-principles.md):

| Priority | Path | Availability |
|---|---|---|
| 1 | LinkedIn Recruiter/Talent Hub official API (where the recruiter's organization holds a LinkedIn Recruiter seat and API access is contractually available) | Depends on the org's existing LinkedIn commercial relationship — JoSe integrates against it if present, does not attempt to obtain access outside LinkedIn's own partner process |
| 2 | Browser-assisted, session-scoped read (recruiter is logged into linkedin.com in their own browser) | Fallback when no Recruiter/Talent Hub API access exists |
| 3 | Manual — recruiter exports/copies a profile or saves a CV and uploads it | Always available |

## Requirements

| ID | Requirement | Priority |
|---|---|---|
| INT-LI-001 | Where the org has LinkedIn Recruiter/Talent Hub API access, JoSe shall integrate against that official API rather than any browser-assisted method. | P1 |
| INT-LI-002 | Where no official API access exists, JoSe shall offer browser-assisted connection: detect the recruiter's active, logged-in linkedin.com session and read only what that session renders. | P1 |
| INT-LI-003 | JoSe shall never ask the recruiter to input their LinkedIn password directly into the extension. | P0 |
| INT-LI-004 | JoSe shall never store or transmit LinkedIn session cookies to a backend service. | P0 |
| INT-LI-005 | Browser-assisted LinkedIn reads shall be rate-paced to stay well within what a human recruiter could plausibly do manually — no rapid automated bulk scraping. | P0 |
| INT-LI-006 | JoSe shall not perform any write action on LinkedIn (connect requests, InMail, endorsements, profile views beyond what organic browsing would cause) without explicit recruiter action outside of JoSe. | P0 |
| INT-LI-007 | The candidate-card overlay (side panel opening while viewing a LinkedIn profile) shall only activate on linkedin.com pages, and only after the recruiter has explicitly connected LinkedIn in Settings. | P1 |

## What data is read (browser-assisted mode)

Only what's already visible to the recruiter's own logged-in view of a profile they navigate to: name, headline, current/past positions, education, skills, and any other field LinkedIn renders for that connection tier. JoSe does not attempt to access data LinkedIn itself would gate behind a higher connection tier or a paid feature the recruiter's account doesn't have.

## ToS risk note

LinkedIn's User Agreement restricts automated scraping. The browser-assisted model in this file (recruiter-initiated, session-scoped, rate-paced, read-only, no persistent background crawling) is designed to minimize — but does not eliminate — ToS risk. See [06-integration-risk-tos-and-compliance.md](06-integration-risk-tos-and-compliance.md) for the full risk posture and the recommendation to legal/compliance review before shipping this integration to production.

## Dependencies

- [00-integration-overview-and-principles.md](00-integration-overview-and-principles.md)
- [05-authentication-and-credential-handling.md](05-authentication-and-credential-handling.md)
