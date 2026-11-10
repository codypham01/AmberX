# 03 — Job Board Integration

## Integration type

Job boards relevant to the Vietnam market (and general markets) vary widely in whether they offer a usable official API for this use case. JoSe applies the same priority order per board.

| Platform | Official API | Fallback |
|---|---|---|
| TopCV | Employer-side API access may be available under a commercial agreement | Browser-assisted (recruiter logged into their employer account) |
| VietnamWorks | Employer-side API access may be available under a commercial agreement | Browser-assisted |
| ITviec | No general public API known | Browser-assisted |
| CareerBuilder | Employer API available in some markets | Browser-assisted |
| JobStreet (SEEK) | Employer/partner API available under commercial agreement | Browser-assisted |
| Indeed | Employer API (Indeed Apply / sponsored job APIs) — candidate-search access is limited | Browser-assisted, where ToS permits |

Actual API availability must be confirmed per-platform against current commercial terms before implementation — this table is a starting inventory, not a confirmed integration list.

## Requirements

| ID | Requirement | Priority |
|---|---|---|
| INT-JB-001 | For each job board, JoSe shall first attempt official/commercial API access before offering browser-assisted connection. | P1 |
| INT-JB-002 | Where only browser-assisted access is available, JoSe shall apply the full definition in [00-integration-overview-and-principles.md §Browser-assisted integration — precise definition](00-integration-overview-and-principles.md). | P0 |
| INT-JB-003 | JoSe shall only read candidate/application data the recruiter's own employer account already has access to on that board (e.g. applicants to the recruiter's own posted jobs, or CVs the recruiter's account is entitled to search under its subscription tier) — it shall not attempt to access CVs outside the recruiter's account's own entitlement. | P0 |
| INT-JB-004 | Each job-board connection shall be independently connectable/disconnectable — a recruiter using only VietnamWorks is never required to also connect ITviec. | P1 |
| INT-JB-005 | Sourcing results from job boards shall be clearly attributed to their source board in the UI (FR-SRC-001, source distribution reporting). | P1 |

## Regional note

Given JoSe's initial market is Vietnam-focused (per the source documents' examples), TopCV, VietnamWorks, and ITviec are the priority boards for the browser-assisted fallback path; broader/global boards (Indeed, JobStreet, CareerBuilder) are lower priority unless a specific org's requisitions require them.

## Dependencies

- [00-integration-overview-and-principles.md](00-integration-overview-and-principles.md)
- [06-integration-risk-tos-and-compliance.md](06-integration-risk-tos-and-compliance.md) — per-board ToS review is required before enabling browser-assisted access for any board not yet reviewed.
