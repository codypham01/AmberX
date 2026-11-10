# 04 — Internal CV Database & Referral/CRM Integration

## Integration type

This is the lowest-risk integration category — the organization already owns and has full rights to this data — but still requires a defined access pattern rather than an assumed one.

| Source | Typical access pattern |
|---|---|
| Internal CV database / talent pool | Direct API/DB connection (organization-controlled), CSV export-import, or shared drive sync |
| Referral database | Same as above, or a lightweight internal form/spreadsheet integration |
| Internal recruitment CRM (if distinct from the ATS) | Official API if the CRM offers one, otherwise export-import |

## Requirements

| ID | Requirement | Priority |
|---|---|---|
| INT-INTDB-001 | JoSe shall support connecting to an internal CV database via an org-provided API/connection string, configured by RecOps, not by an individual recruiter typing raw credentials into the extension per-use. | P1 |
| INT-INTDB-002 | JoSe shall support manual CSV/export-file import of an internal candidate list as a fallback with no integration work required. | P0 |
| INT-INTDB-003 | Data pulled from an internal database shall be tagged `source = Internal DB` (or `Referral`) for dedup and Source Distribution reporting, same as any other source ([02-data-model-spec.md](../03-BA-Specs/02-data-model-spec.md)). | P1 |
| INT-INTDB-004 | Because this data already belongs to the organization, the authorized-sources posture in [00-integration-overview-and-principles.md](00-integration-overview-and-principles.md) is satisfied by an org-level connection (no OAuth "recruiter consent" step is required the way it is for a third-party platform) — but access must still be scoped to what the connecting recruiter's role is entitled to see, per the org's own internal access policy. | P0 |
| INT-INTDB-005 | Internal database connections shall be included in the same audit-logged connection-management screen as external platforms ([05-authentication-and-credential-handling.md](05-authentication-and-credential-handling.md)), not treated as invisible/implicit access. | P1 |

## Data privacy note

Internal candidate data is still candidate PII and is subject to the same retention, encryption, and right-to-be-forgotten requirements as data sourced externally — see [01-TA-Requirements/16-non-functional-requirements.md](../01-TA-Requirements/16-non-functional-requirements.md). Owning the data doesn't exempt it from data protection law obligations toward the candidates it describes.

## Dependencies

- [00-integration-overview-and-principles.md](00-integration-overview-and-principles.md)
- [03-BA-Specs/06-security-privacy-and-compliance-spec.md](../03-BA-Specs/06-security-privacy-and-compliance-spec.md)
