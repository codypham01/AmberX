# 05 — UX/UI & Screen Spec

## Purpose

The screen-level structure of the extension, aligned to the end-to-end workflow ([01-TA-Requirements/11-end-to-end-workflow.md](../01-TA-Requirements/11-end-to-end-workflow.md)) and its three loops.

## Surface types

| Surface | When used |
|---|---|
| **Popup** (click extension icon) | Quick status: connections summary, active requisitions, Copilot suggestions |
| **Side Panel** | Primary workspace — opens alongside a recruiter's current tab (e.g. while viewing a candidate on a connected platform); hosts JD analysis, candidate list, scoring, comparison, summary |
| **Full-tab app view** | Dashboard, batch processing, settings/connections — screens dense enough to want full width |

## Core screens

| Screen | Purpose | Key requirement source |
|---|---|---|
| First-run / Connections onboarding | Explain the authorized-sources model, connect platforms | [02-BA-User-Stories-AC/epic-15](../02-BA-User-Stories-AC/epic-15-extension-setup-and-account-connection.md) |
| JD Upload & Criteria Review | Upload/paste JD, review/edit extracted criteria | Epic 01 |
| Weighting Screen | Set/adjust weights, blocked until 100% | Epic 01 |
| Candidate Search | NL search, structured filters, connected-source status | Epic 02 |
| Candidate List (ranked) | Ranked, filterable list with Match %, Confidence, Evidence Coverage badges | Epic 04, 07 |
| Candidate Detail | Full profile, score breakdown, Why/Why-NOT, research, notes | Epic 03, 05, 06 |
| Candidate Comparison | Side-by-side table + AI recommendation | Epic 07 |
| Candidate Summary | One-page summary + interview questions, export | Epic 08 |
| Batch Upload & Progress | Upload hundreds of CVs, live progress, funnel result | Epic 09 |
| Dashboard | Funnel, distributions, talent pool, analytics | Epic 10 |
| Merge Review | Side-by-side duplicate comparison, Merge/Keep Separate | Epic 12 |
| Talent Market Map / JD Optimization | Funnel estimate, skill availability, suggested JD changes | Epic 13 |
| Settings → Connections | List/manage source connections | Epic 15 |
| Audit Log | Chronological record of overrides/decisions (TA Manager) | Epic 11 |

## UI invariants (apply across every screen)

1. **Score never appears without its badge trio**: Match % + Confidence + Evidence Coverage always render together (FR-MATCH-012). No screen shows a bare percentage.
2. **Provenance color coding is global**, not per-screen: CV-confirmed / Externally-researched / AI-inference use the same three visual treatments everywhere they appear.
3. **"Why NOT" is always one click from "Why this candidate matches"** — same visual weight, same navigational depth (BR-EXPL-02).
4. **Every irreversible action (Reject, Merge, bulk action, Disconnect) shows a confirmation naming its exact effect** before executing (BR-HITL-03, FR-DEDUP-002).
5. **Stale-score state is a persistent visual indicator**, not a one-time toast — a candidate whose score is outdated stays visibly marked until recalculated (BR-MATCH-03).

## Navigation model

The Side Panel follows the requisition's own state, not a fixed wizard: a recruiter can jump directly to Candidate Search even after reaching Comparison, because sourcing continues throughout a requisition's life (FR-FLOW-003). Loop-back actions (override → re-weighting, JD-optimization → re-weighting, merge-detected → merge review) interrupt the current screen with a modal/panel rather than a full navigation away, so context isn't lost.

## Localization

All screens must render correctly in English and Vietnamese, including AI-generated text (NFR-L10N-001). Layouts must accommodate ~20–30% text-length variance between the two languages without truncation.
