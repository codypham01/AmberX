# 06 — Integration Risk, ToS & Compliance

## Purpose

Even with the compliance-first model in this folder, connecting to a third-party platform's data always carries some residual risk. This file names it explicitly rather than leaving it implicit, so legal/compliance review has something concrete to evaluate before any browser-assisted integration ships.

## Risk tiers by integration type

| Integration type | Residual risk | Mitigations already in this model |
|---|---|---|
| Official API | Low — using the platform as intended, under its own terms | API scopes minimized (INT-ATS-003); rate limits respected (INT-ATS-004) |
| Browser-assisted | Medium — most platforms' ToS restrict "automated" access even when session-scoped and recruiter-initiated | Read-only, rate-paced to human speed, no persistent background access, no credential extraction (see [00-integration-overview-and-principles.md](00-integration-overview-and-principles.md)) |
| Manual upload | Minimal — the recruiter is the one who obtained the data, from their own account, by their own action | N/A |

## Per-platform ToS posture (to confirm before enabling each)

| Platform | Known ToS friction point | Recommended posture |
|---|---|---|
| LinkedIn | User Agreement restricts scraping/automated data collection; LinkedIn has litigated against scraping tools | Legal review required before enabling browser-assisted LinkedIn access in production; official Recruiter/Talent Hub API is the low-risk path and should be the default recommendation to customers |
| Job boards (TopCV, VietnamWorks, ITviec, etc.) | Varies by platform; employer-tier accounts often have more permissive terms for their own posted-job applicants | Review each board's employer ToS; prioritize boards with an available commercial API |
| ATS platforms | Generally designed for integration; risk is primarily about API scope creep, not ToS violation | Standard OAuth scope discipline (see [02-ats-integration.md](02-ats-integration.md)) |
| Internal DB | Organization's own data | Internal data governance policy applies, not external ToS |

## Requirements

| ID | Requirement | Priority |
|---|---|---|
| INT-RISK-001 | Before enabling browser-assisted access to any new platform in production, the platform's current Terms of Service shall be reviewed by legal/compliance, and the outcome recorded. | P0 |
| INT-RISK-002 | If a platform's ToS is found to prohibit the browser-assisted access pattern outright, that platform shall only be offered via official API or manual upload — the browser-assisted fallback shall not ship for it. | P0 |
| INT-RISK-003 | JoSe shall maintain a visible, current status page (internal, for RecOps) of which platforms are integrated via which method and their last ToS review date. | P1 |
| INT-RISK-004 | If a platform changes its ToS or technical measures in a way that affects an existing browser-assisted integration (e.g. adds stronger anti-automation detection), that integration shall be disabled pending re-review, not left running in a degraded/risky state. | P0 |
| INT-RISK-005 | Rate-limit and pacing parameters for browser-assisted access shall be configurable centrally (not hard-coded per recruiter install) so they can be tightened quickly if a platform's tolerance changes. | P1 |

## Escalation path

A platform integration that trips a rate limit, CAPTCHA, or apparent bot-detection response shall fail closed (surface "reconnect required" / "access degraded" to the recruiter, per [03-BA-Specs/08-error-handling-and-edge-cases.md](../03-BA-Specs/08-error-handling-and-edge-cases.md)) and alert RecOps — it shall never retry through a workaround.

## Relationship to product positioning

This risk posture is why [01-TA-Requirements/02-candidate-sourcing-and-search.md](../01-TA-Requirements/02-candidate-sourcing-and-search.md) and [03-BA-Specs/00-product-vision-and-scope.md](../03-BA-Specs/00-product-vision-and-scope.md) both insist on "connected and authorized sources" language rather than "search the whole market": the product's honesty about its own access boundaries is inseparable from its compliance posture.
