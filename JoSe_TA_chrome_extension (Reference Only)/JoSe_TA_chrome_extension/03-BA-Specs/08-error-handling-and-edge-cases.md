# 08 — Error Handling & Edge Cases

## Purpose

Enumerate the failure modes that matter enough to design for deliberately, rather than leave to whatever an engineer improvises.

## JD & CV intake

| Case | Expected behavior |
|---|---|
| Unsupported file type | Clear error naming supported formats (US-JD-001 AC2) |
| Corrupt/unreadable file | Specific error, no blank/broken candidate record (US-CV-001 AC2) |
| JD text too short to extract reliable criteria | Warn, allow proceeding anyway (US-JD-002 AC2) |
| CV field parse confidence below threshold | Field flagged "needs review," never silently guessed (BR-CV-01) |
| Scanned CV with OCR failure on parts of the page | Affected fields flagged for manual review, not filled with garbled OCR output (US-CV-002 AC2) |
| Duplicate file uploaded twice in the same batch | Detected via dedup logic (Epic 12), not treated as two candidates |

## Weighting & scoring

| Case | Expected behavior |
|---|---|
| Weights don't sum to 100% | Block progression, show current total and gap (US-JD-005 AC3) |
| All criteria removed | Block progression to sourcing/matching — a requisition needs at least one criterion |
| Zero must-have criteria | Confirmation warning, not a hard block (BR-JD-02) |
| Candidate missing data for a must-have criterion | Score capped/penalized per BR-MATCH-01, not silently averaged away |
| Weight changed while a batch is mid-processing | Batch completes against the criteria_version active when it started; recruiter is prompted to recalculate the batch afterward if the version has since changed |
| Score requested for a candidate not yet fully parsed | Blocked with "still processing" state, not a partial/incorrect score |

## Sourcing & integration

| Case | Expected behavior |
|---|---|
| Source session expired mid-search | That source shows "reconnect required"; other connected sources still return results (US-SRC-004) |
| Source rate-limited by the platform | Surfaced to the recruiter explicitly, not silently throttled/dropped (FR-SRC-009) |
| Platform layout change breaks a browser-assisted content script | Connection status shows "degraded/needs attention" rather than failing silently with zero results; RecOps is alerted (see [04-Integration-Requirements/06-integration-risk-tos-and-compliance.md](../04-Integration-Requirements/06-integration-risk-tos-and-compliance.md)) |
| Recruiter revokes OAuth access directly on the platform (outside JoSe) | Next JoSe call fails auth; connection is marked Expired, recruiter prompted to reconnect |

## Deduplication

| Case | Expected behavior |
|---|---|
| Duplicate detected but recruiter dismisses without choosing Merge/Keep-Separate | Treated as Keep-Separate by default after a grace period, but the prompt can be reopened later |
| Merge conflict on a field used in an active Match Score | Score is recalculated against the merged profile; the pre-merge score is retained in history, not deleted |
| Un-merge requested after downstream actions (notes, shortlist) taken on the merged profile | Notes/decisions are preserved and re-attributed to the correct split-out source record where determinable; where not determinable, they're kept on both with a "predates un-merge" marker |

## Research

| Case | Expected behavior |
|---|---|
| No public data found for a candidate | Research section shows "no additional public information found," not an empty/broken UI |
| Research source itself unavailable (outage) | That specific research fails gracefully; existing CV-confirmed data is unaffected |

## Human-in-the-loop

| Case | Expected behavior |
|---|---|
| Two recruiters edit the same requisition's weights concurrently | Last-write-wins with the audit log preserving both changes; UI should warn if the recruiter's local view is stale before they save |
| Bulk reject targeting zero candidates (filter matched nothing) | Confirmation dialog states "0 candidates affected," action is a no-op |
| Recruiter rejects a candidate with no reason given despite the prompt | System should strongly prompt (FR-HITL-007 is "require or strongly prompt") — exact enforcement (hard block vs. soft warning) is a product decision to confirm during design |

## General principle for unmodeled edge cases

When a case isn't explicitly covered above: default to **surfacing the problem to the recruiter with enough context to act**, never to silent failure, silent guessing, or an automatic irreversible action. This follows directly from the guiding principles in [01-TA-Requirements/00-overview-and-personas.md](../01-TA-Requirements/00-overview-and-personas.md).
