# Findings after the REQ-2026-001 trial run (synthetic data)

> English version of [REQ-2026-001_phat-hien-sau-chay-thu.md](REQ-2026-001_phat-hien-sau-chay-thu.md). Both versions carry the same content.

Scoring report (Vietnamese): [REQ-2026-001_bao-cao-cham-diem.md](REQ-2026-001_bao-cao-cham-diem.md). The engine ran the formulas in `02-BA-Specification/03` correctly, and all 5 candidates passed invariants T-1, T-2, T-3, T-4, T-7. The issues below are in the **design of the formulas in the spec**, not code bugs.

## To decide before running real data

| # | Finding | Example in this run | Suggestion |
|---|---|---|---|
| 1 | **Evidence Coverage does not detect thin CVs.** `unknown` criteria are excluded from the denominator, so the less information a CV has, the more easily coverage reaches 100%. | CAND-004 (6/7 criteria with no data) still has coverage **100%**. | Also show "x/7 criteria have data" next to coverage, or compute coverage over all criteria. |
| 2 | **Confidence is too high for thin CVs.** `evidence_directness` = 1/1 pulls the score up. | CAND-004 reaches 63, level **Medium**, though it is almost empty. | Add a floor rule: if `field_completeness` < 0.5 then level = Low. |
| 3 | **The neutral value 50 for `unknown` items adds "free" points.** | CAND-004 gets 35/70 points from empty items, total 65, close to CAND-005 (67.39), whose expertise matches the JD very closely. | Keep 50 but show the "unverified" points separately in the UI, or use `exclude_and_renormalize` for some criteria. |
| 4 | **Scores saturate at 100.** `matched` = 100, so 9 years cannot be told apart from 5 years of experience. The spec also contradicts itself: table §4.1 says `matched` = 100, but example §7 uses 93 and 92. | CAND-001 = **100/100**. If many people reach 100, only the tie-break tells them apart. | Define an 80–100 scale for `matched` by how far the threshold is exceeded, and make the spec consistent. |
| 5 | **The spec has no formula for `partially_matched`.** It only says "40–80, computed by the stage". | The pilot set `40 + 40 × ratio` itself (ratio = years / threshold, or matched skills / total), default 60 for the other criteria. | Settle a formula per `metric_type` and write it into spec 03. |
| 6 | **A fixed 15% penalty is too heavy relative to the shortfall.** | CAND-005 is only 0.6 years short on SAP but is penalized from 79.28 → 67.39, dropping below CAND-002 (who has no full-cycle experience). A real recruiter would probably rank CAND-005 higher. | Penalize by size of shortfall (e.g. 3% per 0.2 years short), or change this rule to `warning_only`. **This is exactly the kind of error that a hand-ranked reference dataset would catch.** |
| 7 | **Location weighs only 5% though it can be a knock-out factor.** | CAND-005 not moving to HCMC loses only 5 points. | If the JD requires office attendance, it should be a `mandatory_rule` rather than just a weighted criterion. |
| 8 | **A `hard_reject` rule accepts a one-sentence self-claim.** | CAND-004 is counted "S/4HANA: pass" only on the sentence "Da lam S/4HANA". | For `hard_reject` rules, require evidence with context (project, year); otherwise treat as `unknown` → warning. |

## Privacy

| # | Finding | Suggestion |
|---|---|---|
| 9 | **Graduation years remain in the version sent to the AI and reveal age** (e.g. "2012", "2017"). The spec masks date of birth but not graduation year. | Add a graduation-year generalization rule to spec 06, or drop the year and keep only the degree. |
| 10 | The Privacy Gate currently uses only regex; it does not detect names written in other forms (unaccented, abbreviated) or names of referees. | Add NER when running real data; meanwhile the recruiter previews the anonymized version. |

## What worked as specified

- **Grounding (V4):** caught a quote invented by the "AI" in CAND-004. The quote was dropped and the criterion lowered to `unknown`, as SPEC-EXPL-004 requires.
- **Hard reject does not hide the candidate:** CAND-003 is still fully shown, ranked last, with a reason (SPEC-SCORE-002).
- **Score separated from the AI:** AI output contains no score field; re-running gives identical results (T-3); changing band thresholds does not change scores (T-7).
- **PII scan of outputs too:** no name, email, or phone number leaked into folders 02, 04, 06, 07.

## Limits of this run

- Claude's output was written by hand by the pilot author following the schema; **real Claude was not called**. The next step is to run the same 5 CVs through the Claude API (or Claude in a folder) and compare with the simulated output.
- Parser data (years, location) was also entered by hand.
- The paired-candidate test (identical expertise, different identity, T-6) was not run. The engine does not read identity data, so in principle it would pass, but it was not measured.
