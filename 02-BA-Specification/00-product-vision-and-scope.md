# 00 — Product Vision & Scope

## 1. Vision statement

> The TA Candidate Scoring & Analytics Tool turns a Job Description and a stack of CVs into an **explainable, ranked, privacy-safe candidate assessment** — and turns the accumulated screening activity into **recruitment performance intelligence** for the TA function.

Two products share one data spine:

1. **Screening** — the daily work: JD in, scored and explained candidates out.
2. **Analytics** — the compounding value: every screening decision becomes evidence about how the TA team actually performs, by recruiter, role type, region, and period.

## 2. Positioning

| The platform is | The platform is not |
|---|---|
| A decision-support system for candidate screening | An automated hiring decision system |
| A configurable, auditable scoring engine with AI-extracted evidence | A black-box "AI CV scanner" emitting a bare percentage |
| A privacy-first pipeline where AI sees qualifications, not identity | A pipeline that forwards raw CVs with PII to a third-party model |
| A recruitment analytics layer built on real screening history | An ATS, HRIS, payroll, or onboarding system |
| An assistant that ranks and recommends | A system that rejects candidates on its own authority |

## 3. Problem statement (quantified where possible)

| Problem | Observable symptom | What the platform changes |
|---|---|---|
| Manual CV review does not scale | Hours per requisition re-reading CVs; volume roles under-screened | Batch scoring of hundreds of CVs against one JD |
| Inconsistent evaluation | Two recruiters rank the same pool differently; no record of criteria used | A stored, versioned scoring configuration applied identically to every candidate |
| No objective comparison | "Gut feel" shortlists that cannot be defended to a hiring manager | Per-criterion breakdown with cited evidence for every candidate |
| No explanation of a score | "Why is this an 87?" has no answer | Criterion → weight → evidence → contribution, exposed for every point of score |
| No historical data | Recruiter specialization, regional performance, and trends are anecdotal | Analytics derived automatically from screening + outcome data |
| Uncontrolled PII exposure | Full CVs, including ID numbers and photos, circulated and sent to third-party AI | Anonymization pipeline + Privacy Gate before any AI call |

## 4. Scope

### 4.1 In scope

| Area | Included |
|---|---|
| **JD intake** | One JD per requisition: a single uploaded file (PDF/DOC/DOCX/TXT/XLSX) or pasted text; structured attribute extraction; criteria derivation |
| **CV intake** | Many CVs per JD, added at any time via single file, multi-file selection, folder, or ZIP archive; text and scanned (OCR); parsing to a normalized candidate schema |
| **Privacy** | PII detection, redaction/generalization, photo removal, Privacy Gate, pseudonymous Candidate ID, AI-response PII re-scan, privacy audit log |
| **Scoring** | Configurable metrics and weights, scoring templates, mandatory requirement rules, deterministic score computation, configurable bands |
| **AI analysis** | Claude-based evidence extraction and assessment, strengths/gaps/missing, recommendation, confidence |
| **Explainability** | Per-criterion breakdown, evidence citation, provenance labelling, Why / Why-NOT views |
| **Comparison & ranking** | Ranked candidate lists, sorting, filtering, side-by-side comparison, batch summary report |
| **Human-in-the-loop** | Override, annotate, shortlist/reject with reason, full audit trail |
| **Analytics** | Funnel, conversion, recruiter specialization, regional performance, monthly/annual/personal reviews, trend analysis, talent supply by candidate location, hiring difficulty, supply trend, JD effectiveness ([14](14-talent-supply-and-jd-effectiveness-spec.md)), CV signals vs. hiring outcome and presentation-bias check ([15](15-cv-signals-and-hiring-outcome-spec.md)) |
| **JD Check** | Rule-based pre-posting advisory on the JD: discriminatory wording, requirement overload, missing salary/work mode, configuration–JD mismatch, market context ([14](14-talent-supply-and-jd-effectiveness-spec.md) §9) |
| **Reporting** | Candidate report and TA performance report; PDF / Excel / CSV export |
| **Administration** | Role-based access, scoring template management, privacy configuration, AI configuration |

### 4.2 Out of scope (this version)

| Excluded | Rationale / disposition |
|---|---|
| Candidate outreach, email, messaging automation | Different product surface; Phase 3 candidate |
| Interview scheduling and interview intelligence | Belongs to ATS/calendar domain |
| Offer management, payroll, onboarding execution | HRIS domain; the platform consumes onboarding *outcomes*, it does not run them |
| Full ATS replacement | The platform augments an ATS; it does not own requisition lifecycle of record |
| External candidate sourcing / web crawling of profiles | The platform scores what the recruiter supplies; no third-party scraping. Talent-supply analytics ([14](14-talent-supply-and-jd-effectiveness-spec.md)) are computed from the organization's own data only; external market figures are manually curated reference values, never scraped |
| Background checks, credit/criminal record verification | Legally distinct processing with its own consent basis |
| Video interview or voice assessment | Not in the AI scope; introduces biometric-data obligations |
| Automatic rejection without human action | Prohibited by design (see AD-1 and the human-in-the-loop principle) |

### 4.3 Explicitly prohibited behavior

These are not "not built yet" — they must not be built.

| # | Prohibition |
|---|---|
| PRO-1 | Sending government IDs, financial data, or credentials to the AI provider under any configuration |
| PRO-2 | Using photograph, gender, age, marital status, religion, ethnicity, health, or comparable attributes as scoring input |
| PRO-3 | Auto-rejecting or auto-hiding a candidate without a recorded human action |
| PRO-4 | Displaying a score anywhere without an accessible breakdown |
| PRO-5 | Logging raw PII values (email, phone, ID numbers) in application, error, or debug logs |
| PRO-6 | Allowing an ordinary admin setting to route highly sensitive identifiers to the AI layer |

## 5. Users and value

| Persona | Primary job-to-be-done | Value delivered |
|---|---|---|
| Recruiter / TA Specialist | Screen a large CV pool fast and defensibly | Hours → minutes per requisition; a defensible answer to "why this candidate" |
| Headhunter | Reuse one candidate across many roles | Re-score against a new JD without re-parsing or re-uploading |
| TA Manager / Head of TA | Ensure consistency and see team performance | Standardized criteria, override visibility, team analytics |
| HR / HRBP | Understand recruitment effectiveness | Onboarding rate, time-to-hire, regional and category performance |
| Administrator / RecOps | Control configuration and compliance posture | Template governance, privacy defaults, complete audit trail |

## 6. Success criteria

The platform is successful when all of the following are simultaneously true:

| # | Criterion | Verified by |
|---|---|---|
| SC-1 | A recruiter can go from JD upload to a ranked, explained shortlist in a single working session, for a batch of 100+ CVs | Time-to-shortlist metric ([12](12-success-metrics-and-kpis-spec.md)) |
| SC-2 | Every displayed score can be traced to criterion → weight → evidence, with no exception path in the UI | Automated UI/API invariant test ([09](09-ux-ui-and-screen-spec.md)) |
| SC-3 | No AI request in production contains a detectable direct identifier | Privacy Gate audit + AI-payload sampling ([06](06-privacy-anonymization-engine-spec.md)) |
| SC-4 | Re-running the same candidate against the same configuration reproduces the same score | Determinism test ([03](03-scoring-and-weighting-engine-spec.md)) |
| SC-5 | Recruitment analytics reconcile exactly with the underlying screening records | Reconciliation test ([08](08-analytics-and-reporting-spec.md)) |
| SC-6 | Every override, decision, and configuration change is attributable to a person and a time | Audit completeness metric ([07](07-security-compliance-and-data-governance-spec.md)) |

## 7. Constraints and assumptions

### Constraints

| # | Constraint | Source |
|---|---|---|
| C-1 | The AI provider is Claude, accessed over the Anthropic API | Product decision |
| C-2 | Anonymization must occur before any AI call, server-side, non-bypassable | Privacy requirement (AD-2) |
| C-3 | Final scores must be computed by the platform, not the model | Auditability requirement (AD-1) |
| C-4 | The system processes international CVs; PII detection must be multi-country, multi-language | Requirement §51 |
| C-5 | Vietnamese and English must both be supported for input documents and generated text | Market requirement |
| C-6 | Candidate personal data processing must satisfy Vietnam Decree 13/2023/NĐ-CP and GDPR where in scope | Legal |

### Assumptions (to be confirmed before build)

| # | Assumption | Impact if wrong |
|---|---|---|
| A-1 | The organization has a lawful basis (consent or legitimate interest) to process candidate CVs for screening | Legal blocker; changes retention and notice design |
| A-2 | Recruitment outcome data (interview / offer / onboarded) will be recorded in the platform or imported from an ATS | Analytics (use case B) loses its input; funnel becomes partial |
| A-3 | Typical batch size is ≤ 300 CVs; peak ≤ 1,000 | Sizing of batch orchestration and cost model |
| A-4 | Cross-border transfer of anonymized CV content to the AI provider is acceptable under the org's policy | May force a regional deployment or on-prem model decision |
| A-5 | Users accept a short processing delay for batch scoring in exchange for lower cost (async/batch AI processing) | Forces all-interactive processing, raising cost per CV |

## 8. Release strategy

| Phase | Theme | Contents |
|---|---|---|
| **P0 — MVP** | Prove the core loop, single-user | Login (single account), JD upload, CV upload (single + batch), parsing, **PII anonymization + Privacy Gate**, scoring configuration, Claude integration, scoring, ranking, explanation, comparison, basic dashboard, export |
| **P0.5 — JD Check** | Help before posting | Rule-based JD Check JC-1 … JC-7 ([14](14-talent-supply-and-jd-effectiveness-spec.md) §9); needs no history, may ship with P0 |
| **P1 — Analytics** | Prove the compounding value | Pipeline/outcome tracking, recruiter analytics, regional analytics, monthly/annual/personal reviews, trends, advanced filters, dedup & unified candidate profile, talent supply map, Hiring Difficulty Index, supply trend, JD effectiveness, external benchmarks ([14](14-talent-supply-and-jd-effectiveness-spec.md)), CV signal lift at equal score and presentation-bias check ([15](15-cv-signals-and-hiring-outcome-spec.md)) |
| **P1.5 — Multi-user** | Open the platform to a team | Additional accounts, role permission matrix enforced ([07](07-security-compliance-and-data-governance-spec.md) §3), team-scoped visibility, per-role UI |
| **P2 — Intelligence** | Extend beyond screening | Talent pool matching against the existing candidate database, multi-JD matching, predictive hiring analytics, recruiter benchmarking, AI-generated TA insights, automated shortlist proposals |

The P0 cut is deliberate: it delivers the full value chain for one requisition (including the privacy pipeline, which cannot be retrofitted) without depending on accumulated historical data, which P1 analytics requires.

### 8.1 P0 single-user scope

| # | Decision |
|---|---|
| SU-1 | P0 runs with exactly one account, holding the `admin` role — no team-scoping, no per-role UI, no cross-role permission checks to build |
| SU-2 | The data model is **not** simplified: `organization_id`, `role`, and every FK that supports multiple users stay as specified in [02](02-data-model-spec.md). Only the enforcement/UI layer for those fields is deferred |
| SU-3 | Privacy, encryption, retention, and audit controls ([06](06-privacy-anonymization-engine-spec.md), [07](07-security-compliance-and-data-governance-spec.md)) apply in full regardless of user count — they protect the candidate, not the platform's internal users, and are not deferrable |
| SU-4 | Moving to **P1.5 — Multi-user** means provisioning additional accounts against the existing schema and building the role-matrix enforcement in [07](07-security-compliance-and-data-governance-spec.md) §3 — not a data migration |
| SU-5 | P0 captures the fields that P1 supply analytics depend on — `requisition.posted_at`, `posting_channels[]`, `work_mode`, `intake_completeness`, `raw_candidate.intake_channel`, and `location_reference` resolution ([14](14-talent-supply-and-jd-effectiveness-spec.md) §4) — because they cannot be reconstructed afterwards. Likewise `cv_signal_snapshot` is written at every score from P0 ([15](15-cv-signals-and-hiring-outcome-spec.md) §4) |
