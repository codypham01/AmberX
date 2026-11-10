# 03 — Scoring & Weighting Engine Spec

## Purpose

The technical design of JoSe's core scoring pipeline — the "how" behind [01-TA-Requirements/04-jd-cv-matching-and-scoring.md](../01-TA-Requirements/04-jd-cv-matching-and-scoring.md).

## Pipeline: six stages, run in order

| Stage | Input | Logic | Output |
|---|---|---|---|
| 1. Hard Filter | Candidate profile, JD must-have constraints | Boolean pass/fail against location, minimum experience, must-have skills, language, availability | Pass/Fail + failure reasons |
| 2. Semantic Matching | Candidate skills/title text, JD required terms | Embedding-based similarity so equivalent concepts match (e.g. "Asset Management" ≈ "EAM") | Per-skill semantic match score |
| 3. Experience Matching | Candidate work history, JD experience requirement | Scores depth, recency, and relevance of experience | Experience sub-score |
| 4. Industry Matching | Candidate industry history, JD industry requirement | Scores industry/domain overlap | Industry sub-score |
| 5. Career Fit | Candidate trajectory, JD seniority | Scores whether this role is a coherent next step for the candidate | Career-fit sub-score |
| 6. Candidate Quality | Candidate profile as a whole | Scores profile signal quality independent of this JD (tenure stability, progression coherence) | Quality sub-score |

Candidates failing Stage 1 do not proceed to Stages 2–6 for **must-have** constraints (BR-MATCH-01) but remain visible to the recruiter with the failure reason shown — never silently dropped from the list (a filtered-out candidate is still auditable).

## Weighted aggregation

```
Overall Match % = Σ (criterion_weight_i × criterion_score_i)   for all criteria i, weights summing to 100%
```

Each `criterion_score_i` is produced by whichever of Stages 2–6 is relevant to that criterion (e.g. a "SAP EAM" criterion draws on Stage 2 semantic matching; an "8+ years" criterion draws on Stage 3).

## Confidence Score

A function of data completeness and consistency, independent of the match percentage itself:

```
Confidence = f(
  field_completeness,      // how many required fields had usable data at all
  source_agreement,        // whether merged sources agreed on key facts
  parse_confidence         // CV/OCR extraction confidence for fields used in scoring
)
```

## Evidence Coverage

```
Evidence Coverage % = (criteria backed by CV-confirmed or externally-verified evidence) / (total scored criteria) × 100
```

A criterion scored purely from AI inference (no direct evidence) counts against coverage even if it contributes positively to the Match %. This is deliberate — see [01-TA-Requirements/04-jd-cv-matching-and-scoring.md §Confidence Score & Evidence Coverage](../01-TA-Requirements/04-jd-cv-matching-and-scoring.md).

## Recalculation semantics

- Any change to a Requisition's Criterion set or weights increments `criteria_version` (see [02-data-model-spec.md](02-data-model-spec.md)).
- Existing `Match Score` records referencing an older `criteria_version` are flagged `is_stale = true`.
- Recalculation re-runs the full six-stage pipeline for a candidate; it does not patch the old score incrementally, to avoid drift.

## Override handling

A recruiter override is stored as a separate field on `Match Score` (`override`), never replacing `overall_match_pct`. Anywhere a score is displayed, the UI shows the override value if present, with a visible affordance to reveal the original AI value (BR-HITL-01).

## Non-goals

This engine does not decide shortlist/reject — it only scores. The decision layer is [01-TA-Requirements/10-human-in-the-loop-controls.md](../01-TA-Requirements/10-human-in-the-loop-controls.md). It also does not perform sourcing/parsing — inputs arrive already normalized from the CV Parser and Deduplication components ([01-functional-spec-overview.md](01-functional-spec-overview.md)).
