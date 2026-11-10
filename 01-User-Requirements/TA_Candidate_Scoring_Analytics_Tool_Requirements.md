# TA Candidate Scoring & Analytics Tool

## Detailed Product & Functional Requirements

**Document Type:** Product Requirements / Functional Requirements  
**Product:** Talent Acquisition Scoring & Analytics Tool  
**Primary AI Integration:** Claude via package/API integration  
**Target Users:** Recruiter, Talent Acquisition, Headhunter, HR, TA Management

---

# 1. Product Overview

## 1.1 Purpose

The **TA Candidate Scoring & Analytics Tool** is an AI-assisted recruitment platform that enables Talent Acquisition teams to upload **Job Descriptions (JD)** and **Candidate CVs**, automatically analyze candidate-job compatibility, generate standardized candidate scores, and provide actionable recruitment analytics.

The platform is designed to support two major use cases:

1. **Candidate Screening & Analysis**
   - Upload JD and one or multiple CVs.
   - Analyze candidate suitability against predefined scoring criteria.
   - Rank candidates based on calculated scores.
   - Generate AI-powered candidate summaries and recommendations.

2. **TA Performance & Recruitment Analytics**
   - Analyze historical recruitment activities.
   - Identify recruitment specialization by job/industry/function.
   - Identify regions with the highest onboarding/hiring success rate.
   - Analyze candidate quality, conversion, and hiring trends.
   - Support monthly, annual, and personal performance reviews.

The AI analysis capability will be provided through a package that can connect to **Claude**.

---

# 2. Target Users

| User | Primary Purpose |
|---|---|
| **Recruiter** | Screen and rank candidates against JDs |
| **Talent Acquisition** | Analyze candidate pools and recruitment performance |
| **Headhunter** | Quickly identify high-fit candidates across multiple positions |
| **HR** | Review recruitment effectiveness and workforce hiring trends |
| **TA Manager / Head of TA** | Review team and organizational recruitment analytics |

---

# 3. Problem Statement

Current recruitment screening processes may rely heavily on manual CV review and subjective recruiter judgment.

This can result in:

- High time consumption when reviewing large CV volumes.
- Inconsistent candidate evaluation between recruiters.
- Difficulty comparing candidates objectively.
- Lack of standardized scoring criteria.
- Difficulty identifying why a candidate received a particular score.
- Limited historical data for recruiter performance analysis.
- Difficulty determining which recruiters specialize in particular job categories.
- Difficulty identifying which regions produce the highest onboarding rate.
- Limited visibility into recruitment trends across months and years.

The proposed platform addresses these problems by combining **AI-assisted CV analysis, configurable scoring rules, candidate ranking, and recruitment analytics**.

---

# 4. Product Scope

## 4.1 In Scope

### Candidate Analysis

- JD upload (one JD per analysis: single file or pasted text).
- CV upload against that JD: single, mass (multi-file), folder, and ZIP archive.
- CV parsing.
- JD parsing.
- Candidate-to-JD matching.
- Configurable scoring metrics.
- Candidate score calculation.
- Candidate ranking.
- AI-generated candidate summary.
- Strength/weakness analysis.
- Missing requirement identification.
- Recommendation generation.
- Candidate comparison.

### Recruitment Analytics

- Candidate pipeline analytics.
- Interview analytics.
- Offer analytics.
- Onboarding/hiring analytics.
- Recruiter performance analytics.
- Job specialization analytics.
- Regional hiring analytics.
- Monthly review.
- Annual review.
- Personal performance review.

### AI Integration

- Claude package/API integration.
- Prompt/template management.
- AI analysis request.
- AI response processing.
- Structured scoring output.
- AI-generated explanations.

---

# 5. High-Level User Flow

```text
                    +------------------+
                    |       User       |
                    | Recruiter / TA   |
                    +--------+---------+
                             |
                             v
                    +------------------+
                    | Upload JD        |
                    +--------+---------+
                             |
                             v
                    +------------------+
                    | Upload CV(s)     |
                    +--------+---------+
                             |
                             v
                    +------------------+
                    | Parse JD & CV    |
                    +--------+---------+
                             |
                             v
                    +------------------+
                    | Apply Scoring    |
                    | Configuration    |
                    +--------+---------+
                             |
                             v
                    +------------------+
                    | Claude AI        |
                    | Analysis         |
                    +--------+---------+
                             |
                             v
              +-----------------------------+
              | Candidate Score & Analysis  |
              +-------------+---------------+
                            |
              +-------------+-------------+
              |             |             |
              v             v             v
        Score & Rank    Summary      Recommendation
              |             |             |
              +-------------+-------------+
                            |
                            v
                    +------------------+
                    | Dashboard /      |
                    | Analytics        |
                    +------------------+
```

---

# 6. Functional Requirements

## FR-001 — JD Upload

The system shall allow users to upload a Job Description.

**One Job Description per analysis.** A JD is uploaded as a **single file**, or entered as text. It is supplied once and then reused for every CV analyzed against it — the user shall never be required to re-supply the JD per candidate.

### Supported input

Potential supported formats:

- PDF
- DOC
- DOCX
- TXT
- XLSX
- Manual text input

### Upload rules

| # | Rule |
|---|---|
| FR-001.1 | The system shall accept exactly one JD file per analysis/requisition. |
| FR-001.2 | If the user selects more than one file for the JD, the system shall ask which file is the Job Description rather than silently choosing one. |
| FR-001.3 | The user shall be able to paste JD text directly instead of uploading a file. |
| FR-001.4 | The user shall be able to replace the JD later; the system shall retain the previous version and ask whether scoring criteria should be re-derived or kept. |

### System behavior

After upload, the system shall:

1. Validate the file.
2. Extract text.
3. Identify relevant JD information.
4. Structure the JD into analyzable attributes.

### JD attributes

The system should attempt to identify:

- Job title
- Department
- Job function
- Industry
- Location
- Required experience
- Required education
- Required skills
- Technical skills
- Soft skills
- Certifications
- Language requirements
- Seniority
- Employment type
- Salary range, if available
- Mandatory requirements
- Preferred requirements

---

# 7. FR-002 — CV Upload

The system shall allow users to upload one or multiple candidate CVs **against a single Job Description**.

The relationship is one-to-many: **one JD, many CVs.**

```text
JD (uploaded once):
Senior SAP Consultant

CVs (uploaded in any quantity, at any time):
Candidate_A.pdf
Candidate_B.pdf
Candidate_C.pdf
Candidate_D.pdf
Candidate_E.pdf
```

### Upload modes

The system shall support all of the following ways of adding CVs to a JD:

| Mode | Description | Typical use |
|---|---|---|
| **Single upload** | One CV file at a time | A candidate received individually by email |
| **Mass upload** | Many files selected at once | A set of applicants gathered from an inbox |
| **Folder upload** | An entire folder, including its subfolders | A local folder kept per role or per client |
| **Archive upload** | A `.zip` package of CVs | A client or partner sent a zipped applicant pack |

### Upload rules

| # | Rule |
|---|---|
| FR-002.1 | All upload modes shall be available at any time during a requisition, including after candidates have already been scored. Newly added CVs shall be scored against the current scoring configuration and join the existing ranked list. |
| FR-002.2 | Folder upload shall include subfolders, traversed recursively up to a configured depth. |
| FR-002.3 | The system shall automatically ignore non-CV files — system and temporary files such as `.DS_Store`, `Thumbs.db`, and Office lock files (`~$...`), hidden files, and empty files. |
| FR-002.4 | Before uploading begins, the system shall display a summary of what it found — for example: *"312 files found · 287 CVs queued · 25 skipped (18 unsupported format, 5 lock files, 2 empty)"* — with the skipped items viewable. Files shall never be skipped silently. |
| FR-002.5 | The system shall enforce limits on the number of files and total size per upload, and shall check them **before** transfer starts, offering to split a large upload into multiple batches rather than failing it. |
| FR-002.6 | The system shall detect duplicate files within one upload and process them only once. |
| FR-002.7 | ZIP archives shall be expanded and validated safely. Password-protected archives and archives containing other archives shall be rejected with a clear message. |
| FR-002.8 | Uploads shall show per-file progress and shall resume after an interrupted connection rather than restarting the whole transfer. |
| FR-002.9 | Invalid or unreadable files shall not stop the rest of the upload; they shall be reported individually with the reason. |
| FR-002.10 | The name of the uploaded folder or archive may be offered to the user as a suggested label, but shall never be written automatically into candidate data. |

### Processing

The system shall process each CV independently.

Each candidate shall receive a unique candidate record/reference.

A failure affecting one CV shall not affect the processing of the others.

---

# 8. FR-003 — CV Parsing

The system shall extract structured information from CVs.

### Candidate attributes

```text
Candidate
├── Personal Information
├── Professional Summary
├── Work Experience
├── Job Titles
├── Companies
├── Industries
├── Skills
├── Technical Skills
├── Education
├── Certifications
├── Languages
├── Location
├── Years of Experience
└── Career History
```

The system should distinguish between:

- Explicitly stated information.
- AI-inferred information.
- Missing information.

The system should **not treat missing information as automatically negative** unless the configured scoring rule explicitly requires it.

---

# 9. FR-004 — Scoring Configuration

Users shall be able to define or select predefined scoring metrics.

Example:

| Metric | Weight |
|---|---:|
| Relevant Experience | 30% |
| Technical Skills | 25% |
| Industry Experience | 15% |
| Education | 10% |
| Certification | 10% |
| Location | 5% |
| Soft Skills | 5% |
| **Total** | **100%** |

The total weight must equal **100%**.

---

# 10. FR-005 — Mandatory Requirements

The scoring configuration shall support mandatory criteria.

Example:

```text
Mandatory:
✓ 5+ years SAP experience
✓ SAP S/4HANA experience
✓ English proficiency
```

If a candidate does not meet a mandatory requirement, the system should flag the candidate.

Example:

> **Mandatory Requirement Failure**
>
> Candidate has 3 years of SAP experience.  
> Required: minimum 5 years.

The system should distinguish between:

- **Hard rejection**
- **Score penalty**
- **Warning only**

based on configuration.

---

# 11. FR-006 — Candidate Scoring

The system shall calculate an overall candidate score.

Example:

```text
Candidate: John Doe

Overall Score
━━━━━━━━━━━━━━━━━━
87 / 100
```

### Score classification

| Score | Classification |
|---:|---|
| 90–100 | Excellent Match |
| 80–89 | Strong Match |
| 70–79 | Good Match |
| 60–69 | Moderate Match |
| <60 | Low Match |

These thresholds shall be configurable.

---

# 12. FR-007 — Score Breakdown

The system shall provide detailed score decomposition.

Example:

```text
Overall Score: 87/100

Experience             28/30
Technical Skills       23/25
Industry Experience    13/15
Education               9/10
Certification           7/10
Location                4/5
Soft Skills             3/5
```

The recruiter should be able to understand **why the candidate received the score**.

---

# 13. FR-008 — AI Candidate Analysis

Claude shall analyze the relationship between the JD and candidate CV.

The AI analysis should identify:

### Strengths

```text
+ 7 years of SAP experience
+ Strong S/4HANA background
+ Relevant manufacturing experience
+ SAP certification
```

### Weaknesses

```text
- No evidence of SAP EAM implementation
- Limited experience with international projects
```

### Missing Requirements

```text
Missing / Unconfirmed:
• SAP EAM
• German language
```

### Recommendation

```text
Recommendation:
Proceed to interview.

Reason:
Candidate meets 87% of the weighted requirements and
satisfies all mandatory technical requirements.
```

---

# 14. FR-009 — Candidate Ranking

When multiple CVs are uploaded, the system shall automatically rank candidates.

Example:

| Rank | Candidate | Score | Status |
|---:|---|---:|---|
| 1 | Candidate A | 92 | Excellent |
| 2 | Candidate C | 88 | Strong |
| 3 | Candidate B | 81 | Strong |
| 4 | Candidate E | 73 | Good |
| 5 | Candidate D | 61 | Moderate |

The recruiter shall be able to sort by:

- Overall score
- Experience score
- Technical score
- Location
- Education
- Certification
- Mandatory requirement status

---

# 15. FR-010 — Candidate Comparison

Users shall be able to select multiple candidates and compare them side-by-side.

Example:

| Criteria | Candidate A | Candidate B | Candidate C |
|---|---:|---:|---:|
| Overall | 92 | 86 | 81 |
| Experience | 30/30 | 26/30 | 25/30 |
| Technical | 24/25 | 22/25 | 20/25 |
| Industry | 15/15 | 13/15 | 12/15 |
| Certification | 9/10 | 8/10 | 7/10 |

---

# 16. FR-011 — AI Summary Report

The system shall generate a summary report for a recruitment batch.

Example:

```text
Position: Senior SAP Consultant

Candidates Analyzed: 25

Excellent Match: 4
Strong Match: 8
Good Match: 7
Moderate Match: 4
Low Match: 2

Top Candidate:
Candidate A — 94/100

Common Strength:
• SAP S/4HANA
• Manufacturing
• International implementation

Common Gap:
• Limited SAP EAM experience
```

---

# 17. FR-012 — Recruitment Analytics

The system shall maintain historical recruitment data and provide analytics.

### Candidate funnel

```text
CV Received
     ↓
Screened
     ↓
Shortlisted
     ↓
Interviewed
     ↓
Offer
     ↓
Accepted
     ↓
Onboarded
```

Example:

```text
CVs Received       1,250
Screened             980
Shortlisted          320
Interviewed          145
Offers                52
Accepted              41
Onboarded             38
```

---

# 18. FR-013 — Recruiter Specialization Analytics

The system shall identify what types of jobs a TA/recruiter specializes in.

Example:

```text
Recruiter: John

Top Specializations

IT / Technology       46%
SAP                   28%
Engineering            14%
Finance                 8%
Other                   4%
```

The system should also analyze:

- Most frequently recruited positions.
- Most successful positions.
- Number of candidates processed.
- Interview conversion.
- Offer conversion.
- Onboarding conversion.

---

# 19. FR-014 — Regional Hiring Analytics

The system shall analyze hiring/onboarding performance by region.

Example:

```text
Onboarding Rate by Region

Singapore       42%
Vietnam         31%
Thailand        18%
Malaysia         9%
```

The system should support analysis by:

- Country
- City
- Region
- Recruitment market

Regional analytics have two distinct lenses, which must never be mixed in one figure: **where the jobs are** (requisition location — this section) and **where the candidates are** (candidate's generalized city/country — see FR-020).

---

# 20. FR-015 — Monthly Review

The system shall provide monthly recruitment reports.

Example:

```text
September 2026

CVs Processed:          450
Candidates Shortlisted:  86
Interviews:              42
Offers:                  15
Onboarded:               12

Onboarding Rate: 80%
```

The system should allow comparison against previous months.

```text
August      72%
September   80%
             ↑ +8%
```

---

# 21. FR-016 — Annual Review

The system shall generate annual recruitment analytics.

Example:

```text
2026 TA Performance

Total Candidates:        5,820
Interviews:              1,420
Offers:                    380
Onboarded:                 295

Overall Onboarding Rate: 77.6%
```

The system should identify:

- Best-performing months.
- Best-performing regions.
- Most successful job categories.
- Highest-performing recruiters.
- Average candidate score.
- Average time-to-hire.
- Offer acceptance rate.
- Onboarding rate.

---

# 22. FR-017 — Personal Review

Recruiters shall have access to their personal performance dashboard.

Example:

```text
My Recruitment Performance

Candidates Processed      820
Shortlisted               145
Interviews                 72
Offers                     21
Onboarded                  17

Top Specialization:
SAP / Technology

Best Region:
Vietnam

Onboarding Rate:
81%
```

---

# 23. FR-018 — Historical Trend Analysis

The system shall visualize recruitment performance over time.

Possible metrics:

- Candidates processed.
- Candidate quality.
- Shortlisting rate.
- Interview rate.
- Offer rate.
- Acceptance rate.
- Onboarding rate.
- Average candidate score.
- Time-to-hire.

---

# 24. FR-019 — Claude Integration

The platform shall be implemented as a package/service capable of connecting to Claude.

### High-level architecture

```text
+----------------------+
| TA Scoring Platform  |
+----------+-----------+
           |
           v
+----------------------+
| Document Parser      |
| JD / CV Extraction   |
+----------+-----------+
           |
           v
+----------------------+
| Scoring Engine       |
| Rules + Weight       |
+----------+-----------+
           |
           v
+----------------------+
| Claude Integration   |
| AI Analysis Package  |
+----------+-----------+
           |
           v
+----------------------+
| Structured AI Output |
+----------+-----------+
           |
           v
+----------------------+
| Dashboard / Report   |
+----------------------+
```

---

# 25. Claude AI Processing

The package should send structured information to Claude rather than simply asking Claude to "read this CV."

Example conceptual request:

```text
SYSTEM

You are a Talent Acquisition candidate evaluation engine.

Evaluate the candidate against the supplied Job Description.

Use ONLY information explicitly available in the CV
and JD unless the instruction allows reasonable inference.

Return the result using the required structured format.

JD
[Structured JD]

CANDIDATE
[Structured CV]

SCORING CONFIGURATION
[Metrics + weights]

MANDATORY REQUIREMENTS
[Requirements]
```

Claude should return structured data such as:

```json
{
  "overall_score": 87,
  "classification": "Strong Match",
  "mandatory_requirements": {
    "status": "passed"
  },
  "scores": {
    "experience": 28,
    "technical_skills": 23,
    "industry": 13,
    "education": 9,
    "certification": 7,
    "location": 4,
    "soft_skills": 3
  },
  "strengths": [],
  "weaknesses": [],
  "missing_requirements": [],
  "recommendation": "Proceed to interview"
}
```

The exact implementation format can be JSON/API schema rather than literal JSON embedded in the prompt.

---

# 26. Scoring Engine

The system should **not rely entirely on Claude to determine the final score**.

Recommended architecture:

```text
Claude
  |
  ├── Extract evidence
  ├── Identify matches
  ├── Identify gaps
  └── Provide assessment
          |
          v
Scoring Engine
          |
          ├── Apply configured weights
          ├── Apply mandatory rules
          ├── Calculate score
          └── Determine ranking
          |
          v
Final Candidate Score
```

This makes the scoring system more:

- Consistent
- Auditable
- Configurable
- Reproducible

---

# 27. Explainability Requirement

Every score should have supporting evidence.

Example:

```text
Technical Skills: 23/25

Matched:
✓ SAP S/4HANA
✓ SAP MM
✓ SAP EAM
✓ Fiori

Partially Matched:
△ SAP MDG

Evidence:
"Implemented SAP S/4HANA EAM solutions for..."
```

The system should avoid generating unsupported claims.

---

# 28. AI Confidence

The system should optionally provide a confidence indicator.

Example:

```text
Overall Score: 87/100
Confidence: High
```

Possible levels:

- High
- Medium
- Low

Low confidence may occur when:

- CV information is incomplete.
- JD requirements are ambiguous.
- Experience dates are missing.
- Skills are mentioned without supporting experience.

---

# 29. Configuration Management

Administrators shall be able to configure:

### Scoring metrics

```text
Experience
Technical Skills
Industry
Education
Certification
Location
Language
Soft Skills
```

### Weight

```text
0–100%
```

### Requirement type

```text
Mandatory
Preferred
Optional
```

### Score thresholds

```text
Excellent
Strong
Good
Moderate
Low
```

### Recommendation rules

```text
Proceed
Review
Reject
```

---

# 30. Dashboard Requirements

## TA Dashboard

The dashboard should contain:

### KPI Cards

```text
Candidates Processed
Shortlisted
Interviewed
Offers
Onboarded
Onboarding Rate
```

### Charts

- Candidate pipeline.
- Hiring trend.
- Onboarding trend.
- Regional performance.
- Job category performance.
- Recruiter performance.

### Candidate section

```text
Top Candidates
Candidate | Position | Score | Status
```

---

# 31. Filtering

Users should be able to filter analytics by:

- Date range.
- Recruiter.
- Department.
- Position.
- Job category.
- Industry.
- Region.
- Country.
- Candidate status.
- Score range.

Example:

```text
Date: Jan 2026 – Sep 2026
Recruiter: John
Region: Vietnam
Job Category: SAP
```

---

# 32. Reporting

The system shall support report generation.

Potential output:

- PDF
- Excel
- CSV
- Dashboard view

### Candidate Report

```text
JD
Candidate
Overall Score
Score Breakdown
Strengths
Weaknesses
Missing Requirements
Recommendation
```

### TA Performance Report

```text
Recruiter
Period
Candidates
Interviews
Offers
Onboarding
Onboarding Rate
Top Specialization
Top Region
```

---

# 33. Audit Trail

The system should maintain an audit history for important actions.

Example:

```text
09/07/2026 10:32
John uploaded 25 CVs

09/07/2026 10:34
AI analysis completed

09/07/2026 10:35
Scoring configuration:
SAP Consultant v2

09/07/2026 10:40
Candidate ranking generated
```

The system should retain the scoring configuration used for each analysis so that historical results remain explainable.

---

# 34. Non-Functional Requirements

## NFR-001 — Performance

The system should process multiple CVs in batch.

Example target:

```text
100 CVs
    ↓
Batch processing
    ↓
Analysis completed
    ↓
Results displayed
```

Processing time should be monitored and displayed to users.

---

## NFR-002 — Scalability

The architecture should support increasing:

- Number of recruiters.
- Number of CVs.
- Number of JDs.
- Number of historical recruitment records.
- Number of AI requests.

---

## NFR-003 — Reliability

If Claude is temporarily unavailable, the system should:

1. Detect the failure.
2. Retry according to configured retry policy.
3. Show processing status.
4. Avoid duplicate analysis.
5. Preserve uploaded files/data.

---

## NFR-004 — Security

The system should protect:

- Candidate CVs.
- Candidate personal information.
- Recruitment data.
- API credentials.
- Claude integration credentials.

Access should be role-based.

---

# 35. Role & Permission Matrix

| Function | Recruiter | TA | HR | Head TA | Admin |
|---|---:|---:|---:|---:|---:|
| Upload JD | ✓ | ✓ | ✓ | ✓ | ✓ |
| Upload CV | ✓ | ✓ | ✓ | ✓ | ✓ |
| Analyze CV | ✓ | ✓ | ✓ | ✓ | ✓ |
| Configure Score | Optional | ✓ | ✓ | ✓ | ✓ |
| View Own Analytics | ✓ | ✓ | ✓ | ✓ | ✓ |
| View Team Analytics | - | ✓ | ✓ | ✓ | ✓ |
| View Company Analytics | - | - | ✓ | ✓ | ✓ |
| Manage AI Configuration | - | - | - | - | ✓ |

---

# 36. Key Business Metrics

## Candidate Quality

- Average candidate score.
- Shortlist rate.
- Interview conversion.
- Candidate-to-offer ratio.

## Recruitment Efficiency

- Time-to-screen.
- Time-to-interview.
- Time-to-offer.
- Time-to-hire.

## Recruitment Effectiveness

- Offer acceptance rate.
- Onboarding rate.
- Hiring success rate.
- Candidate quality after onboarding.

## Recruiter Performance

- Candidates processed.
- Shortlisted candidates.
- Interviews.
- Offers.
- Successful onboarding.
- Onboarding rate.

---

# 37. Example End-to-End Scenario

### Scenario

A recruiter needs to hire a **Senior SAP EAM Consultant**.

### Step 1 — Upload JD

```text
Senior SAP EAM Consultant
Location: Singapore

Required:
5+ years SAP experience
3+ years SAP EAM
S/4HANA
English
```

### Step 2 — Upload CVs

```text
Candidate A
Candidate B
Candidate C
Candidate D
Candidate E
```

### Step 3 — Select Scoring Template

```text
SAP Consultant – Standard

Experience          30%
Technical           30%
Industry            15%
Certification       10%
Education            5%
Language             5%
Location              5%
```

### Step 4 — AI Analysis

Claude analyzes each CV against the structured JD.

### Step 5 — Scoring

```text
Candidate A       94
Candidate C       89
Candidate B       82
Candidate E       74
Candidate D       61
```

### Step 6 — Recruiter Review

```text
94/100
★★★★★

Strong Match

✓ Meets all mandatory requirements
✓ 7 years SAP
✓ 5 years SAP EAM
✓ S/4HANA
✓ Manufacturing

Recommendation:
Proceed to interview.
```

### Step 7 — Recruitment Outcome

```text
Interview → Offer → Accepted → Onboarded
```

### Step 8 — Analytics

The system automatically updates:

- Recruiter Performance
- SAP Hiring Analytics
- Singapore Hiring Analytics
- Monthly TA Dashboard

---

# 38. CV Sensitive Information Protection & Anonymization

## 38.1 Objective

The system shall automatically identify, mask, blur, redact, or remove sensitive and personally identifiable information (PII) from candidate CVs before the CV content is exposed to the AI analysis layer.

The primary objective is to ensure that **Claude receives only information necessary for candidate-job matching**, while preventing unnecessary exposure of candidate personal information.

The system should evaluate candidates primarily based on:

- Skills
- Experience
- Education
- Certifications
- Industry experience
- Job history
- Technical capabilities
- Languages
- Relevant professional achievements

The system should **not expose unnecessary personal identifiers to Claude or to users who do not require access to them**.

---

# 39. Sensitive Information Categories

## 39.1 Contact Information

The system shall detect and mask:

- Personal email address
- Work email address
- Phone number
- Mobile number
- Telephone number
- WhatsApp number
- Telegram number
- Skype ID
- Other messaging/contact identifiers

### Example

Original:

```text
John Smith
john.smith@example.com
+84 912 345 678
```

Protected:

```text
Candidate 001

[EMAIL REDACTED]
[PHONE REDACTED]
```

---

# 40. Address & Location Protection

The system shall detect and protect detailed residential addresses.

Sensitive information includes:

- House number
- Street address
- Apartment/unit number
- Building number
- Residential address
- Postal address
- ZIP/postal code
- Exact GPS coordinates

### Example

Original:

```text
123 Nguyen Hue Street,
District 1,
Ho Chi Minh City,
Vietnam
```

Protected:

```text
Ho Chi Minh City, Vietnam
```

The system may retain **high-level geographic information** when location is relevant to recruitment criteria.

---

# 41. Social Network Protection

The system shall detect and mask social media and professional networking URLs.

Examples:

- LinkedIn
- Facebook
- Instagram
- X/Twitter
- TikTok
- GitHub
- Personal websites
- Portfolio URLs
- Behance
- Dribbble
- YouTube
- Telegram
- Discord
- Other social/community profiles

### Important distinction

Professional information contained inside a portfolio/GitHub profile may be relevant to candidate assessment, but the candidate's direct social URL should not automatically be exposed.

Example:

```text
Original:

LinkedIn:
https://linkedin.com/in/john-smith

GitHub:
https://github.com/johnsmith
```

Protected:

```text
LinkedIn: [REDACTED]
GitHub: [REDACTED]
```

If the recruiter explicitly configures GitHub as a scoring criterion, the system may process relevant professional evidence while still controlling exposure of the candidate's personal URL.

---

# 42. Personal Identity Protection

The system should detect and protect highly sensitive identity information.

Potential protected information includes:

- National ID number
- Passport number
- Citizen ID
- Driver's license number
- Tax identification number
- Social security number
- Visa number
- Work permit number
- Employee ID
- Bank account information
- Credit card/payment information

These fields should **never be sent to Claude for candidate-job matching**.

Example:

```text
Passport No: P123456789
```

becomes:

```text
Passport No: [REDACTED]
```

---

# 43. Date of Birth & Age

The system should detect:

- Date of birth
- Birth year
- Explicit age

Example:

```text
Date of Birth: 15/03/1994
```

becomes:

```text
Date of Birth: [REDACTED]
```

However, the system may retain **experience duration** when relevant.

```text
Total professional experience: 8 years
```

This allows evaluation of experience without unnecessarily exposing age.

---

# 44. Photograph Protection

If the CV contains a candidate photograph, the system should detect it.

The system should provide configurable behavior.

### Default behavior

The photograph should be:

- Removed.
- Replaced with a placeholder.
- Or visually masked.

Example:

```text
[PHOTO REMOVED]
```

The image should **not be passed to Claude for candidate scoring by default**.

This helps reduce potential bias based on:

- Appearance
- Gender presentation
- Age appearance
- Other physical characteristics

---

# 45. Sensitive Personal Attributes

The system should avoid using protected or potentially discriminatory characteristics as scoring criteria.

Potentially sensitive attributes include:

- Gender
- Race/ethnicity
- Religion
- Marital status
- Pregnancy/family status
- Disability information
- Health information
- Political affiliation
- Sexual orientation
- Place of origin / hometown / household registration (e.g. "Quê quán", "Nguyên quán", "Hộ khẩu thường trú" — common on Vietnamese CVs and distinct from current city of residence)

If such information is detected in the CV:

```text
Detect
   ↓
Classify as Sensitive
   ↓
Mask / Redact
   ↓
Exclude from Scoring
```

Example:

```text
Marital Status: Married
Religion: Christian
```

becomes:

```text
Marital Status: [REDACTED]
Religion: [REDACTED]
```

---

# 46. Emergency Contact Information

The system shall detect and remove:

- Emergency contact name.
- Emergency contact phone.
- Emergency contact address.
- Emergency contact relationship.

Example:

```text
Emergency Contact:
Jane Smith
+84 912 123 456
Wife
```

becomes:

```text
Emergency Contact: [REDACTED]
```

---

# 47. Reference Information

CVs may contain references.

Example:

```text
Reference:
Michael Brown
HR Director
ABC Corporation
michael.brown@example.com
+65 1234 5678
```

The system shall mask:

- Reference person's name.
- Reference person's email.
- Reference person's phone.
- Reference person's personal contact information.

Example:

```text
Reference:
[REFERENCE INFORMATION REDACTED]
```

The system may preserve:

```text
References Available: Yes
```

---

# 48. Family / Personal Relationship Information

The system should detect and protect:

- Spouse information.
- Children information.
- Parents.
- Family members.
- Family contact details.
- Family employment information.

Unless explicitly required for a legitimate business process, this information should not be exposed to the AI scoring engine.

---

# 49. CV Anonymization Pipeline

The privacy process shall occur **before Claude processing**.

```text
                  Original CV
                      |
                      v
              +---------------+
              | File Scan     |
              +-------+-------+
                      |
                      v
              +---------------+
              | Text / Layout |
              | Extraction    |
              +-------+-------+
                      |
                      v
              +---------------+
              | PII Detection |
              +-------+-------+
                      |
                      v
              +---------------+
              | Anonymization |
              | / Redaction   |
              +-------+-------+
                      |
                      v
              +---------------+
              | Privacy Gate  |
              +-------+-------+
                      |
                      v
              +---------------+
              | Scoring Engine |
              +-------+-------+
                      |
                      v
              +---------------+
              | Claude AI     |
              +---------------+
```

---

# 50. Pre-AI Privacy Gate

A **Privacy Gate** shall be implemented between CV parsing and Claude.

Claude processing must not start until the Privacy Gate confirms that the document has been processed.

### Processing status

```text
CV Uploaded
    ↓
Parsing
    ↓
PII Detection
    ↓
PII Redaction
    ↓
Privacy Validation
    ↓
✓ Safe for AI Processing
    ↓
Claude
```

If privacy validation fails:

```text
✕ AI Processing Blocked

Reason:
Unredacted sensitive information detected.
```

---

# 51. PII Detection Engine

The system should use a combination of:

1. Pattern matching.
2. Regex.
3. Named Entity Recognition.
4. Document layout analysis.
5. AI-assisted entity detection.
6. Custom organization rules.

### Example targets

Email:

```text
name@example.com
```

Phone:

```text
+84 912 345 678
+65 8123 4567
```

URLs:

```text
https://linkedin.com/in/...
https://facebook.com/...
```

Identification numbers:

```text
Passport
National ID
Tax ID
```

The exact detection rules should support multiple countries because the platform may process international CVs.

---

# 52. Redaction Types

The system should support several protection methods.

## Type 1 — Text Redaction

```text
john.smith@example.com
```

↓

```text
[EMAIL REDACTED]
```

## Type 2 — Visual Masking

For PDF/image CVs:

```text
████████████████
```

The original information must not remain recoverable in the AI-processing version.

## Type 3 — Field Replacement

```text
+84 912 345 678
```

↓

```text
[PHONE REDACTED]
```

## Type 4 — Generalization

```text
123 Nguyen Hue Street, District 1,
Ho Chi Minh City
```

↓

```text
Ho Chi Minh City, Vietnam
```

This should only be used where the generalized value remains useful for recruitment scoring.

---

# 53. Original CV vs AI CV

The platform should maintain two logical representations.

### Original CV

```text
Original_CV
│
├── Full Name
├── Address
├── Email
├── Phone
├── LinkedIn
├── Photo
├── Experience
├── Education
└── Skills
```

### AI Processing CV

```text
AI_CV
│
├── Candidate ID
├── Location
├── Experience
├── Education
├── Skills
├── Certifications
└── Professional Achievements
```

The **AI CV must not contain unnecessary PII**.

---

# 54. Candidate Identifier

Instead of sending the candidate's real name to Claude, the system should assign an internal identifier.

Example:

```text
Candidate 001
Candidate 002
Candidate 003
```

Claude should evaluate:

```text
Candidate 001
```

rather than:

```text
John Smith
```

This also helps make the ranking process more neutral.

---

# 55. Re-identification

After Claude returns the analysis, the system can associate the result with the original candidate using the internal Candidate ID.

Example:

```text
Candidate 001
      |
      ├── Original CV → John Smith
      |
      └── AI Result → 91/100
```

The recruiter with appropriate permissions can see:

```text
John Smith
91/100
Strong Match
```

while unauthorized users may see:

```text
Candidate 001
91/100
Strong Match
```

---

# 56. PII Detection Result

The system should store a privacy-processing report.

Example:

```text
Privacy Processing Report

Candidate ID: CAND-001

PII Detected:
✓ Email
✓ Phone
✓ Exact Address
✓ LinkedIn URL
✓ Photograph
✓ Date of Birth

PII Removed: 6

PII Remaining: 0

AI Processing:
✓ Approved
```

---

# 57. User Privacy Preview

Before analysis, the recruiter should optionally be able to preview the anonymized CV.

Example:

```text
Original CV              AI Processing CV

John Smith               Candidate 001
john@example.com           [EMAIL REDACTED]
+84 912 xxx xxx          [PHONE REDACTED]
123 Nguyen Hue St        Ho Chi Minh City
LinkedIn URL             [REDACTED]

SAP Consultant           SAP Consultant
8 years experience       8 years experience
SAP EAM                  SAP EAM
S/4HANA                  S/4HANA
```

This provides transparency about what information is being sent to Claude.

---

# 58. Privacy Configuration

Administrators should be able to configure PII protection rules.

| Information | Default | Configurable |
|---|---|---|
| Email | Redact | ✓ |
| Phone | Redact | ✓ |
| Exact Address | Generalize | ✓ |
| Social URLs | Redact | ✓ |
| Photo | Remove | ✓ |
| DOB | Redact | ✓ |
| National ID | Redact | ✓ |
| Passport | Redact | ✓ |
| References | Redact | ✓ |
| Skills | Keep | ✓ |
| Experience | Keep | ✓ |
| Education | Keep | ✓ |
| Certification | Keep | ✓ |
| Country | Keep | ✓ |
| City | Keep | ✓ |

**Security-sensitive identifiers such as government IDs should not be configurable to "send to AI" through ordinary admin settings.**

---

# 59. Privacy Rules and Scoring Rules Separation

PII protection must be independent from candidate scoring.

Example:

```text
PII Rule
Email → REDACT

Scoring Rule
Email → NOT USED
```

The system should **never award or deduct candidate points based on the existence, quality, or format of personal contact information**.

Similarly:

```text
Photo → REDACT
Gender → REDACT
Age → REDACT
Religion → REDACT
```

These attributes should not influence the candidate score.

---

# 60. AI Prompt Requirement

The Claude prompt should explicitly instruct the model not to infer protected characteristics.

Example:

```text
The candidate information provided has been anonymized.

Do not attempt to infer or reconstruct:
- Age
- Gender
- Race or ethnicity
- Religion
- Marital status
- Health/disability
- Sexual orientation
- Political affiliation
- Personal contact information
- Exact residential address

Evaluate the candidate ONLY against job-related
skills, qualifications, experience, education,
certifications, and other configured recruitment criteria.
```

---

# 61. Data Leakage Prevention

The system should prevent accidental exposure of PII through:

- AI prompts.
- AI responses.
- Application logs.
- Error logs.
- Analytics.
- Export files.
- Debug logs.
- Browser console logs.
- API responses.

Example of prohibited logging:

```text
Failed to process CV for john.smith@example.com
```

Preferred:

```text
Failed to process CV for Candidate CAND-001
```

---

# 62. AI Response Validation

The system should inspect Claude's response.

Even if PII was successfully removed from the input, the system should validate the AI response before displaying or storing it.

```text
Claude Response
      ↓
PII Detection
      ↓
PII Found?
   /       \
 YES        NO
  |          |
Redact     Approve
```

This provides a second privacy layer.

---

# 63. Privacy Audit Log

The system should record privacy-related actions without storing the sensitive values themselves.

Example:

```text
Candidate ID: CAND-001
Timestamp: 2026-09-07 22:45
PII Detection: Completed
PII Categories: Email, Phone, Address, Social URL
PII Removed: 6
AI Processing: Approved
```

The system should **not log the actual email, phone number, passport number, or other sensitive values.**

---

# 64. Recommended Privacy Architecture

```text
                    USER
                      |
                      v
                Upload JD + CV
                      |
                      v
              +---------------+
              | File Security |
              | Validation    |
              +-------+-------+
                      |
                      v
              +---------------+
              | CV Parser     |
              +-------+-------+
                      |
                      v
              +---------------+
              | PII Detection |
              +-------+-------+
                      |
                      v
              +---------------+
              | Anonymization |
              | / Redaction   |
              +-------+-------+
                      |
                      v
              +---------------+
              | Privacy Gate  |
              +-------+-------+
                      |
                      v
              +---------------+
              | Scoring Engine|
              +-------+-------+
                      |
                      v
              +---------------+
              | Claude API    |
              +-------+-------+
                      |
                      v
              +---------------+
              | Response PII  |
              | Validation    |
              +-------+-------+
                      |
                      v
              +---------------+
              | Final Result  |
              +---------------+
```

---

# 65. Critical Business Requirements

### BR-PII-001

> **No unnecessary personally identifiable information shall be provided to Claude during candidate scoring and analysis.**

### BR-PII-002

> Candidate scoring shall be based exclusively on job-relevant criteria defined by the configured scoring model.

### BR-PII-003

> The system shall preserve the relationship between the anonymized Candidate ID and the original candidate record without exposing the candidate's PII to the AI processing layer.

### BR-PII-004

> Sensitive information detected in the AI output shall be removed before the output is stored, displayed, or exported.

### BR-PII-005

> Government-issued identification numbers, financial information, credentials, and other highly sensitive identifiers shall never be transmitted to the AI provider for candidate evaluation.

### BR-PII-006

> The original CV and anonymized CV shall be logically separated, with access to the original CV controlled through role-based permissions.

---

# 66. Acceptance Criteria

### AC-PII-001 — Email

**Given** a CV contains an email address  
**When** the CV is processed  
**Then** the email must not be present in the AI-processing payload.

### AC-PII-002 — Phone

**Given** a CV contains a phone number  
**When** the CV is processed  
**Then** the phone number must be redacted before Claude processing.

### AC-PII-003 — Address

**Given** a CV contains an exact residential address  
**When** location is relevant to the JD  
**Then** the system should retain only an appropriate geographic level such as city/country.

### AC-PII-004 — Social Network

**Given** a CV contains LinkedIn/Facebook/Instagram/etc.  
**When** the CV is processed  
**Then** the social URL must be removed or replaced with `[REDACTED]`.

### AC-PII-005 — Photo

**Given** a CV contains a photograph  
**When** the CV is analyzed  
**Then** the photograph must not be provided to Claude unless an explicitly approved future feature requires it.

### AC-PII-006 — Government ID

**Given** a CV contains a passport or national ID  
**When** the CV is processed  
**Then** the identifier must be removed before AI processing.

### AC-PII-007 — AI Response

**Given** Claude returns candidate analysis  
**When** the response is received  
**Then** the system shall scan the response for PII before presenting or storing it.

### AC-PII-008 — Candidate Identity

**Given** Candidate A is uploaded  
**When** Claude evaluates the candidate  
**Then** Claude should receive an anonymized Candidate ID rather than the candidate's real identity wherever practical.

### AC-PII-009 — Scoring Neutrality

**Given** two candidates have identical job-related qualifications  
**When** they are scored  
**Then** personal characteristics unrelated to the configured scoring criteria must not influence their scores.

### AC-PII-010 — Audit

**Given** PII has been detected and removed  
**When** processing is completed  
**Then** the system shall record the privacy-processing event without storing the original sensitive values in application logs.

---

# 67. Future Enhancement — Talent Pool Matching

A natural extension would be allowing recruiters to upload a JD and search the existing candidate database rather than only uploading new CVs.

```text
JD
 ↓
Claude + Scoring Engine
 ↓
Candidate Database
 ↓
Match All Candidates
 ↓
Rank Candidates
 ↓
Top 20 Candidates
```

This would turn the tool from a **CV scoring tool** into an **AI Talent Search & Matching Platform**.

---

# 68. MVP Scope

For the first version, the recommended MVP is:

```text
1. User Login
2. JD Upload
3. CV Upload
4. CV/JD Parsing
5. PII Detection & Anonymization
6. Privacy Gate
7. Scoring Configuration
8. Claude Integration
9. Candidate Scoring
10. Candidate Ranking
11. Candidate Summary
12. Candidate Comparison
13. Basic Dashboard
14. Export Report
```

## Phase 2

```text
15. Recruitment Pipeline
16. Recruiter Analytics
17. Regional Analytics
18. Monthly Reports
19. Annual Reports
20. Personal Performance
21. Historical Trends
22. Advanced Filters
22a. Talent Supply by Location (FR-020)
22b. Hiring Difficulty & Supply Trend (FR-021)
22c. JD Effectiveness (FR-022, history-based part)
22d. CV Signals & Hiring Outcome (FR-023)
22e. CV Presentation-Bias Check (FR-024)
```

> **JD Check (FR-022, rule-based part)** needs no historical data and may ship with or immediately after the MVP. The data fields that the Phase 2 analytics depend on (job posting date, posting channels, work mode, intake completeness, intake channel, and the per-score CV signal snapshot) are captured from the MVP onward, because they cannot be reconstructed later.

## Phase 3

```text
23. Advanced AI Recommendations
24. Automated Candidate Shortlisting
25. Talent Pool Matching
26. Multiple JD Matching
27. Predictive Hiring Analytics
28. Recruiter Benchmarking
29. AI-generated TA Insights
```

---

# 69. Core Value Proposition

The product can ultimately be positioned around three capabilities:

### 1. AI Screening

> **"Upload a JD and CVs → instantly understand who fits the role."**

### 2. Standardized Scoring

> **"Replace subjective CV screening with transparent, configurable scoring."**

### 3. TA Intelligence

> **"Understand where your recruitment team performs best, which roles they specialize in, and which markets generate the strongest hiring outcomes."**

### 4. Privacy-First AI Screening

> **"AI sees the candidate's professional qualifications, not their personal identity."**

---

# 70. Recommended Product Architecture

The most important architectural decision is to **separate Claude from the business scoring logic** and put a **privacy/anonymization layer before the AI integration**.

```text
                 +-----------------+
                 |    Frontend     |
                 +--------+--------+
                          |
                          v
                 +-----------------+
                 |   Backend/API   |
                 +--------+--------+
                          |
          +---------------+----------------+
          |               |                |
          v               v                v
   +------------+  +-------------+  +-------------+
   | Document   |  | Privacy     |  | Analytics   |
   | Parser     |  | Engine      |  | Engine      |
   +------+-----+  +------+------+  +-------------+
          |               |
          |               v
          |        +-------------+
          |        | Privacy     |
          |        | Gate        |
          |        +------+------+
          |               |
          +-------+-------+
                  |
                  v
          +---------------+
          | Scoring Engine |
          +-------+-------+
                  |
                  v
          +---------------+
          | Claude        |
          | Connector     |
          +-------+-------+
                  |
                  v
          +---------------+
          | AI Response   |
          | PII Validation|
          +-------+-------+
                  |
                  v
          +---------------+
          | Final Result  |
          +---------------+
```

**Key principle:** Claude should primarily provide **semantic understanding and evidence extraction**, while the platform's own **Scoring Engine calculates the final score according to controlled business rules**.

The platform's privacy layer should ensure that the AI receives only the minimum information required to perform candidate-job matching.

---

# 71. FR-020 — Talent Supply by Location

The system shall show, for each job category, **where candidates come from** — by country, region, and city — using the generalized location already retained on each anonymized profile.

```text
Job category: SAP EAM / Asset Management       Period: May – Oct 2026
Source: your organization's recruiting data

Location            Candidates   Share   Qualified   Qualified share
Ho Chi Minh City        58        52%       14            61%
Ha Noi                  31        28%        7            30%
Da Nang                 11        10%        2             9%
Other / Unknown         11        10%        —             —
```

The system shall:

- Distinguish **all candidates** from **qualified candidates** (band at or above a configured level and no hard-reject failure), since the two are often concentrated in different places.
- Show how many candidates are local to the job, and how many non-local candidates have **explicitly stated** that they are willing to relocate or work remotely. Willingness shall never be inferred.
- Resolve city names to a single reference list, including spelling variants and Vietnam's 2025 provincial merger (e.g. Bình Dương → Ho Chi Minh City, Quảng Nam → Da Nang), so totals are not split or inflated.
- Suppress any location group with too few candidates to protect privacy, and always show unknown-location candidates as their own group.
- Use only the organization's own data. External market figures (published job-market reports) may be shown beside it as clearly labelled, dated, sourced reference values, never mixed into the organization's numbers. The system shall not crawl job boards or external profiles.

---

# 72. FR-021 — Hiring Difficulty & Supply Trend

The system shall indicate **which jobs are easy or hard to fill** and whether candidate supply is **rising, stable, or falling**.

```text
Job category        Difficulty        Why                                     Supply trend
SAP EAM             Hard (67)         Few qualified per job · strict bar      Stable (−6%)
Accounting          Easy (28)         Many qualified per job · fast           Rising (+22%)
Marketing           Moderate (41)     Many CVs, low qualified rate            Falling (−18%)
```

The system shall:

- Show the difficulty as a number **and** its components (qualified candidates per job, time to reach 5 qualified candidates, share failing mandatory requirements, offer acceptance), with sample sizes.
- Measure the trend as candidates **per open job per month**, not raw volume, so that posting more jobs does not look like a growing market; raw volume shall be shown alongside.
- Show "insufficient data" instead of a label when there are too few jobs or CVs.

---

# 73. FR-022 — JD Effectiveness & JD Check

The system shall help recruiters write JDs that attract **qualified** candidates, and shall show how JD characteristics relate to results.

### JD Check (before posting)

When a JD is uploaded or edited, the system shall check it and show advisory findings:

| Finding | Example |
|---|---|
| **Possibly discriminatory wording — must fix or justify** | Age limits, gender preference, appearance, marital status, place of origin, health not related to the job (Vietnam Labor Code 2019, Article 8) |
| Too many mandatory requirements | "11 mandatory requirements — consider moving some to preferred" |
| Salary not stated | Shown with the organization's own comparison once enough data exists |
| Work mode or location not stated | |
| Seniority and required years inconsistent | "Junior" requiring 5+ years |
| Scoring configuration stricter than the JD | A mandatory scoring rule the JD never mentions |
| Market context | Supply, difficulty and trend for the same job category and location |

The JD Check shall never block saving, never rewrite the JD automatically, and never suggest wording aimed at attracting or discouraging any demographic group. Keeping a flagged discriminatory requirement requires a recorded reason.

### JD effectiveness (from history)

For JDs within the same job category, the system shall compare applicants and **qualified** applicants received in the first 14 days by JD characteristic (salary stated or not, number of mandatory requirements, required years, length, work mode). It shall label the results as associations, not proof of cause, and shall give qualified applicants at least equal prominence to total applicants — more CVs is not a goal in itself, and screening cost grows with CV count.

To make this possible, the system shall record for each job: the date it was posted, the posting channels, the work mode, and whether the uploaded CVs are all applicants or a pre-screened subset.

Detailed specification: [`02-BA-Specification/14-talent-supply-and-jd-effectiveness-spec.md`](../02-BA-Specification/14-talent-supply-and-jd-effectiveness-spec.md).

---

# 74. FR-023 — CV Signals & Hiring Outcome

The system shall show, for each job category, **which ways of writing a CV are associated with candidates who reach interview, offer, and acceptance**, and which are associated with candidates who do not.

```text
Job category: SAP EAM / Asset Management     Outcome: offer rate (offered ÷ interviewed)
Source: your organization's recruiting data   (example format, not data)

CV signal                        With   Without   Raw lift   At equal score   n
≥ 3 quantified achievements      31%    14%       2.2×       1.3×             64 / 112
Skills shown in project context  27%    15%       1.8×       1.1×             80 / 96
Title matches the job            26%    17%       1.5×       1.0×             70 / 106
```

The system shall:

- Compute CV signals deterministically from data already produced by analysis and scoring, with **no additional AI call**. Signals are grouped as **content** (what evidence the CV states), **presentation** (how it is laid out and written), and **proxy** (features that can stand in for a protected characteristic: employment gaps, photo detected, employer or school brand).
- Always show the comparison **at equal score** (within the same score band) next to the raw comparison and the sample size, because a well-written CV usually belongs to a well-qualified candidate. A raw figure shall never be shown alone.
- Show "insufficient data" when either group has fewer than 30 candidates or fewer than 10 positive outcomes, and exclude requisitions whose pipeline is still in progress.
- Label every result as an association, not a cause.
- **Never** change any candidate's score, band, or rank from a CV signal, and never show a per-candidate "CV quality score". A recruiter may change criteria or weights only through the normal, versioned configuration flow.
- Never compute signals from name, gender, age, marital status, ethnicity, religion, health, place of origin, or identity data, and never send CV-writing feedback to candidates.

Capture of the CV signal snapshot starts with the MVP; the report is Phase 2.

---

# 75. FR-024 — CV Presentation-Bias Check

The system shall let the administrator or TA manager check whether, **at equal score**, candidates with a presentation or proxy signal (for example an employment gap longer than six months, a removed photograph, a well-known employer or school) advance at a different rate at each human stage (shortlist, interview, offer).

- A proxy signal with an advancement rate at or below 0.8× that of comparable candidates at equal score shall be shown as a **fairness finding** and recorded in the audit log.
- Proxy signals shall be visible only in this view and its report, never presented as advice and never used in scoring.
- Findings describe stages and signals, never individual candidates.

Detailed specification: [`02-BA-Specification/15-cv-signals-and-hiring-outcome-spec.md`](../02-BA-Specification/15-cv-signals-and-hiring-outcome-spec.md).
