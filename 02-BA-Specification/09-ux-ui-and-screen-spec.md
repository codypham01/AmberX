# 09 — UX/UI & Screen Spec

## 1. Purpose

The screen inventory, the states each screen must handle, and the UI invariants that are not negotiable because they encode requirements (explainability, provenance, privacy, human-in-the-loop) rather than preferences.

## 2. UI invariants

These apply to every screen. A design that violates one is rejected, regardless of aesthetics.

| # | Invariant | Why |
|---|---|---|
| UI-1 | **A score never appears alone.** Score, band, confidence level, and evidence coverage always render together, in list views, detail views, comparison tables, dashboards, and exports. | A bare percentage invites false equivalence between well- and poorly-evidenced candidates |
| UI-2 | **A score is always one interaction from its breakdown.** No view renders a score with no path to criterion → weight → evidence → contribution. | Explainability requirement EX-4 |
| UI-3 | **Provenance is global and consistent.** `cv_explicit` / `ai_inferred` / `missing` use the same treatment everywhere, distinguished by icon **and** text, never colour alone. | Prevents conflation of fact and inference; accessibility |
| UI-4 | **"Why NOT" has equal prominence to "Why this candidate".** Same depth, same visual weight. | Counters automation bias |
| UI-5 | **Every irreversible action is confirmed with its exact effect named,** including the number of records affected. | "Reject 34 candidates below 70%?" — never a silent bulk action |
| UI-6 | **Stale scores are persistently marked** until recalculated — a badge, not a dismissible toast. | Configuration changed; the number on screen is no longer current |
| UI-7 | **Processing state is always visible per candidate.** No indefinite spinner without a named state and elapsed time. | Batch jobs run for minutes |
| UI-8 | **Identity fields appear only for permitted roles,** filtered server-side; the unauthorized view is complete and useful, not broken. | Privacy by role, not by hiding in the DOM |
| UI-9 | **Failures are visible, never silent.** Blocked, failed, and needs-review candidates appear in the list with their reason. | A missing candidate is worse than a failed one |
| UI-10 | **AI recommendation is styled as advice, never as a decision status.** | The recruiter decides |

## 3. Screen inventory

| # | Screen | Primary user | Purpose |
|---|---|---|---|
| S-01 | Login / SSO | All | Authentication |
| S-02 | Home / My Requisitions | Recruiter | Active requisitions, recent batches, pending actions |
| S-03 | Create Requisition & JD Upload | Recruiter | Upload **one** JD file or paste JD text; set requisition metadata |
| S-04 | JD Review & Criteria | Recruiter | Review extracted attributes, edit criteria, classify mandatory/preferred |
| S-05 | Scoring Configuration | Recruiter / TA | Weights, mandatory rules and actions, band thresholds; apply a template |
| S-06 | CV Upload (single · mass · folder · archive) | Recruiter | Add CVs to the requisition by any intake mode, review validation, submit for analysis |
| S-07 | Privacy Preview | Recruiter | Original vs anonymized side-by-side before analysis |
| S-08 | Batch Progress | Recruiter | Live per-candidate state, funnel, exceptions, cost estimate |
| S-09 | Candidate List (ranked) | Recruiter | Ranked candidates with score, band, confidence, coverage, status |
| S-10 | Candidate Detail | Recruiter | Profile, score breakdown, evidence, Why / Why-NOT, notes, decisions |
| S-11 | Candidate Comparison | Recruiter | Side-by-side comparison of 2–5 candidates |
| S-12 | Batch Summary Report | Recruiter | Band distribution, common strengths/gaps, top candidates |
| S-13 | Duplicate Review | Recruiter | Side-by-side duplicate comparison, merge / keep separate |
| S-14 | Pipeline & Outcomes | Recruiter | Record interview, offer, accepted, onboarded, rejection reasons |
| S-15 | Dashboard | All (scoped) | KPI cards, funnel, trends, regional and category performance |
| S-16 | Recruiter Performance | Recruiter / Manager | Personal and team performance views |
| S-17 | Reports & Exports | All (scoped) | Generate and download candidate and performance reports |
| S-18 | Scoring Templates | Admin / TA | Manage reusable scoring configurations |
| S-19 | Privacy Configuration | Admin | PII rules, photo handling, blocking categories, retention |
| S-20 | AI Configuration | Admin | Model, effort, batch mode, retry policy, budget |
| S-21 | Users & Roles | Admin | Accounts, roles, permission grants |
| S-22 | Audit Log | Head of TA / Admin | Chronological, filterable, exportable activity record |
| S-23 | Candidate Data Requests | Admin / HR | Erasure and access-request handling |
| S-24 | Talent Supply | Recruiter / TA / Manager | Supply map by candidate location, Hiring Difficulty Index, supply trend, JD effectiveness, external benchmarks ([14](14-talent-supply-and-jd-effectiveness-spec.md)) |
| S-25 | Market Benchmarks & Location Reference | Admin | Curate sourced external benchmarks; maintain location aliases, legacy units, review queue for unresolved locations |
| S-26 | CV Signals & Outcome | Recruiter / TA / Manager; fairness tab Admin | Content and presentation signal lift at equal score; fairness tab for proxy signals ([15](15-cv-signals-and-hiring-outcome-spec.md)) |

> **P0 scope note** ([00](00-product-vision-and-scope.md) §8.1): P0 is single-user — one account holds every "Primary user" listed above simultaneously (Recruiter, TA, Admin, HR, Head of TA collapse to the same person). Every screen ships in P0 **except S-21 Users & Roles**, which has nothing to manage until a second account exists; it activates in **P1.5 — Multi-user**. `UI-8` (identity fields filtered server-side by role) is still built in P0 — it just always evaluates for the one existing role.

## 4. Key screens in detail

### S-04 — JD Review & Criteria

| Element | Behavior |
|---|---|
| Extracted attributes | Each field shows its extracted value and confidence; low-confidence fields are highlighted for review |
| Edit | Every field is editable; edits are marked `user_edited` and never overwritten by re-extraction without confirmation |
| Criteria list | AI-proposed criteria with suggested classification (mandatory / preferred / optional) |
| Add / remove | The recruiter can add custom criteria and remove proposed ones |
| Prohibited criteria | Attempting to add a prohibited attribute is blocked inline with an explanation ([03](03-scoring-and-weighting-engine-spec.md) §11) |
| Gate | Proceeding requires at least one criterion; zero mandatory criteria prompts a confirmation, not a block |
| JD Check panel | Findings JC-1 … JC-7 grouped by severity (must fix or justify / warning / info) with the exact JD phrase highlighted; JC-1 offers "Remove" or "Keep, with reason" (reason required, audited); never auto-edits the JD ([14](14-talent-supply-and-jd-effectiveness-spec.md) §9) |
| Market context card | JC-8: own-data supply, HDI and trend for this category × job location, or "insufficient data"; external benchmarks in a separate block with source, period, and reliability |

### S-05 — Scoring Configuration

| Element | Behavior |
|---|---|
| Weight editor | Live total indicator; save is blocked until the total is exactly 100%, with the gap shown ("94% — 6% remaining") |
| Rebalance helper | Optional "distribute remainder proportionally" action; never auto-applied |
| Mandatory rules | Per rule: condition, failure action (`hard_reject` / `score_penalty` / `warning_only`), penalty value, unknown treatment |
| Band thresholds | Editable with a live preview of how the current pool would re-band |
| Templates | Apply a template (snapshotted, not linked), or save the current configuration as a new template version |
| Impact warning | If candidates are already scored, saving warns that N scores will be marked stale and offers to recalculate |

### S-03 — Create Requisition & JD Upload

| Element | Behavior |
|---|---|
| JD input | **Exactly one JD per requisition**, provided either as a single file (PDF / DOC / DOCX / TXT / XLSX) or as pasted text |
| Multi-file JD | Not supported. Selecting more than one file prompts the recruiter to choose which is the JD — a requisition has one job description by definition |
| Replace | A JD may be replaced later; this creates a new `jd_document.version` and prompts whether to re-derive criteria ([11 §2](11-error-handling-and-edge-cases-spec.md)) |
| Metadata | Title, department, job function, industry, location, seniority, employment type, work mode — pre-filled from extraction, editable |
| Posting metadata | Posted date, posting channels, and whether uploaded CVs will be all applicants or a pre-screened subset. Short helper text explains these drive later supply analytics and cannot be added afterwards |

### S-24 — Talent Supply

| Element | Behavior |
|---|---|
| Scope bar | Job category (required), period, job location, lens indicator ("candidate location"), source label ("your organization's data") |
| Supply map | Table and optional map at country / macro-region / admin-unit level; all vs. qualified side by side; relocatable supply; unknown and suppressed rows always visible |
| Difficulty | HDI value + label, always with its four components and sample sizes; excluded components listed |
| Trend | Supply intensity and raw volume on one chart; label with its Δ value; "insufficient data" where applicable |
| JD effectiveness | Feature-bucket table within the category; A14 and Q14 with equal prominence; association-not-causation notice |
| External benchmarks | Separate block; never on the same axis as own-data figures |
| Taxonomy toggle | "Current units" (default) vs. "as recorded"; comparisons across 2025-07-01 force a single taxonomy |

### S-26 — CV Signals & Outcome

| Element | Behavior |
|---|---|
| Scope bar | Job category (required), period, outcome (interview / offer / acceptance), source label ("your organization's data") |
| Signal table | Content and presentation signals; columns With · Without · Raw lift · At equal score · n. Raw lift is never rendered without the other two |
| Insufficient data | Cell text instead of a number below 30 per group or 10 positive outcomes; open pipelines excluded |
| Notice | Fixed text: association, not cause; does not change any score |
| Fairness tab (admin) | Proxy signals per human stage; findings ≤ 0.8× highlighted and linked to the audit entry |
| Not shown | Any per-candidate CV quality score; any candidate-level row |

### S-06 — CV Upload

**One JD, many CVs.** Every intake mode below adds candidates to the *current requisition*; the JD is never re-supplied per CV.

#### Intake modes

| Mode | How | Typical use |
|---|---|---|
| **Single** | Pick or drop one file | One candidate arrived by email |
| **Mass (multi-select)** | Select many files in one dialog, or drop a multi-file selection | A shortlist of applicants pulled from an inbox |
| **Folder** | Directory picker, or drop a folder onto the drop zone | A local folder per role or client — the common agency case |
| **Archive** | Upload a `.zip` | A client sent a zipped applicant pack |

`SPEC-UX-002` — All four modes are available at every point in a requisition's life. CVs may be added to a requisition that already has scored candidates; new arrivals are processed against the requisition's current `criteria_version` and join the existing ranked list.

#### Folder and archive handling

| # | Rule |
|---|---|
| CVU-1 | Folder intake traverses subfolders recursively, up to a configurable depth (default 5) |
| CVU-2 | Only supported CV formats are queued. Everything else is skipped, never treated as a failed CV |
| CVU-3 | System and lock files are skipped silently: `.DS_Store`, `Thumbs.db`, `desktop.ini`, Office lock files (`~$*`), hidden files, and zero-byte files |
| CVU-4 | A **pre-submission manifest** is always shown before anything is uploaded, e.g. *"312 files found · 287 CVs queued · 25 skipped (18 unsupported, 5 lock files, 2 empty)"*, with the skipped list expandable. Silent skipping is prohibited |
| CVU-5 | Caps are enforced **before** transfer begins: max files per batch and max total size ([10 §7](10-system-architecture-and-data-flow-spec.md)). Exceeding a cap offers to split into multiple batches rather than failing |
| CVU-6 | Archives are expanded server-side in an isolated context with entry-count, total-size, and compression-ratio limits. **Nested archives and password-protected archives are rejected**, with a specific message |
| CVU-7 | Duplicate files within one intake are detected by checksum and queued once (`CV_final.pdf` and `CV_final(1).pdf` produce one candidate) |
| CVU-8 | The originating folder or archive name is captured as batch metadata and offered to the recruiter as a hint (e.g. a suggested requisition or source label). It is **never** written automatically into a candidate field |
| CVU-9 | Relative path within the folder or archive is retained on `raw_candidate` for traceability back to the recruiter's own structure |
| CVU-10 | Upload is chunked and resumable, with per-file progress; a dropped connection resumes rather than restarting the transfer |

#### Post-upload

| Element | Behavior |
|---|---|
| Validation summary | Per-file result: queued, skipped (with reason), or rejected (with reason) |
| Submit | Creates one `analysis_batch` pinned to the current `criteria_version`; returns immediately and hands off to S-08 |
| Partial validity | Valid files proceed; invalid ones never block the batch |
| Mobile | Single upload only; mass, folder, and archive intake are desktop flows |

### S-07 — Privacy Preview

| Element | Behavior |
|---|---|
| Layout | Two columns: original (permission-gated) and the exact `AI_CV` to be transmitted |
| Redaction markers | Every removed element shows its category marker (`[EMAIL REDACTED]`, `[PHOTO REMOVED]`) |
| Report | Detection summary: categories, counts, actions applied, gate result |
| Blocked state | If the gate blocked the candidate, the screen shows the failing categories and the available actions |
| Unauthorized viewer | Sees only the anonymized column, with an explanation rather than an empty panel |

### S-08 — Batch Progress

| Element | Behavior |
|---|---|
| Aggregate | Progress derived from per-candidate states, never tracked separately |
| Funnel | Uploaded → parsed → privacy-approved → analyzed → scored, with live counts |
| Exceptions | `parse_failed`, `privacy_blocked`, `ai_failed` listed with reasons and retry actions |
| Controls | Pause, resume, cancel — each confirming its effect on in-flight work |
| Cost | Estimated and actual token/cost figures where the role permits |
| Background | The user may navigate away; completion produces a notification |

### S-09 — Candidate List

| Column | Notes |
|---|---|
| Candidate | Name or `candidate_id`, per permission |
| Score | With band chip |
| Confidence | Level plus numeric value |
| Evidence coverage | Percentage with a visual bar |
| Mandatory | Pass / warning / failed, with the failing rule on hover |
| Status | Processing or pipeline state |
| Actions | Open, compare, shortlist, reject |

| # | Behavior |
|---|---|
| L-1 | Default sort per the ranking rules ([03](03-scoring-and-weighting-engine-spec.md) §10) |
| L-2 | Sorting by score alone must keep coverage and confidence visible in the row — the tradeoff is never hidden |
| L-3 | Overridden scores are marked, with the original retrievable |
| L-4 | Hard-reject failures sort below passing candidates and are visually distinct, not removed |
| L-5 | Bulk selection supports shortlist/reject with a confirmation naming the count |

### S-10 — Candidate Detail

| Section | Contents |
|---|---|
| Header | Score, band, confidence, evidence coverage, mandatory status, stale indicator |
| Tabs | Overview · Score Breakdown · Why / Why-NOT · Profile · Privacy · Notes & Decisions · History |
| Score Breakdown | Criterion table with weight, raw score, contribution, match state, stage, and expandable evidence |
| Why / Why-NOT | Two panels of equal prominence; Why-NOT items typed as `validation_needed` or `confirmed_concern` |
| Profile | Parsed professional data with provenance chips; identity section only for permitted roles |
| Privacy | Privacy processing report and access to the privacy preview |
| Notes & Decisions | Free-text notes, shortlist/reject with reason, score override with mandatory reason |
| History | Every score version, configuration version, override, and decision, chronologically |

### S-11 — Candidate Comparison

| Element | Behavior |
|---|---|
| Selection | 2–5 candidates; add/remove without restarting |
| Rows | Overall score, confidence, coverage, mandatory status, then one row per criterion |
| Differences | Materially different values are highlighted |
| AI recommendation | Optional "best fit" suggestion, traceable to the same breakdown data — it may not introduce new reasoning |
| Export | The comparison exports as PDF/Excel with provenance preserved |

### S-22 — Audit Log

Filterable by actor, event type, subject, requisition, and date range; append-only; exportable; identity-view and export events are first-class entries.

## 5. Empty, loading, and error states

Every screen defines all four states; "we'll handle it later" is not acceptable for a data-heavy product.

| State | Standard |
|---|---|
| Empty | Explains what will appear and offers the action that creates it |
| Loading | Skeletons for structure-known content; named progress for long operations; never a bare spinner beyond 2 seconds |
| Partial | Renders what is available and names what failed (e.g. "22 of 25 scored — 3 need attention") |
| Error | States what failed, whether data was lost, and the next action; never a raw error code alone, never candidate content in the message |

## 6. Notifications

| Event | Channel | Content |
|---|---|---|
| Batch completed | In-app + optional email | Counts by outcome; no candidate content |
| Batch completed with errors | In-app + optional email | Exception counts and a link to the exceptions view |
| Privacy gate blocked a candidate | In-app | Category-level reason only |
| Budget threshold reached | In-app (Admin) | Percentage of budget consumed |
| Provider degradation | In-app banner | What is affected and what still works |

`SPEC-UX-001` — No notification, email, or push payload may contain candidate identity data or CV content.

## 7. Accessibility

| # | Requirement |
|---|---|
| A-1 | WCAG 2.1 AA: contrast, focus order, keyboard operability for all primary flows |
| A-2 | Provenance, band, and status are conveyed by icon and text, never colour alone |
| A-3 | Data tables have proper headers and are screen-reader navigable |
| A-4 | Live regions announce batch progress and completion |
| A-5 | Score, confidence, and coverage are announced together as a unit, matching the visual invariant |

## 8. Localization

| # | Requirement |
|---|---|
| L10N-1 | UI supports English and Vietnamese, switchable per user |
| L10N-2 | AI-generated text (explanations, summaries, interview questions) is produced in the user's chosen language |
| L10N-3 | Layouts accommodate 20–30% text-length variance without truncation |
| L10N-4 | Dates, numbers, and percentages follow the user's locale; stored values remain canonical |
| L10N-5 | Mixed-language documents (a common Vietnam-market pattern) render without mojibake, including diacritics in names and employers |

## 9. Responsive behavior

| Breakpoint | Support level |
|---|---|
| Desktop (primary) | Full functionality — batch processing, comparison, dashboards |
| Tablet | Review flows: candidate list, detail, shortlist/reject decisions |
| Mobile | Read and decide: dashboard KPIs, candidate detail, shortlist/reject; batch upload and configuration are not mobile flows |

## 10. Screen-to-requirement traceability

| Screen | Requirement area |
|---|---|
| S-03, S-04 | JD upload and analysis (FR-001) |
| S-05 | Scoring configuration and mandatory requirements (FR-004, FR-005) |
| S-06, S-08 | CV upload and batch processing (FR-002, NFR-001) |
| S-07, S-19 | Privacy and anonymization (§38–66) |
| S-09, S-10 | Scoring, breakdown, explainability (FR-006 – FR-008) |
| S-11, S-12 | Comparison and batch summary (FR-010, FR-011) |
| S-13 | Deduplication (added area) |
| S-14, S-15, S-16 | Recruitment analytics (FR-012 – FR-018) |
| S-17 | Reporting (§32) |
| S-20 | Claude integration configuration (FR-019) |
| S-21, S-22, S-23 | Roles, audit, data governance (§33, §35) |
| S-03, S-04 (JD Check panel), S-24, S-25 | Talent supply, hiring difficulty, JD effectiveness & JD Check (FR-020 – FR-022) |
| S-26 | CV signals & hiring outcome, presentation-bias check (FR-023 – FR-024) |
