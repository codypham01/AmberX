# 07 — Chrome Extension Architecture & Permissions

## Purpose

How JoSe is actually built as a Chrome extension (Manifest V3), and exactly which browser permissions it needs and why — every permission must trace to a specific, justified capability, since a Chrome Web Store review (and the recruiter installing it) will ask.

## High-level component split

Per the Product Concept source: **the extension is the interface/entry point; core intelligence runs in a backend AI platform.** The extension itself is intentionally thin.

| Layer | Runs where | Responsibility |
|---|---|---|
| Extension UI (popup, side panel, options page) | Browser, extension context | All screens in [05-ux-ui-and-screen-spec.md](05-ux-ui-and-screen-spec.md) |
| Content scripts | Injected into pages of connected, authorized platforms only | Browser-assisted reads (rendering already-authenticated page data), candidate-card overlay injection |
| Background service worker (Manifest V3) | Browser, extension context | Message routing between UI/content scripts and backend API, connection/session state management, notifications |
| Backend AI Platform (external service) | Cloud backend, not shipped as part of the unpacked extension folder | JD Parser, CV Parser, Entity Extraction, Semantic Matching, Scoring Engine, Candidate Research, Ranking Engine, Recruiter Copilot — see [10-system-architecture-and-data-flow.md](10-system-architecture-and-data-flow.md) |

## Manifest V3 permission list (and justification)

| Permission | Why it's needed | Requirement source |
|---|---|---|
| `storage` | Persist connection status, cached requisition state, recruiter preferences locally | NFR-SEC-001 |
| `activeTab` | Read the current tab only when the recruiter explicitly invokes JoSe on it (candidate-card overlay) | [02-candidate-sourcing-and-search.md](../01-TA-Requirements/02-candidate-sourcing-and-search.md) |
| `scripting` | Inject the side-panel/overlay UI into a supported, connected platform's page on demand | Same as above |
| `sidePanel` | Host the primary workspace UI | [05-ux-ui-and-screen-spec.md](05-ux-ui-and-screen-spec.md) |
| `notifications` | Batch-completion and Copilot alerts | FR-BATCH-005, FR-COPILOT-001 |
| `identity` (or platform-specific OAuth flow) | Official-API OAuth connections (ATS, LinkedIn where available) | [04-Integration-Requirements/05-authentication-and-credential-handling.md](../04-Integration-Requirements/05-authentication-and-credential-handling.md) |
| Host permissions — **narrowly scoped, per connected platform only** (e.g. `https://*.linkedin.com/*` only after the recruiter opts to connect LinkedIn) | Browser-assisted reads and content-script overlay on that specific platform | [04-Integration-Requirements](../04-Integration-Requirements) |

### What JoSe deliberately does **not** request

- Broad `<all_urls>` host permission.
- `cookies` permission for reading/writing arbitrary site cookies.
- `webRequest`/`webRequestBlocking` for intercepting or modifying network traffic.
- Any permission that would let the extension act on a connected platform without an explicit, visible recruiter action in that moment.

This list is a direct consequence of the compliance posture in [06-security-privacy-and-compliance-spec.md](06-security-privacy-and-compliance-spec.md) — broad, standing access is exactly the pattern that posture rules out.

## Content script scope

Content scripts are injected **only** into pages of platforms the recruiter has explicitly connected (per-origin host permission granted at connection time, not install time). A content script reads what is already rendered/available to the logged-in user in that tab (DOM read, or the page's own already-authenticated in-page API calls) — it does not independently authenticate, does not extract and forward the session cookie/token to the backend, and does not automate actions (clicks, form-fills) on the platform beyond what's needed to render JoSe's own overlay UI.

## Background service worker responsibilities

- Routes requests between the UI/content scripts and the backend AI Platform.
- Manages connection state (`Source Connection` entity, [02-data-model-spec.md](02-data-model-spec.md)): tracks Active/Expired/Disconnected per platform per recruiter.
- Triggers notifications (batch completion, Copilot).
- Never independently polls a connected platform in the background beyond what's needed to detect session expiry — no background scraping loop.

## Backend AI Platform boundary

The backend never receives a platform credential from the extension. It receives: (a) OAuth tokens it obtained directly via the platform's own OAuth flow (official-API integrations), and (b) already-extracted, structured data the content script rendered from the recruiter's own session (browser-assisted integrations) — never raw session cookies/tokens for platforms without an official API.

## Deployment note

The current package is documentation-only (see root [README.md](../README.md)). This spec is the target architecture for the engineering team building the actual `manifest.json` and extension source — Developer Mode → Load unpacked is the expected local development/testing loop.
