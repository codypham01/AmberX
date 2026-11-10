# 05 — Authentication & Credential Handling

## Purpose

The mechanics of how a connection actually gets established, stored, rotated, and revoked — the implementation of the principles in [00-integration-overview-and-principles.md](00-integration-overview-and-principles.md).

## Connection establishment, by integration type

### Official API (Priority 1)

1. Recruiter clicks "Connect" for a platform in Settings → Connections.
2. JoSe redirects to the platform's own OAuth authorization page (or, for API-key-model platforms like some ATS org-level integrations, RecOps enters an org-issued API key in an admin-only settings screen — never the individual recruiter).
3. The platform returns an OAuth token (access + refresh) scoped to whatever the recruiter/org consented to.
4. JoSe stores the token using the browser's secure storage, associated with that recruiter's `Source Connection` record ([02-data-model-spec.md](../03-BA-Specs/02-data-model-spec.md)).
5. JoSe's backend uses the token to call the platform's official API on that recruiter's behalf, within the granted scope only.

### Browser-assisted (Priority 2)

1. Recruiter clicks "Connect" for a platform with no official API path.
2. JoSe explains (per US-SETUP-003) that this works by detecting their existing logged-in session in that tab — no credentials are entered into JoSe.
3. JoSe's content script, now permitted on that origin, detects an active session and confirms connection status back to the extension.
4. No token/cookie is extracted or transmitted; the connection record stores only status (Active/Expired) and which origin it applies to.
5. Every subsequent read happens live, in that session, when the recruiter is actively using JoSe on that platform — nothing is cached server-side as a standing credential.

### Manual (Priority 3)

No authentication required — this is a file upload, not a connection.

## Requirements

| ID | Requirement | Priority |
|---|---|---|
| INT-AUTH-001 | JoSe shall never present a form field labeled "password," "cookie," or "token" for the recruiter to paste a platform credential into. | P0 |
| INT-AUTH-002 | OAuth tokens shall be stored using browser-native secure storage mechanisms and shall never be logged in plaintext, including in error logs. | P0 |
| INT-AUTH-003 | Every `Source Connection` shall be individually revocable by the recruiter who owns it, with immediate effect. | P0 |
| INT-AUTH-004 | Refresh-token rotation/expiry shall be handled transparently; on failure, the connection status moves to Expired and the recruiter is prompted to reconnect — JoSe never silently falls back to a degraded access method without telling the recruiter. | P0 |
| INT-AUTH-005 | RecOps/Admin shall be able to enable or disable a platform integration at the team level (making it available/unavailable for recruiters to connect), but shall not be able to view, export, or use an individual recruiter's token. | P0 |
| INT-AUTH-006 | Disconnecting a source shall immediately invalidate/revoke the stored token where the platform's API supports revocation, not merely hide it from the UI. | P1 |
| INT-AUTH-007 | All connection lifecycle events (connect, disconnect, expire, admin-level enable/disable) shall be captured in the audit log ([03-BA-Specs/02-data-model-spec.md](../03-BA-Specs/02-data-model-spec.md) `Recruiter Decision` / connection events). | P0 |

## Credential lifecycle summary

```
Recruiter initiates connect → Platform's own auth flow → Token issued & scoped to recruiter
   → Stored in secure browser storage → Used per-request, never persisted server-side beyond
     the session needed to serve that request → Rotated/refreshed automatically → Revoked on
     disconnect, expiry, or admin-level integration disable
```

## Dependencies

- [00-integration-overview-and-principles.md](00-integration-overview-and-principles.md)
- [03-BA-Specs/06-security-privacy-and-compliance-spec.md](../03-BA-Specs/06-security-privacy-and-compliance-spec.md)
- [02-BA-User-Stories-AC/epic-15-extension-setup-and-account-connection.md](../02-BA-User-Stories-AC/epic-15-extension-setup-and-account-connection.md)
