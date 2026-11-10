# 00 — Overview, Personas & Guiding Principles

## 1. Product in one sentence

> Upload a Job Description and a stack of CVs → the platform anonymizes the CVs, scores every candidate against configurable, explainable criteria, ranks them, explains each score with evidence — and then turns the resulting recruitment activity into TA performance analytics.

## 2. What the product is, and what it is not

| It is | It is not |
|---|---|
| A decision-**support** tool for candidate screening | An automated hiring decision engine |
| A configurable, auditable scoring system | A black-box "AI CV scanner" that emits a bare percentage |
| A privacy-first AI pipeline (AI sees qualifications, not identity) | A tool that forwards raw CVs including PII to a third-party model |
| A recruitment analytics platform over real screening history | A general HRIS, ATS replacement, or payroll/onboarding system |

## 3. Two product surfaces, one data spine

| Use case | What the user does | What they get |
|---|---|---|
| **A. Candidate screening & analysis** | Uploads a JD and one or many CVs, picks/edits a scoring configuration | Ranked, scored, explained candidates with strengths, gaps, and a recommendation |
| **B. TA performance & recruitment analytics** | Works normally over weeks/months; records outcomes (interview, offer, onboarded) | Funnel analytics, recruiter specialization, regional hiring performance, monthly/annual/personal reviews, plus talent supply by candidate location, hiring difficulty, supply trend, JD effectiveness (FR-020 – FR-022), and which CV signals go with offers, with a presentation-bias check (FR-023 – FR-024) |

Use case B is only credible because it is fed by the real, logged activity of use case A. Analytics is not a separate data-entry burden — it is a by-product of screening work already done in the tool.

## 4. Personas

> **P0 scope note:** the first build serves a single account that folds every persona below into one operator — mainly P1's daily screening job, plus enough of P3/P5's configuration duties (criteria, privacy rules, AI settings) to run the tool solo. The personas stay as written because they define the information architecture and permission model the product is designed toward ([00 §8.1](../02-BA-Specification/00-product-vision-and-scope.md)); P2–P5 become distinct accounts with scoped views starting in **P1.5 — Multi-user**, not a redesign.

### P1 — Recruiter / TA Specialist (primary user)

- Handles multiple open requisitions simultaneously, each with tens to hundreds of CVs.
- Success measured by: time-to-screen, shortlist quality (hiring-manager acceptance), requisitions closed.
- Pain today: manual CV re-reading, inconsistent criteria between recruiters, no defensible answer to "why this candidate?"
- Needs from this product: speed on volume, consistency, and an explanation they can forward to a hiring manager without editing.

### P2 — Headhunter / Agency Recruiter

- Works across many clients and roles at once; the same candidate is frequently reconsidered for different JDs.
- Needs: fast re-scoring of an existing candidate against a new JD without re-uploading, and a clean client-facing candidate report.

### P3 — TA Manager / Head of TA (secondary user)

- Reviews shortlists, approves scoring configurations for senior/critical roles, consumes team analytics.
- Cares about consistency across recruiters and the defensibility (bias, fairness, audit) of screening decisions.
- Needs: team dashboards, override visibility, fairness auditability.

### P4 — HR / HR Business Partner

- Consumes recruitment effectiveness data at a company level; not a daily screening user.
- Needs: onboarding rate, time-to-hire, quality trends, regional and job-category performance.

### P5 — Administrator / RecOps (tertiary user)

- Owns scoring templates, privacy configuration, role assignment, and AI integration settings.
- Needs: configuration control, audit completeness, and the guarantee that privacy defaults cannot be silently weakened by ordinary users.

## 5. Guiding principles

These apply to **every** requirement in this folder. A requirement that conflicts with one of these is a defect in the requirement, not an exception to the principle.

1. **AI proposes, the recruiter disposes.**
   No AI output may shortlist, reject, or rank a candidate out of view without a human-visible, human-overridable action.

2. **Privacy before intelligence.**
   No candidate content reaches the AI layer until the Privacy Gate has confirmed anonymization (requirement document §49–50; specification [06](../02-BA-Specification/06-privacy-anonymization-engine-spec.md)). This ordering is architectural, not procedural.

3. **Every score must be explainable.**
   A percentage with no criterion → weight → evidence breakdown is not an acceptable output anywhere in the product. Scores carry a Confidence Score and Evidence Coverage so the user knows how much to trust them.

4. **Provenance must be labelled, never blended.**
   Every fact shown is one of: **CV-explicit**, **AI-inferred**, or **Missing/Unconfirmed**. These are distinct data states, not styling choices.

5. **Configurability over hard-coding.**
   Criteria, weights, mandatory rules, score bands, and privacy rules are configurable. Nothing about scoring is a fixed black box.

6. **Missing data means "validate", not "reject".**
   An absent data point is a gap to confirm with the candidate, never by itself grounds for the system to imply unsuitability.

7. **The scoring engine owns the score, not the AI model.**
   The AI extracts evidence and assesses fit; the platform's own scoring engine applies weights and rules and computes the final number. This keeps scoring consistent, auditable, and reproducible.

8. **Personal characteristics never influence a score.**
   Contact details, photo, age, gender, marital status, religion, and comparable attributes are excluded from scoring by design — not merely discouraged by policy.

## 6. Problem statement (baseline)

Manual CV screening today produces:

- High time cost on high-volume requisitions.
- Inconsistent evaluation between recruiters and between weeks.
- No objective basis for comparing candidates.
- No standardized scoring criteria and no record of which criteria were used.
- No traceable reason why a candidate received a given assessment.
- No historical data for recruiter performance, specialization, or regional effectiveness analysis.
- Uncontrolled exposure of candidate personal data during screening and when sharing CVs internally.

## 7. Cross-references

| Topic | Where |
|---|---|
| Full functional requirements (FR-001 – FR-024, privacy §38–66, NFRs, role matrix) | [TA_Candidate_Scoring_Analytics_Tool_Requirements.md](TA_Candidate_Scoring_Analytics_Tool_Requirements.md) |
| Full journey and its loops | Specification [10 §3](../02-BA-Specification/10-system-architecture-and-data-flow-spec.md) |
| What ships first | Specification [00 §8](../02-BA-Specification/00-product-vision-and-scope.md) |
| Vocabulary | Specification [13-glossary.md](../02-BA-Specification/13-glossary.md) |
| Technical realization | [../02-BA-Specification](../02-BA-Specification) |
