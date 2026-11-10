# 11 — Error Handling & Edge Cases Spec

## 1. Purpose

Enumerates the failure modes worth designing for deliberately, rather than leaving to whatever an engineer improvises under deadline. Each row states the required behavior, which is testable.

**Default principle `SPEC-ERR-001`:** For any case not enumerated here, surface the problem to the user with enough context to act. Never fail silently, never guess, never take an automatic irreversible action, and never expose candidate content in an error message.

## 2. Document intake

| Case | Required behavior |
|---|---|
| Unsupported file type | Reject with a message naming the supported formats; the file is not stored |
| File exceeds the size limit | Reject before upload completes where possible; state the limit and the file's size |
| Corrupt or unreadable file | Specific error; no empty or partial candidate record is created |
| Password-protected PDF | Reject with "password-protected document — remove protection and re-upload"; never attempt to bypass protection |
| Zero-byte or truncated file | Reject as corrupt |
| Batch containing a mix of valid and invalid files | Valid files proceed; invalid ones are listed with per-file reasons; the batch is not aborted |
| Same file uploaded twice in one batch | Detected by checksum; the second instance is skipped with a notice, not scored twice |
| More than one file selected for a JD | Prompt to choose which file is the JD — a requisition has exactly one job description ([09 S-03](09-ux-ui-and-screen-spec.md)) |
| Archive (ZIP) upload | **Supported.** Expanded server-side in an isolated context with entry-count, total-size, and compression-ratio limits; every entry is validated individually. Never partially expanded — a failed expansion yields no candidates |
| Nested archive (ZIP inside ZIP) | Rejected with a specific message; the platform expands one level only |
| Password-protected archive | Rejected — the platform never attempts to crack or bypass protection |
| Archive exceeding expansion limits (zip bomb) | Rejected before expansion completes; the attempt is logged as a security event |
| Folder intake containing subfolders | Traversed recursively to the configured depth; deeper entries are reported as skipped, not silently ignored |
| Folder intake containing system or lock files (`.DS_Store`, `Thumbs.db`, `~$*.docx`) | Skipped silently and counted in the manifest — never surfaced as corrupt-file errors |
| Folder or archive containing zero supported CVs | Clear message naming what was found and what is supported; no empty batch is created |
| Intake exceeding the per-batch file or size cap | Blocked **before** transfer starts, with an offer to split into multiple batches |
| Upload connection dropped mid-transfer | Resumes from the last completed chunk; already-transferred files are not re-sent |
| Same folder uploaded twice to one requisition | Checksum dedup skips already-present candidates; the manifest reports how many were already in the requisition |
| File containing active content (macros, embedded scripts) | Content is neutralized during parsing; parsing runs in an isolated context |
| JD text too short to derive criteria | Warn that extraction may be unreliable; allow proceeding with manual criteria entry |
| JD replaced on an existing requisition | Prompt: re-derive criteria or keep the current ones; existing scores are marked stale only if criteria change |

## 3. Parsing and OCR

| Case | Required behavior |
|---|---|
| Field parse confidence below threshold | Field flagged `needs_review`; never silently guessed |
| Scanned CV, OCR fails on part of the page | Affected fields flagged for review; garbled OCR text is not stored as if it were valid content |
| Non-Latin or mixed-language CV | Parsed with the appropriate language model; diacritics preserved; unhandled scripts flagged rather than mangled |
| CV with no extractable text (pure image, OCR unavailable) | `parse_failed` with the reason; the file is retained for manual handling |
| CV with unconventional layout (multi-column, table-heavy, infographic) | Best-effort extraction with a lowered parse confidence, which propagates into the score's Confidence Score |
| Employment dates missing or ambiguous | Experience computed from what exists; the gap is recorded and reduces Confidence Score; never extrapolated |
| Overlapping employment dates | Surfaced as a data flag for recruiter judgment, never an automatic negative |
| Extremely long CV (e.g. 40 pages) | Parsed with a page ceiling; truncation is explicit, recorded, and visible to the user |
| CV in a format the platform accepts but the candidate filled inconsistently (e.g. skills only in a photo) | Fields flagged missing; the recruiter is prompted to review the original |

## 4. Privacy and anonymization

| Case | Required behavior |
|---|---|
| Residual blocking PII after anonymization | Privacy Gate blocks; candidate → `privacy_blocked`; the batch continues; the reason names categories only |
| PII detected with low confidence | Treated as a positive detection (fail-safe); redacted |
| Detection engine unavailable | AI processing halts for affected candidates — it must **never** fall back to sending unredacted content |
| Photo detected but image processing fails | Candidate is blocked rather than transmitted; the failure is recorded |
| Government ID detected | Removed unconditionally; no configuration can route it to the AI layer |
| Anonymization removes so much that the profile is unusable | The candidate is scored on what remains; low coverage and low confidence communicate the situation; the recruiter can inspect the original |
| PII detected in the AI response | Redacted from the stored response; marked `pii_detected_redacted`; alert raised as a privacy incident |
| Privacy policy changed after candidates were processed | Existing `ai_cv` views are invalidated for future calls; already-completed analyses retain their `policy_version` and are not retroactively altered |
| Approval token expired mid-flight | The gate re-runs before any transmission; an expired token is never accepted |
| A user attempts to configure a prohibited privacy setting | Rejected at the API boundary with an explanation; the attempt is audited |

## 5. Scoring configuration

| Case | Required behavior |
|---|---|
| Weights do not total 100% | Save blocked; the current total and the gap are shown |
| All criteria removed | Blocked — a requisition requires at least one criterion |
| Zero mandatory criteria | Confirmation warning, not a hard block |
| A criterion is added after candidates were scored | `criteria_version++`; affected scores marked stale; only candidates lacking evidence for the new criterion require a new AI call |
| Weight changed while a batch is running | The batch completes against its pinned version; the recruiter is prompted to recalculate afterward |
| Two users edit the same configuration concurrently | Optimistic concurrency: the second save is rejected with a conflict notice showing what changed; both attempts are audited |
| A `score_penalty` rule is saved without a penalty value | Rejected at validation |
| Band thresholds set out of order (e.g. `good` above `strong`) | Rejected with an explanation |
| A prohibited attribute is proposed as a criterion | Rejected at configuration-save time and audited ([03](03-scoring-and-weighting-engine-spec.md) §11) |
| A template is edited after requisitions used it | Requisitions keep their snapshot; the template gets a new version; no retroactive change |

## 6. AI processing

| Case | Required behavior |
|---|---|
| Provider timeout or connection error | Retry with backoff per the configured policy; then `ai_failed` with the reason |
| Rate limited (429) | Honor `retry-after`; reduce concurrency; surface "throttled by provider" on the job rather than failing it |
| Provider outage | Batch pauses resumably; all uploaded and parsed data is preserved; no duplicate analysis on resume |
| Response fails schema validation | One corrective retry; then `schema_failed`; nothing partial is stored |
| Response truncated at `max_tokens` | Retry once with a higher ceiling; if it recurs, reduce the request scope and record it |
| Model declines the request (refusal) | Record the category, mark `ai_failed`, surface it plainly; do not silently substitute a different model unless fallback routing is explicitly configured |
| Evidence quotes cannot be grounded in the input | Ungrounded items stripped and criteria downgraded to `unknown`; beyond the threshold, `grounding_failed` |
| The model returns a score-like field | Ignored by the Scoring Engine and rejected by the schema validator (`additionalProperties: false`) |
| The model output references a prohibited attribute | Redacted before storage; raised as a quality incident |
| Identical request already analyzed within the retention window | Reuse the stored analysis via `request_hash`; no duplicate charge |
| Budget hard stop reached mid-batch | The batch pauses in a resumable state with a clear reason; completed work is retained |
| Configured model becomes unavailable | Fail visibly with an admin-facing message; the platform does not silently substitute a model, since that would change screening behavior |

## 7. Scoring and recalculation

| Case | Required behavior |
|---|---|
| Score requested for a candidate not fully parsed | Blocked with a "still processing" state; never a partial score |
| Candidate missing data for a mandatory rule | `unknown_treatment` governs; default is a warning, not a failure |
| A criterion has no supporting evidence at all | `unknown` state, `neutral_partial` policy by default; excluded from evidence coverage |
| Every criterion resolves to `unknown` | The candidate is scored but flagged as effectively unassessable, with low confidence and near-zero coverage; the recruiter is directed to the original CV |
| Rounding causes the breakdown to differ from the total | Reconciliation is enforced to 0.01; a mismatch is a defect, not a display tolerance |
| Recalculation runs while a user is viewing a score | The view refreshes to the new version with a visible indicator of what changed |
| Engine version upgraded | Existing scores retain their `engine_version`; recomputation is explicit and audited, never a silent backfill |
| A stale score is exported | The export states that the score is stale and names the configuration version it was computed against |

## 8. Deduplication

| Case | Required behavior |
|---|---|
| Likely duplicate detected | Side-by-side comparison presented; merge or keep-separate is a recruiter decision |
| Duplicate confidence below threshold | Never auto-merged |
| Recruiter dismisses the prompt without choosing | Treated as keep-separate; the prompt can be reopened later |
| Merged sources disagree on a field | The conflict is surfaced and retained on the profile, not silently resolved |
| Merge occurs after scoring | Scores are recalculated against the merged profile; pre-merge scores are retained in history |
| Un-merge after downstream decisions | Notes and decisions are preserved and re-attributed where determinable; otherwise retained on both records with a "predates un-merge" marker |
| The same person appears in two active requisitions | Not a duplicate — one candidate, two requisition pipelines, two independent scores |

## 9. Human-in-the-loop and decisions

| Case | Required behavior |
|---|---|
| Bulk reject affecting many candidates | Confirmation naming the exact count and filter; no default-yes |
| Bulk action matching zero candidates | Dialog states "0 candidates affected"; the action is a no-op |
| Reject without a reason | Strongly prompted; whether it is a hard block is an organization policy setting, recorded either way |
| Override with no reason | Blocked — the reason is mandatory for auditability |
| Two recruiters act on the same candidate concurrently | Last write wins for the decision, but both actions are retained in the audit log and the second user is notified of the conflict |
| A user without permission attempts an action | Rejected server-side; logged; the UI should not have offered the affordance in the first place |
| A decision is made on a stale score | Permitted, but the decision record captures that the score was stale and which version it referenced |

## 10. Analytics and reporting

| Case | Required behavior |
|---|---|
| Metric computed over a very small sample | Displayed with a low-sample marker, not hidden |
| Denominator is zero | Show "n/a" with the counts, never `0%` or a divide-by-zero error |
| Outcome data missing (no onboarding event recorded) | Reported as "not recorded", never inferred |
| Late-arriving events after a period closed | The period is restated visibly; silent restatement is prohibited |
| Regional aggregate below the minimum cell size | Suppressed to prevent re-identification |
| Candidate erased while included in historical aggregates | Aggregates remain correct and become non-attributable |
| Export exceeds size or row limits | Generated asynchronously with a download link; never a truncated file presented as complete |
| Export requested by a role without identity permission | Generated without identity fields, not generated in full and filtered afterward |
| Dashboard figures disagree with the candidate list | A reconciliation defect of the highest severity; blocks release |
| Candidate location cannot be resolved ("HCM?", typo, foreign town not in the reference) | Counted in the `unknown` bucket, which is always shown; ambiguous strings go to the location review queue (S-25); never guessed by AI |
| CV uses a pre-merger unit (e.g. "Bình Dương", "Quảng Nam") | Resolved via `legacy_units` to the current unit; the "as recorded" toggle can still show the original grouping |
| Period comparison spans 2025-07-01 | Both periods computed on the same taxonomy; a mixed comparison is a defect |
| Category has too few requisitions / CVs for HDI, trend, or JD effectiveness | "Insufficient data" with the actual counts; never a label derived from too few points |
| Requisition's CVs are pre-screened (`intake_completeness = pre_screened`) | Excluded from JD-effectiveness and volume-based metrics, with the exclusion count shown |
| `posted_at` missing | Requisition excluded from A14 / Q14 / days-to-5-qualified, listed as "posting date not recorded" |
| External benchmark older than 12 months | Shown with a stale marker; still never blended into own-data figures |
| JD Check finds discriminatory wording and the recruiter keeps it | Allowed only with a recorded reason (`jd_check_acknowledged`); the finding stays visible on the JD version |
| CV signal group below 30 candidates or 10 positive outcomes | Cell shows "insufficient data", never a number ([15](15-cv-signals-and-hiring-outcome-spec.md) CVS-T3) |
| Requisition still open with candidates mid-pipeline | Excluded from offer-rate denominators until closed or 60 days without movement |
| Signal extractor version changes | Old snapshots kept; recomputation is an explicit job, and reports never mix extractor versions |
| Raw lift large but score-adjusted lift ≈ 1.0× | Shown as "explained by the score"; no recommendation |
| Proxy signal ≤ 0.8× at equal score | Fairness finding on S-26 fairness tab, audited `cv_signal_fairness_flagged`; never shown as advice |
| Candidate erased | `cv_signal_snapshot` deleted; aggregates already published keep counts only |
| JD contains PII (hiring manager name/phone) and "suggest wording" is requested | PII shown to the recruiter first; the Claude call happens only after removal or explicit confirmation that the text is safe |

## 11. Access, session, and platform

| Case | Required behavior |
|---|---|
| Session expires mid-batch submission | The batch continues server-side; the user resumes viewing after re-authentication |
| Session expires with unsaved configuration | Unsaved input is preserved locally where possible and restored after re-authentication |
| A user's role is downgraded mid-session | The next request enforces the new scope; cached client data that exceeds it must be discarded |
| Concurrent logins by the same user | Permitted unless organization policy forbids it; both sessions are auditable |
| Storage unavailable during upload | Upload fails with a retry affordance; no partial record is created |
| Browser closed during a batch | Processing continues server-side; a notification announces completion |
| Deep link to a resource the user cannot access | A clean "not available" response that does not disclose the resource's existence or content |

## 12. Severity and response model

| Severity | Definition | Examples | Response |
|---|---|---|---|
| **S1 — Critical** | Privacy or integrity breach | PII transmitted to the AI provider; identity data exposed to an unauthorized role; audit log gap | Halt affected processing, alert immediately, incident process |
| **S2 — High** | Core function unavailable or wrong | Scoring produces unreconcilable totals; dashboard disagrees with records; Privacy Gate misconfigured | Block release; fix before further processing |
| **S3 — Medium** | Degraded but contained | Provider outage; OCR unavailable; batch partially failed | Degrade gracefully; inform users; retry |
| **S4 — Low** | Cosmetic or recoverable | Individual parse failure; a single unsupported file | Inform the user; offer the corrective action |

## 13. Error message standards

| Rule | Example |
|---|---|
| Name what failed and at which stage | "Could not extract text from this file (stage: OCR)." |
| State whether data was lost | "Your upload was saved; only analysis failed." |
| Give the next action | "Retry analysis, or open the original CV to review manually." |
| Never expose candidate content or PII | ✅ `Failed to process CAND-000412 (stage: parsing)` — ❌ `Failed to process john.smith@example.com` |
| Never expose internals | No stack traces, SQL, provider payloads, or internal hostnames in user-facing messages |
| Provide a correlation ID | "Reference: ERR-7f3a91 — quote this to support." |
| Localize | Every user-facing message exists in English and Vietnamese |
