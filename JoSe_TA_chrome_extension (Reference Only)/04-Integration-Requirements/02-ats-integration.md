# 02 — ATS Integration

## Integration type

Applicant Tracking Systems are the strongest case for Priority 1 (official API) integration — nearly all major ATS platforms publish documented, OAuth-secured APIs specifically because they expect third-party recruiting tools to integrate with them.

| Platform | Official API | Auth model |
|---|---|---|
| Greenhouse | Harvest API (read) / Job Board API | API key (org-level) or OAuth |
| Lever | Lever API | OAuth 2.0 |
| Workday Recruiting | Workday REST/SOAP APIs | OAuth 2.0 / certificate-based |
| SmartRecruiters | SmartRecruiters API | OAuth 2.0 |
| iCIMS | iCIMS Platform API | OAuth 2.0 |
| SAP SuccessFactors Recruiting | OData/SFAPI | OAuth 2.0 / SAML |

## Requirements

| ID | Requirement | Priority |
|---|---|---|
| INT-ATS-001 | JoSe shall integrate with supported ATS platforms exclusively via each platform's official, documented API. | P1 |
| INT-ATS-002 | Connection shall be established through the platform's own OAuth consent flow (or org-issued API key, where that is the platform's supported model), never by the recruiter entering their ATS password into JoSe. | P0 |
| INT-ATS-003 | JoSe shall request the minimum API scope needed (read candidates/requisitions) and shall not request write/admin scopes unless a specific write feature is built and separately specified. | P0 |
| INT-ATS-004 | JoSe shall respect each ATS's documented rate limits and shall implement backoff on 429/throttling responses rather than retrying aggressively. | P0 |
| INT-ATS-005 | An ATS connection shall be scoped per-recruiter where the platform's permission model supports it (i.e. JoSe reads what that recruiter's ATS user account is entitled to see), and at the org/API-key level only where the platform's model requires it (documented per-platform in RecOps setup). | P1 |
| INT-ATS-006 | Candidates and requisitions pulled from an ATS shall carry their ATS record ID as `source_ref` ([02-data-model-spec.md](../03-BA-Specs/02-data-model-spec.md)) for traceability and future write-back consideration (out of current scope). | P1 |

## Data pulled

Requisition/JD data (for JD Analysis, [01-TA-Requirements/01-jd-analysis.md](../01-TA-Requirements/01-jd-analysis.md)) and candidate/application records (for Sourcing and CV Parsing). ATS-native fields are mapped into JoSe's normalized schema at intake — the ATS's own parsing/tagging is treated as a data source, not a replacement for JoSe's own extraction.

## Write-back (explicitly out of scope for this version)

Pushing JoSe's Match Scores, shortlist status, or notes back into the ATS is a natural future capability (P2, "ATS integration" in [01-TA-Requirements/15-mvp-prioritization-and-roadmap.md](../01-TA-Requirements/15-mvp-prioritization-and-roadmap.md)) but is not specified here — it requires separate scoping (which ATS fields to write, conflict handling if the ATS record changes independently, write-scope consent).

## Dependencies

- [00-integration-overview-and-principles.md](00-integration-overview-and-principles.md)
- [05-authentication-and-credential-handling.md](05-authentication-and-credential-handling.md)
