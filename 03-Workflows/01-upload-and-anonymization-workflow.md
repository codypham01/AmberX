# Workflow 1 — Upload & Anonymization

**Goal:** Get a JD and a set of CVs into the platform, and produce for each candidate an anonymized profile that is safe to send to Claude — while guaranteeing that identity data never reaches the AI provider, never leaks into logs or exports, and never travels to any social or external network.

**Claude involvement: none.** No AI call is made anywhere in this workflow. Everything here is deterministic platform code. This is deliberate: the privacy boundary must not depend on a model's behavior.

**Spec references:** [06 Privacy engine](../02-BA-Specification/06-privacy-anonymization-engine-spec.md) · [09 S-03/S-06/S-07](../02-BA-Specification/09-ux-ui-and-screen-spec.md) · [11 Error handling](../02-BA-Specification/11-error-handling-and-edge-cases-spec.md)

---

## 1. Overview

```mermaid
flowchart TD
    A["👤 Create requisition"] --> B["👤 Upload 1 JD (file or paste)"]
    B --> C["⚙️ Parse JD, extract attributes"]
    C --> D["👤 Confirm criteria & weights"]
    D --> E["👤 Add CVs<br/>single · mass · folder · archive"]
    E --> F["⚙️ Validate files, build manifest"]
    F --> G["👤 Review manifest, confirm upload"]
    G --> H["⚙️ Store originals (immutable, encrypted)"]
    H --> I["⚙️ Extract text (+ OCR if scanned)"]
    I --> J["🔒 Detect PII (6 techniques)"]
    J --> K["🔒 Anonymize: redact · mask · generalize · pseudonymize"]
    K --> L{"⛔ PRIVACY GATE<br/>residual blocking PII = 0?"}
    L -->|no| M["Candidate = privacy_blocked<br/>reason recorded · batch continues"]
    L -->|yes| N["AI_CV + single-use approval token"]
    N --> O["👤 Optional: Privacy Preview"]
    O --> P["✅ Ready for Workflow 2"]
    M --> Q["👤 Review blocked list<br/>fix source or exclude"]
    Q -.↩️.-> J
```

---

## 2. Preconditions

| # | Condition |
|---|---|
| P-1 | The user is authenticated and authorized to create requisitions |
| P-2 | The organization's privacy policy version is active and its blocking categories are configured |
| P-3 | The organization has a lawful basis to process candidate CVs (controller responsibility) |
| P-4 | Storage encryption keys are available; identity data uses a separate key |

---

## 3. Stage A — Job Description (one per requisition)

| Step | Actor | Action | Output / Guard |
|---|---|---|---|
| A1 | 👤 | Create a requisition: title, department, function, industry, location, seniority | `requisition` in `draft` |
| A2 | 👤 | Provide the JD — **one** file (PDF/DOC/DOCX/TXT/XLSX) **or** pasted text | If several files are selected, the platform asks which one is the JD; it never guesses |
| A3 | ⚙️ | Validate file type, size, and integrity | Unsupported or corrupt → specific error, nothing stored |
| A4 | ⚙️ | Store the original immutably; extract text | `jd_document` v1 |
| A5 | ⚙️ | Extract JD attributes: title, skills, experience, education, certifications, languages, location, seniority, salary range, mandatory and preferred requirements | Each field carries an extraction confidence |
| A6 | ⚙️ | Propose criteria and a starting weight distribution | Proposal only — nothing is applied yet |
| A7 | 👤 | Review, edit, add, remove, and classify criteria (mandatory / preferred / optional) | Low-confidence fields are highlighted for attention |
| A8 | 👤 | Set weights | ⛔ Cannot proceed until weights total exactly 100% |
| A9 | 👤 | Set mandatory rules and their failure action: hard reject · score penalty · warning only | Defaults to warning where unset |
| A10 | ⚙️ | Freeze the configuration | `criteria_version = 1`; requisition becomes `active` |

**The JD is supplied once.** Every CV added to this requisition — today or in three weeks — is analyzed against this stored configuration. The user never re-uploads the JD per candidate.

**Note on the JD itself:** a JD is a company document, not personal data, so it is not anonymized. If a JD contains a hiring manager's name or contact details, those are redacted before the JD is sent to Claude, using the same detection engine.

---

## 4. Stage B — CVs (many per JD)

### 4.1 Choosing an upload mode

| Step | Actor | Action |
|---|---|---|
| B1 | 👤 | Open CV upload on the active requisition and choose a mode: |

| Mode | How | Use when |
|---|---|---|
| **Single** | Pick or drop one file | One candidate arrived by email |
| **Mass** | Select many files at once | A set of applicants gathered from an inbox |
| **Folder** | Directory picker, or drop a folder | A local folder per role or client |
| **Archive** | Upload a `.zip` | A client sent a zipped applicant pack |

All modes are available at any time, including after candidates are already scored. Newly added CVs are analyzed against the requisition's current configuration and join the existing ranked list.

### 4.2 Intake and the manifest

| Step | Actor | Action | Output / Guard |
|---|---|---|---|
| B2 | ⚙️ | Enumerate the selection. For folders, traverse subfolders recursively to the configured depth. For archives, inspect entries without expanding to disk yet | Depth exceeded → reported as skipped, never silently dropped |
| B3 | ⚙️ | Filter: keep supported CV formats; skip `.DS_Store`, `Thumbs.db`, `desktop.ini`, Office lock files (`~$…`), hidden files, zero-byte files | Junk files must never surface as "corrupt CV" errors |
| B4 | ⚙️ | Deduplicate by checksum within the selection, and against CVs already in this requisition | `CV_final.pdf` and `CV_final(1).pdf` → one candidate |
| B5 | ⚙️ | Check caps **before any transfer**: files per intake, total size, single-file size | Over cap → offer to split into batches, never a hard failure |
| B6 | ⚙️ | Present the **manifest** | *"312 files found · 287 CVs queued · 25 skipped (18 unsupported, 5 lock files, 2 empty)"*, skipped list expandable |
| B7 | 👤 | Review the manifest and confirm | ⛔ Nothing uploads until the user confirms. Silent skipping is prohibited |
| B8 | ⚙️ | Transfer files in chunks with per-file progress | Connection dropped → resumes from the last completed chunk |
| B9 | ⚙️ | Scan each file for malicious content; store originals immutably and encrypted | Infected or unreadable → rejected individually; the rest proceed |

**Output of Stage B:** one `raw_candidate` per accepted file, an `analysis_batch` recording the intake mode and skip reasons, and the original files safely stored. Nothing has been analyzed yet, and nothing has left the platform.

---

## 5. Stage C — Parsing 🔒

| Step | Actor | Action | Output / Guard |
|---|---|---|---|
| C1 | ⚙️ | Extract text and layout; run OCR for scanned or image-based CVs | OCR failure on part of a page → those fields flagged, not filled with garbled text |
| C2 | ⚙️ | Strip document metadata (author, title, comments) | Metadata routinely carries the candidate's real name — removed unconditionally |
| C3 | ⚙️ | Produce a structured record: personal info, summary, experience, titles, companies, industries, skills, education, certifications, languages, location, career history | Each field carries a parse confidence |
| C4 | ⚙️ | Flag fields below the confidence threshold | Status `needs_review` — never a confident guess |
| C5 | 👤 | *(If flagged)* Confirm or correct the flagged fields | The user sees the original CV alongside |
| C6 | ⚙️ | Check for an existing candidate match (same person, earlier upload) | Likely duplicate → user chooses merge or keep separate |

---

## 6. Stage D — PII detection 🔒

| Step | Actor | Action |
|---|---|---|
| D1 | ⚙️ | Run six detection techniques over text, layout, headers, footers, tables, text boxes, and embedded images |

| # | Technique | Catches |
|---|---|---|
| 1 | Pattern / regex | Emails, phones, URLs, postal codes, structured ID formats — multi-country |
| 2 | Named-entity recognition | Person names, organizations, locations — English and Vietnamese name structures |
| 3 | Label / keyword rules | "Date of Birth:", "Ngày sinh:", "Passport No:", "CMND/CCCD:", "Marital status:" |
| 4 | Layout analysis | Header/footer identity blocks, photo regions, signature blocks, contact sidebars |
| 5 | AI-assisted entity detection | Unlabelled or unusual constructions — runs **inside** the protection boundary, never as an external disclosure |
| 6 | Organization custom rules | Employer-specific identifiers, client codes |

| Step | Actor | Action | Guard |
|---|---|---|---|
| D2 | ⚙️ | Classify every detection by category and confidence | Below-threshold confidence is treated as a **positive** detection — fail-safe |
| D3 | ⚙️ | Record categories and counts | 🔒 Counts only. Detected values are never written to any record or log |

---

## 7. Stage E — Anonymization 🔒

| Step | Actor | Action | Result |
|---|---|---|---|
| E1 | ⚙️ | Replace the name with a pseudonymous ID | `John Smith` → `CAND-000412` |
| E2 | ⚙️ | Redact contact details | `john.smith@example.com` → `[EMAIL REDACTED]` |
| E3 | ⚙️ | Generalize location | `123 Nguyen Hue St, District 1, HCMC` → `Ho Chi Minh City, Vietnam` |
| E4 | ⚙️ | Redact social and profile URLs | LinkedIn, Facebook, Instagram, X, TikTok, GitHub, portfolios → `[REDACTED]` |
| E5 | ⚙️ | Remove government and financial IDs | Passport, national ID, tax ID, bank details → removed, **not configurable** |
| E6 | ⚙️ | Remove the photograph | `[PHOTO REMOVED]` — never transmitted under any setting |
| E7 | ⚙️ | Redact DOB and age, retain derived duration | DOB gone; `total_experience_years: 8` kept |
| E8 | ⚙️ | Redact protected attributes | Gender, marital status, religion, ethnicity, health → removed and excluded from scoring |
| E9 | ⚙️ | Remove emergency contacts, family details, and referee contacts | May retain "References available: yes" |
| E10 | ⚙️ | Assemble the `AI_CV` | Skills, experience, career history, education, certifications, languages, city/country |

**Visual masking note:** for PDF and image CVs, masking must make the original unrecoverable in the derived artifact. Drawing a black box over a live text layer is not redaction and is explicitly prohibited.

---

## 8. Stage F — The Privacy Gate ⛔🔒

This is the hard boundary. It is server-side, active in every environment that handles real data, and cannot be disabled by any flag, setting, or API parameter.

| Step | Actor | Action | Outcome |
|---|---|---|---|
| F1 | ⚙️ | Re-scan the finished `AI_CV` for residual PII | Independent of the earlier pass |
| F2 | ⚙️ | Evaluate the pass condition | Zero residual findings in any blocking category **and** every configured rule applied **and** no name-shaped entity remaining |
| F3a | ⚙️ | **Pass** → issue a single-use approval token bound to `{candidate_id, content_hash, policy_version}`, expiring in ~15 minutes | Candidate is eligible for Workflow 2 |
| F3b | ⚙️ | **Fail** → mark `privacy_blocked` with category-level reasons | ⛔ No AI call is possible. The batch continues with other candidates |
| F4 | ⚙️ | Write the privacy processing record | Categories, counts, actions, gate result — never values |

**Blocking categories:** government and financial IDs, protected attributes, photographs, contact details, exact address, date of birth. Government IDs, photographs, and protected attributes can never be moved out of this set.

**Enforcement:** the Claude Connector rejects any request lacking a valid, unexpired token whose content hash matches the payload. Editing the `AI_CV` after approval invalidates the token.

### If a candidate is blocked

| Step | Actor | Action |
|---|---|---|
| F5 | 👤 | Open the blocked list and read the category-level reason ("unredacted government ID detected") |
| F6 | 👤 | Choose: exclude the candidate, correct the source document and re-upload, or review detection rules in Privacy Configuration |
| F7 | ⚙️ | ↩️ On re-run, the full detection → anonymization → gate sequence repeats from the original file |

---

## 9. Stage G — Privacy preview (optional but recommended)

| Step | Actor | Action |
|---|---|---|
| G1 | 👤 | Open the Privacy Preview for any candidate |
| G2 | ⚙️ | Show side by side: the original (only if the user's role permits) and the exact `AI_CV` that will be transmitted |
| G3 | ⚙️ | Show the privacy processing report: categories detected, counts, actions applied, gate result |
| G4 | 👤 | Confirm, or note a rule gap to fix in Privacy Configuration (single-user: the operator is the administrator) |

```text
Original CV                    →   AI Processing CV
John Smith                         CAND-000412
john@example.com                     [EMAIL REDACTED]
+84 912 xxx xxx                    [PHONE REDACTED]
123 Nguyen Hue St, D1              Ho Chi Minh City, Vietnam
linkedin.com/in/johnsmith          [REDACTED]
[photo]                            [PHOTO REMOVED]
SAP Consultant                     SAP Consultant
8 years experience                 8 years experience
SAP EAM, S/4HANA                   SAP EAM, S/4HANA
```

The preview is generated from the actual payload — never a mock-up. A user without identity permission sees only the right-hand column.

---

## 10. Leak prevention — every channel 🔒

The user's requirement is that sensitive data is not saved or leaked "on AI and social network". That splits into distinct controls:

### 10.1 Toward the AI provider

| Control | Behavior |
|---|---|
| What is sent | Only the `AI_CV` — pseudonymous, minimized, gate-approved |
| What is never sent | Names, contacts, addresses, social URLs, photographs, DOB, government IDs, financial data, protected attributes, and **the original file itself** |
| Transport | TLS; only the Claude Connector has network egress to the provider — every other component is denied it at the network layer |
| Retention with the provider | The organization's data-processing terms (retention window, training use, processing region) must be recorded and reviewed before go-live |
| Response side | Every AI response is re-scanned for PII before being stored or displayed; a detection is redacted and raised as a privacy incident |

### 10.2 Toward social networks and the open internet

| Control | Behavior |
|---|---|
| No outbound profile lookup | The platform performs **no** external candidate research, social lookup, or web crawling. It scores only what the recruiter supplied |
| No posting | The platform never posts, messages, or publishes anything to any external platform |
| Social URLs redacted | A candidate's LinkedIn, Facebook, Instagram, X, TikTok, GitHub, and portfolio links are removed from the AI payload |
| No third-party embeds | Application pages do not load third-party trackers, analytics, or social widgets that could observe candidate content |
| Egress restriction | Outbound network access is limited to declared destinations; a component with no reason to reach the internet cannot |

### 10.3 Internally

| Channel | Control |
|---|---|
| Application, error, and debug logs | PII-forbidden field policy plus automated log scanning. Required: `Failed to process CAND-000412 (stage: ocr_extraction)`. Prohibited: `Failed to process john.smith@example.com` |
| Traces and metrics | `candidate_id` only; no labels derived from document content |
| Notifications and email | Counts and IDs only — never candidate content |
| Exports | Generated according to the requesting role, never generated in full and filtered afterwards; identity-bearing exports are watermarked with the recipient and timestamp |
| Analytics store | Contains no identity data at all |
| Browser/client | The client never receives fields the user's role cannot view |
| Non-production environments | Never contain real candidate data |

### 10.4 At rest

| Control | Behavior |
|---|---|
| Separation | Identity data lives in its own store, under its own encryption key, apart from professional data |
| Access | Viewing an identity or downloading an original CV is a permissioned action, audited every time |
| Retention | Configurable per organization, with automatic purge or anonymization on expiry |
| Erasure | One operation removes or irreversibly anonymizes the candidate across every store, preserving only value-free audit evidence |

---

## 11. Exception handling

| Situation | What happens | What the user does |
|---|---|---|
| Unsupported file type | Rejected with the supported list named | Convert or skip |
| Password-protected PDF | Rejected — protection is never bypassed | Remove protection, re-upload |
| Scanned CV, OCR partly fails | Affected fields flagged for review | Confirm fields against the original |
| Nested or password-protected ZIP | Rejected with a specific message | Unpack one level and re-upload |
| Archive exceeds expansion limits | Rejected before expansion; logged as a security event | Split the archive |
| Intake exceeds file or size caps | Blocked before transfer, with a split offered | Accept the split |
| Detection engine unavailable | ⛔ AI processing halts for affected candidates. It **never** falls back to sending unredacted content | Wait for the engine to recover; queued candidates resume |
| Residual blocking PII | Candidate → `privacy_blocked`; batch continues | Exclude, fix the source, or escalate |
| Anonymization strips so much the profile is thin | Candidate is still scored; low coverage and confidence communicate this | Review the original CV directly |
| Approval token expired mid-flight | Gate re-runs before any transmission | Nothing — automatic |

---

## 12. Exit criteria

Workflow 1 is complete for a candidate when **all** of the following hold:

| # | Condition |
|---|---|
| X-1 | The original file is stored immutably and encrypted |
| X-2 | A structured professional profile exists, with any low-confidence fields reviewed |
| X-3 | Identity data is stored separately under restricted access |
| X-4 | An `AI_CV` exists containing no blocking-category PII |
| X-5 | The Privacy Gate returned `approved` with a valid token |
| X-6 | A privacy processing record exists with categories, counts, and outcome — and no values |
| X-7 | The candidate appears in the requisition list with state `queued` for analysis |

Candidates that end in `privacy_blocked`, `parse_failed`, or `needs_review` are **visible with their reason**, never silently dropped.

➡️ Continue to [Workflow 2 — CV Analysis](02-cv-analysis-workflow.md).
