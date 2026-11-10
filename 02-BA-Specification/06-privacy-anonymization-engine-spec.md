# 06 — Privacy & Anonymization Engine Spec

## 1. Purpose and objective

The platform must ensure that **Claude receives only the information necessary for candidate–job matching**, and that candidate personal data is not exposed to users, logs, exports, or third parties beyond what each role legitimately requires.

> **Core statement (BR-PII-001):** No unnecessary personally identifiable information shall be provided to the AI provider during candidate scoring and analysis.

Candidates are evaluated on skills, experience, education, certifications, industry background, job history, technical capability, languages, and professional achievements — and on nothing else.

## 2. Architecture position

```mermaid
flowchart TD
    A["Original CV<br/>(immutable, encrypted)"] --> B["File security validation"]
    B --> C["Text / layout extraction<br/>(+ OCR when needed)"]
    C --> D["PII Detection Engine"]
    D --> E["Anonymization Engine<br/>redact / mask / replace / generalize"]
    E --> F{"Privacy Gate<br/>residual PII = 0?"}
    F -->|blocked| G["AI processing blocked<br/>candidate = privacy_blocked<br/>reason recorded (no values)"]
    F -->|approved + token| H["AI_CV<br/>pseudonymous, minimized"]
    H --> I["Claude Connector"]
    I --> J["AI Response Validator<br/>second-pass PII scan"]
    J --> K["Scoring Engine → results"]
    K --> L["Re-identification at display,<br/>only for permitted roles"]
```

Two representations exist for every candidate, permanently separated:

| Representation | Contains | Who/what may read it |
|---|---|---|
| **Original CV + `candidate_identity`** | Name, contact, address, social URLs, photo, DOB, government IDs, full document | Only users with `can_view_candidate_identity`; every read is audited |
| **`AI_CV`** | Pseudonymous ID, generalized location, experience, education, skills, certifications, achievements | The AI layer, the scoring pipeline, and any role |

`SPEC-PRIV-001` — The AI processing path has **no code path** that can read `candidate_identity`. This is enforced by service boundary and data access policy, not by convention.

## 3. Sensitive information categories and default handling

| # | Category | Examples | Default action | Configurable | Sent to AI |
|---|---|---|---|---|---|
| 1 | Personal name | Full name, nickname, name in headers/footers | Replace with `candidate_id` | ✅ (label format only) | ❌ |
| 2 | Contact details | Personal/work email, phone, mobile, WhatsApp, Telegram, Skype, messaging IDs | Redact | ✅ | ❌ |
| 3 | Exact address | House/unit number, street, building, postal code, GPS coordinates | Generalize to city + country | ✅ | Generalized only |
| 4 | Social / profile URLs | LinkedIn, Facebook, Instagram, X, TikTok, GitHub, personal site, portfolio, Behance, Dribbble, YouTube, Discord | Redact | ✅ | ❌ |
| 5 | Government & financial IDs | National ID, citizen ID, passport, driver's licence, tax ID, social security, visa, work permit, employee ID, bank account, card details | Remove | ❌ **never configurable** | ❌ **never** |
| 6 | Date of birth / age | DOB, birth year, stated age | Redact (retain derived experience duration) | ✅ | ❌ |
| 7 | Photograph | Embedded portrait, image region detected as a face | Remove / replace with placeholder | ✅ (`remove` \| `placeholder` \| `mask` only) | ❌ **never** |
| 8 | Protected attributes | Gender, race/ethnicity, religion, marital status, pregnancy/family status, disability, health, political affiliation, sexual orientation | Redact and exclude from scoring | ❌ **never configurable** | ❌ **never** |
| 9 | Emergency contact | Name, phone, address, relationship | Remove | ✅ | ❌ |
| 10 | References | Referee name, title, employer contact, email, phone | Redact; may retain "References available: yes" | ✅ | ❌ (flag only) |
| 11 | Family / relationships | Spouse, children, parents, family employment or contacts | Remove | ✅ | ❌ |
| 12 | Signature / handwriting image | Scanned signature block | Remove | ✅ | ❌ |
| 13 | Place of origin | "Quê quán", "Nguyên quán", "Hộ khẩu thường trú", place of birth — distinct from current city of residence | Remove | ❌ **never configurable** | ❌ **never** |

Category 13 is a common field on Vietnamese CVs and a known basis for discrimination in hiring; it is never a location input for scoring or for talent-supply analytics ([14](14-talent-supply-and-jd-effectiveness-spec.md) SUP-PRIV-4). The current city of residence (category 3, generalized) is the only candidate location the platform keeps. District / ward names — still common on CVs after Vietnam abolished the district level in July 2025 — are treated as part of the exact address and dropped during generalization.

### Non-configurable rules

`SPEC-PRIV-002` — Categories 5, 7, 8, and 13 must not be routable to the AI layer by **any** administrative setting, feature flag, environment variable, or API parameter. The configuration schema must not express that state; an attempt to set it is rejected and audited.

For CV signal analytics ([15](15-cv-signals-and-hiring-outcome-spec.md)), the only trace of a removed photograph is the category count in `privacy_processing_record` (`photo_present`). The image itself is never stored or analyzed for that purpose, and no other redacted value becomes a signal.

### Retained (never redacted, as they are the basis of assessment)

Skills, technical skills, soft skills, work experience and dates, job titles, employers, industries, education, certifications, languages, professional achievements, city and country.

## 4. Detection engine

Detection combines six complementary techniques; no single technique is sufficient across international CV formats.

| # | Technique | Catches | Notes |
|---|---|---|---|
| 1 | Pattern / regex | Emails, phones, URLs, postal codes, structured ID formats | Must be multi-country: `+84 912 345 678`, `+65 8123 4567`, national ID formats per market |
| 2 | Named Entity Recognition | Person names, organizations, locations | Must handle Vietnamese and English name structures, including diacritics and reversed ordering |
| 3 | Label/keyword rules | "Date of Birth:", "Ngày sinh:", "Passport No:", "CMND/CCCD:", "Marital status:" | Bilingual label dictionary, extensible per organization |
| 4 | Document layout analysis | Header/footer identity blocks, photo regions, signature blocks, contact sidebars | Required for PDF and scanned CVs where labels are absent |
| 5 | AI-assisted entity detection | Unlabelled or unusual constructions the above miss | Runs on the **local/self-hosted** detection layer or on content already treated as sensitive — it is part of the protection boundary, not an external disclosure |
| 6 | Organization custom rules | Employer-specific identifiers, client codes, internal reference numbers | Configurable per organization |

Detection rules:

| # | Rule |
|---|---|
| D-1 | Detection runs on **extracted text and document layout**, including headers, footers, tables, text boxes, embedded images, and document metadata (author, title, comments) |
| D-2 | Document metadata is stripped unconditionally — it routinely carries the candidate's real name |
| D-3 | Each detection records `{category, confidence, span}` internally for the redaction step; spans and values are discarded once redaction completes |
| D-4 | Detection confidence below the configured threshold is treated as a **positive** detection (fail-safe), not a negative |
| D-5 | The detection rule set is versioned; `privacy_processing_record.policy_version` records the version applied |

## 5. Redaction methods

| Type | Method | Applied to | Result |
|---|---|---|---|
| 1 | **Text redaction** | Emails, phones | `john.smith@example.com` → `[EMAIL REDACTED]` |
| 2 | **Visual masking** | PDF/image regions | Region overwritten in the derived artifact — the underlying text layer must also be removed, not merely covered |
| 3 | **Field replacement** | Identifiers | `+84 912 345 678` → `[PHONE REDACTED]` |
| 4 | **Generalization** | Location | `123 Nguyen Hue Street, District 1, Ho Chi Minh City` → `Ho Chi Minh City, Vietnam` |
| 5 | **Pseudonymization** | Person name | `John Smith` → `CAND-000412` |
| 6 | **Removal** | Photos, signatures, emergency contacts, family details | Element removed; a placeholder marker may remain (`[PHOTO REMOVED]`) |
| 7 | **Derivation** | DOB | DOB removed; `total_experience_years: 8` retained |

`SPEC-PRIV-003` — A visual mask must render the original information **unrecoverable** in the derived artifact. Drawing a black rectangle over a PDF text layer is not redaction and is explicitly prohibited.

`SPEC-PRIV-004` — Generalization is permitted only where the generalized value remains useful for scoring (location is the standard case). It must never be used as a substitute for removal on categories 5, 7, or 8.

## 6. The Privacy Gate

The gate is a hard control between anonymization and AI processing.

### 6.1 Contract

| Aspect | Definition |
|---|---|
| Input | The candidate's `ai_cv` draft plus the `privacy_processing_record` |
| Pass condition | Zero residual findings in any `blocking_category`, **and** every configured rule reports successful application, **and** the pseudonymous ID is present with no name-shaped entity remaining |
| Output on pass | A short-lived, single-use `approval_token` bound to `{candidate_id, ai_cv.content_hash, policy_version}` |
| Output on fail | `gate_result = blocked` with category-level reasons and counts — never values |
| Enforcement | The Claude Connector rejects any request without a valid, unexpired token whose `content_hash` matches the payload |

### 6.2 Rules

| # | Rule |
|---|---|
| G-1 | The gate is server-side and non-bypassable in every environment that processes real candidate data (`SPEC-ARCH-002`) |
| G-2 | A token is bound to exact content: modifying the `ai_cv` after approval invalidates it |
| G-3 | Tokens are single-use and expire (default 15 minutes); a retry after expiry re-runs the gate |
| G-4 | A blocked candidate stops at `privacy_blocked` and remains visible with its reason; the batch continues |
| G-5 | The user-facing block message names categories only: "AI processing blocked — unredacted sensitive information detected (categories: government ID, contact)" |
| G-6 | Gate outcomes are recorded on every candidate, pass or fail |

### 6.3 Blocking vs. non-blocking categories

| Severity | Categories | Gate behavior |
|---|---|---|
| **Blocking** (default) | Government & financial IDs, protected attributes, photographs, contact details, exact address, DOB | Residual presence blocks AI processing |
| **Warning** | Reference details, family information, social URLs | Residual presence is recorded and surfaced; processing may proceed if organization policy allows |

Categories 5, 7, and 8 cannot be moved out of the blocking set by configuration.

## 7. AI response validation (second privacy layer)

Even with a clean input, model output is re-scanned before storage or display.

| # | Rule |
|---|---|
| R-1 | Every response is scanned for email, phone, URL, ID-shaped strings, and person-name entities |
| R-2 | Detected PII is redacted from the stored response and the event is recorded as `pii_detected_redacted` |
| R-3 | A detection here is a **privacy incident signal**: it indicates either a detection gap upstream or model behaviour worth reviewing; it raises an alert, not just a log line |
| R-4 | Repeated detections for the same rule set trigger a detection-rule review |

## 8. Pseudonymization and re-identification

| Aspect | Rule |
|---|---|
| Identifier | Every candidate receives a stable, non-guessable `candidate_id` (e.g. `CAND-000412`) with no embedded personal data (no initials, no birth year) |
| Mapping | The `candidate_id ↔ candidate_identity` mapping is stored separately with restricted access and its own encryption key |
| AI layer | Claude only ever evaluates `CAND-000412`, never a name — this also reduces name-based bias in assessment |
| Re-identification | Results are re-associated at display time, per requesting user |
| Permission | A user with `can_view_candidate_identity` sees the name and permitted contact fields; a user without it sees `CAND-000412` and the same score, band, and explanation |
| Audit | Every identity view and every original-CV download is written to the audit log with actor, subject, and time |
| Exports | Export content is filtered by the requesting role, not by post-processing of a full-identity document |

**Example — same result, two viewers:**

| Authorized viewer | Unauthorized viewer |
|---|---|
| John Smith — 91/100 — Strong Match | CAND-000412 — 91/100 — Strong Match |

## 9. Privacy preview

Before analysis, the user may preview exactly what will be sent to the AI provider.

| # | Requirement |
|---|---|
| PV-1 | A side-by-side view shows original values (subject to the viewer's permission) against the anonymized `AI_CV` |
| PV-2 | The preview is generated from the actual `ai_cv` that will be transmitted — never a mock-up or approximation |
| PV-3 | A user without identity permission sees only the anonymized side |
| PV-4 | Viewing the preview is audited when it exposes identity fields |

```text
Original CV                    AI Processing CV
John Smith                     CAND-000412
john@example.com                 [EMAIL REDACTED]
+84 912 xxx xxx                [PHONE REDACTED]
123 Nguyen Hue St, D1          Ho Chi Minh City, Vietnam
linkedin.com/in/johnsmith      [REDACTED]
[photo]                        [PHOTO REMOVED]
SAP Consultant                 SAP Consultant
8 years experience             8 years experience
SAP EAM, S/4HANA               SAP EAM, S/4HANA
```

## 10. Privacy processing report

Stored per candidate, and viewable by the recruiter:

```text
Privacy Processing Report
Candidate ID:      CAND-000412
Policy version:    7
PII detected:      email(1), phone(2), exact address(1),
                   social URL(2), photograph(1), date of birth(1)
Actions applied:   redact, redact, generalize, redact, remove, redact
PII removed:       8
Residual findings: 0
Gate result:       APPROVED
Processed at:      2026-09-08T03:12:44Z
```

`SPEC-PRIV-005` — The report stores **categories and counts only**. The actual email, phone, ID number, or address values are never written to the report, the audit log, application logs, error logs, traces, metrics labels, or notifications.

## 11. Separation of privacy rules and scoring rules

Privacy protection and scoring are independent subsystems with no shared configuration.

```text
Privacy rule:   email → REDACT
Scoring rule:   email → NOT A SCORING INPUT (cannot be configured as one)
```

| # | Rule |
|---|---|
| SEP-1 | The platform must never award or deduct points based on the existence, format, completeness, or quality of personal contact information |
| SEP-2 | Photo, gender, age, marital status, religion, ethnicity, health, and comparable attributes have no scoring pathway — the configuration schema cannot express them as criteria ([03](03-scoring-and-weighting-engine-spec.md) §11) |
| SEP-3 | Removing PII must not itself reduce a score: a redacted CV and its original must produce the same score for the same professional content (regression test) |

## 12. Data leakage prevention

PII must not escape through any secondary channel:

| Channel | Control |
|---|---|
| AI prompts | Privacy Gate (§6) |
| AI responses | Response validator (§7) |
| Application logs | Structured logging with a PII-forbidden field policy; automated log scanning in CI and in production sampling |
| Error messages & stack traces | Exception payloads are scrubbed; candidate content never enters an exception message |
| Traces & metrics | `candidate_id` only; no free-text labels derived from document content |
| Analytics | Aggregates only; no identity fields in the analytics store ([08](08-analytics-and-reporting-spec.md)) |
| Exports | Role-filtered generation (§8) |
| Notifications | Counts and IDs only |
| Browser console / client state | The client never receives fields the role cannot view |

**Prohibited:** `Failed to process CV for john.smith@example.com`
**Required:** `Failed to process CV for CAND-000412 (stage: ocr_extraction)`

## 13. Non-functional requirements for the privacy layer

| # | Requirement |
|---|---|
| NF-1 | Anonymization must not become the batch bottleneck: it runs in parallel with the same concurrency profile as parsing |
| NF-2 | Detection must support English and Vietnamese content, including mixed-language CVs, and be extensible to further markets without a code change to the engine core |
| NF-3 | Original files and identity records are encrypted at rest with a separate key from operational data; keys are rotatable |
| NF-4 | A candidate's original file, identity record, and derived views are all reachable from a single erasure operation ([02](02-data-model-spec.md) §10) |
| NF-5 | Non-production environments must never contain real candidate data |

## 14. Acceptance criteria

| ID | Given | When | Then |
|---|---|---|---|
| AC-PII-001 | A CV contains an email address | The CV is processed | The email is absent from the AI payload |
| AC-PII-002 | A CV contains a phone number | The CV is processed | The number is redacted before any AI call |
| AC-PII-003 | A CV contains an exact residential address and location matters to the JD | The CV is processed | Only city/country level is retained |
| AC-PII-004 | A CV contains LinkedIn/Facebook/Instagram URLs | The CV is processed | The URLs are removed or replaced with `[REDACTED]` |
| AC-PII-005 | A CV contains a photograph | The CV is analyzed | The photograph is not transmitted to the AI provider under any configuration |
| AC-PII-006 | A CV contains a passport or national ID number | The CV is processed | The identifier is removed before AI processing and is not configurable to be sent |
| AC-PII-007 | Claude returns an analysis | The response is received | It is scanned for PII before being stored or displayed |
| AC-PII-008 | Candidate A is uploaded | Claude evaluates the candidate | Claude receives `CAND-xxxxxx`, not the candidate's name |
| AC-PII-009 | Two candidates have identical job-related qualifications and different personal characteristics | They are scored | Their scores are identical |
| AC-PII-010 | PII has been detected and removed | Processing completes | The event is recorded with categories and counts, and no original values appear in any log |
| AC-PII-011 | Residual blocking PII remains after anonymization | The Privacy Gate evaluates the candidate | AI processing is blocked, the candidate is marked `privacy_blocked`, and the batch continues |
| AC-PII-012 | A user without identity permission opens a scored candidate | The candidate is displayed | They see `CAND-xxxxxx` with the full score, band, breakdown, and explanation, and no identity fields |
| AC-PII-013 | An authorized user views a candidate's real identity | The view occurs | An audit entry records actor, subject, and timestamp |
