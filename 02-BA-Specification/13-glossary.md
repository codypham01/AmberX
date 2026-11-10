# 13 — Glossary

Shared vocabulary for product, engineering, TA, QA, and compliance. Where a term has a loose everyday meaning and a precise meaning in this platform, the precise meaning is what governs.

## Product & recruiting terms

| Term | Meaning |
|---|---|
| **JD** | Job Description — the source document defining a role's requirements |
| **TA** | Talent Acquisition — the recruiting function this product serves |
| **Requisition** | A single open role being recruited; the unit of work that a JD, its scoring configuration, and its candidate pipeline attach to |
| **Candidate** | The canonical person record, addressed by a pseudonymous `candidate_id` |
| **Raw candidate** | One uploaded CV file and its parsed output, before duplicate resolution |
| **Unified candidate profile** | A single candidate record assembled by merging duplicates, retaining links to every contributing source |
| **Funnel** | The canonical reporting shape: CV received → screened → shortlisted → interviewed → offered → accepted → onboarded |
| **Onboarding rate** | `onboarded ÷ accepted`. Always displayed with its denominator named, because the term is ambiguous in common usage |
| **Time-to-hire** | `accepted.occurred_at − requisition.opened_at` — measured at requisition level, not candidate level |
| **Job category** | A normalized taxonomy value used for specialization analytics; never a raw free-text job title |
| **Job-location lens / candidate-location lens** | The two ways location appears in analytics: where the *jobs* are (requisition location) versus where the *candidates* for a job live. Never mixed in one figure ([14](14-talent-supply-and-jd-effectiveness-spec.md) §3) |
| **Talent supply** | Candidates the organization received for a job category, grouped by candidate location. Supply *to this organization*, not the national market |
| **Qualified supply** | Candidates at or above the configured band (default `good`) with no hard-reject failure |
| **QPR** | Qualified candidates per requisition |
| **Relocatable supply** | Non-local candidates whose CV explicitly states willingness to relocate (never inferred) |
| **Hiring Difficulty Index (HDI)** | 0–100 composite of thin supply, slow time to 5 qualified, strict mandatory bar, and offer declines; always shown with its components |
| **Supply intensity** | Candidates per open requisition per month — the trend measure, so that posting more jobs does not look like a growing market |
| **A14 / Q14** | Applicants / qualified candidates received in the first 14 days after a job is posted |
| **JD Check** | Rule-based, advisory review of a JD before posting: discriminatory wording, requirement overload, missing salary or work mode, configuration–JD mismatch, market context |
| **Intake completeness** | Whether a requisition's uploaded CVs are all applicants or a pre-screened subset; volume metrics use only the former |
| **Location reference** | The canonical location taxonomy with aliases and legacy units (e.g. Vietnam's July 2025 provincial merger) |
| **CV signal** | A deterministic feature of how a CV is written: **content** (stated evidence), **presentation** (layout, length, structure), or **proxy** (gap, photo, employer / school brand). Never a scoring input ([15](15-cv-signals-and-hiring-outcome-spec.md)) |
| **Score-adjusted lift** | Outcome rate with a CV signal ÷ without, compared within the same score band, so qualification differences already in the score are not read as a writing effect |
| **Presentation-bias check** | Fairness view testing whether proxy or presentation signals change advancement at equal score |
| **Market benchmark** | An admin-curated, sourced, dated external reference value; never scraped and never blended into own-data figures |

## Scoring terms

| Term | Meaning |
|---|---|
| **Criterion** | One scored factor of a requisition (e.g. Technical Skills), with a classification and a weight |
| **Weight** | The percentage a criterion contributes; all criteria of a configuration version sum to exactly 100% |
| **Mandatory / preferred / optional** | Criterion classification. Mandatory criteria gate a match through a mandatory rule; preferred and optional contribute positively without gating |
| **Mandatory rule** | A machine-evaluable condition with a failure action: `hard_reject`, `score_penalty`, or `warning_only` |
| **Hard reject ceiling** | The score cap (default 59) applied when a `hard_reject` rule fails — the candidate remains visible and scored, but is unmistakably non-viable |
| **Overall score** | The 0–100 headline score computed by the Scoring Engine, never by the AI model |
| **Band** | The label derived from the score against configurable thresholds: Excellent / Strong / Good / Moderate / Low |
| **Score breakdown** | The per-criterion record of weight, raw score, contribution, match state, evidence, and pipeline stage |
| **Confidence Score** | How much the *score* can be trusted, computed from data completeness, parse quality, evidence directness, and source consistency |
| **Model confidence** | The AI model's own stated certainty about its assessment — a different figure from Confidence Score, never conflated with it |
| **Evidence Coverage** | The share of scored criteria backed by CV-explicit evidence rather than inference or absence |
| **Match state** | Per criterion: `matched`, `partially_matched`, `not_matched`, or `unknown` |
| **Unknown score policy** | How a criterion with no data is scored: `neutral_partial` (default), `zero`, or `exclude_and_renormalize` |
| **Stale score** | A score computed against an earlier `criteria_version`; remains visible with a persistent marker until recalculated |
| **Override** | A recruiter-set score value stored alongside — never replacing — the engine-computed score |
| **criteria_version** | The integer that increments on any change to criteria, weights, mandatory rules, or bands; every score records the version it was computed against |

## AI & explainability terms

| Term | Meaning |
|---|---|
| **Provenance** | The stored label on every fact: `cv_explicit`, `ai_inferred`, or `missing`. A data field, not a UI style |
| **Explainable** | A score is explainable if and only if every point traces: criterion → weight → evidence (with provenance) → contribution → stage |
| **Grounding** | The requirement that every generated claim trace to supplied input; enforced by validating quoted evidence against the transmitted `AI_CV` |
| **Why NOT** | The counterpart view to "why this candidate matches": items to validate before proceeding, framed as checks, never as rejection verdicts |
| **Validation needed** | A "Why NOT" item caused by absent data — worded as something to confirm, never as a conclusion about the candidate |
| **Confirmed concern** | A "Why NOT" item backed by evidence, as opposed to one caused by missing data |
| **Structured output** | The schema-constrained response format the model must return; unknown fields are rejected |
| **Prompt cache** | The reused stable prefix (system prompt + structured JD + criteria) that makes batch scoring economical |
| **Evaluation set** | The held-out set of JD↔CV pairs with agreed expected assessments, run before any model or prompt change reaches production |

## Privacy terms

| Term | Meaning |
|---|---|
| **PII** | Personally identifiable information — see the thirteen categories in [06 §3](06-privacy-anonymization-engine-spec.md) |
| **Place of origin** | "Quê quán / nguyên quán / hộ khẩu" — removed, never configurable, never a location input; distinct from current city of residence |
| **Original CV** | The immutable uploaded file plus the identity record derived from it; restricted access, every read audited |
| **AI_CV** | The anonymized, minimized candidate representation — the only candidate content the AI layer may receive |
| **Privacy Gate** | The mandatory, non-bypassable server-side control between anonymization and AI processing; issues a content-bound approval token or blocks |
| **Approval token** | A short-lived, single-use token binding a Privacy Gate pass to an exact `ai_cv` content hash |
| **Blocking category** | A PII category whose residual presence blocks AI processing (government IDs, protected attributes, photographs, contact details, exact address, DOB) |
| **Pseudonymization** | Replacing the candidate's name with a stable, non-guessable `candidate_id` such as `CAND-000412` |
| **Re-identification** | Re-associating a result with the real person at display time, for permitted roles only, always audited |
| **Generalization** | Reducing precision while preserving usefulness — e.g. a street address becoming "Ho Chi Minh City, Vietnam" |
| **Privacy preview** | The side-by-side view of original versus anonymized content, generated from the exact payload that will be transmitted |
| **Privacy processing record** | Per-candidate evidence of anonymization: categories, counts, actions, gate result — never the values themselves |

## Governance terms

| Term | Meaning |
|---|---|
| **Human-in-the-loop (HITL)** | The principle and control set ensuring a person can see, override, and audit every AI output; no shortlist or rejection occurs without a recorded human action |
| **Decision support vs. automated decision** | The platform is decision support. Preserving that distinction is a hard design constraint, and it is what keeps the product outside solely-automated decision-making territory under GDPR Art. 22 |
| **Audit entry** | An append-only, immutable record of a state-changing action with actor, timestamp, and before/after values |
| **Data classification** | C1 identity · C2 professional · C3 derived AI output · C4 audit · C5 secrets · C6 aggregates ([07 §2](07-security-compliance-and-data-governance-spec.md)) |
| **Erasure** | Removal or irreversible anonymization of a candidate's data across every store, preserving value-free audit evidence |
| **Fairness audit** | The review of whether score outcomes correlate with any recorded protected characteristic, or whether proxy CV signals change advancement at equal score; any finding is treated at the highest severity |

## Specification conventions

| Term | Meaning |
|---|---|
| **AD-1 … AD-4** | The four architectural decisions everything else depends on ([README](README.md)) |
| **SPEC-\<AREA\>-###** | A specification statement engineering must satisfy |
| **INV-\<AREA\>-##** | A data invariant that must always hold and is continuously tested |
| **PRO-#** | An explicitly prohibited behavior ([00 §4.3](00-product-vision-and-scope.md)) |
| **P0 / P1 / P2** | MVP / high-value fast-follow / advanced capability |
| **must / must not** | A hard requirement; violation is a defect |
| **should** | A strong default; deviation requires a recorded design decision |
