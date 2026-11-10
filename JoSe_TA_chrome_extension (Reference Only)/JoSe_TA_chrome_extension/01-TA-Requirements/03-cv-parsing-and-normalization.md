# 03 — CV Skim & Scan (Parsing & Normalization)

## Purpose

Recruiters should not have to manually re-key CV content. JoSe reads a CV — however it was received — and produces a normalized, comparable candidate record.

## Actors

- TA Specialist (primary)

## Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-CV-001 | The system shall accept a single CV upload or a batch of CVs in one action. | P0 |
| FR-CV-002 | The system shall parse CVs in PDF and DOCX format. | P0 |
| FR-CV-003 | The system shall apply OCR to scanned/image-based CVs (e.g. a photographed or scanned PDF) so they can be parsed like native text CVs. | P1 |
| FR-CV-004 | The system shall extract, at minimum: Name, Current Position, Current Company, Total Experience, Relevant Experience, Skills, Industries, Previous Companies, Education, Certifications, Languages, Location, Career Progression, Employment Gaps. | P0 |
| FR-CV-005 | The system shall normalize extracted fields to a common schema so candidates from different sources/formats can be directly compared (e.g. consistent date formats, deduplicated/canonicalized skill names, standardized seniority levels). | P0 |
| FR-CV-006 | The system shall flag CVs (or fields) it could not confidently parse, rather than silently guessing, and route them for manual review. | P0 |
| FR-CV-007 | The system shall detect and surface employment gaps (periods of unexplained non-employment) as a distinct, visible data point. | P1 |
| FR-CV-008 | The system shall retain a link back to the source file for every parsed candidate so a recruiter can always open the original CV. | P0 |
| FR-CV-009 | The system shall detect duplicate CVs/candidates (same person, possibly different CV versions) within a batch or against the existing candidate pool. Full cross-source aggregation/merge behavior is defined in [12-candidate-aggregation-and-deduplication.md](12-candidate-aggregation-and-deduplication.md). | P1 |

## Business Rules

- BR-CV-01: Parsing confidence below a configurable threshold must surface a "needs manual review" flag rather than a false-confident extraction.
- BR-CV-02: Normalization must never overwrite the original CV text/file — normalized fields are a derived, editable layer on top of an immutable source document.
- BR-CV-03: A candidate record is not eligible for JD matching (see [04-jd-cv-matching-and-scoring.md](04-jd-cv-matching-and-scoring.md)) until core required fields (Name, Skills, Total Experience) are present or explicitly marked reviewed by a recruiter.

## Dependencies

- Shares upload/parsing infrastructure with JD Analysis ([01-jd-analysis.md](01-jd-analysis.md)).
- Feeds: Matching & Scoring, Candidate Research, Batch Processing.
