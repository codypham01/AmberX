# 10 — System Architecture & Data Flow

## Purpose

This file houses JoSe's full end-to-end technical flow, adapted from the source `Work Flow.docx` diagram, plus the **Five Core Engines** model and the **Recommended Architecture** from the Product Concept source. Read this alongside [01-functional-spec-overview.md](01-functional-spec-overview.md) (component responsibilities) and [07-chrome-extension-architecture-and-permissions.md](07-chrome-extension-architecture-and-permissions.md) (where each piece physically runs).

## Recommended architecture (layers)

```
Chrome Extension  →  Candidate/JD Data Collector  →  AI Recruitment Engine  →  Candidate Intelligence DB  →  Recruiter Dashboard
```

- **Chrome Extension** — interface/entry point only (UI, content scripts for browser-assisted reads). See [07-chrome-extension-architecture-and-permissions.md](07-chrome-extension-architecture-and-permissions.md).
- **Candidate/JD Data Collector** — normalizes whatever the extension hands it (uploaded files, official-API responses, browser-assisted-read data) into a common intake format.
- **AI Recruitment Engine** — the backend intelligence, composed of: JD Parser, CV Parser, Entity Extraction, Semantic Matching, Scoring Engine, Candidate Research, Ranking Engine.
- **Candidate Intelligence DB** — persists Unified Candidate Profiles, Match Scores, Explanations, audit log ([02-data-model-spec.md](02-data-model-spec.md)).
- **Recruiter Dashboard** — the reporting/analytics layer over the DB (also surfaced inside the extension UI).

Core intelligence lives in the backend, not the extension — this keeps the extension's browser permission footprint minimal (see [07-chrome-extension-architecture-and-permissions.md](07-chrome-extension-architecture-and-permissions.md)) and keeps scoring logic centrally upgradable without a client update.

## Five core engines

1. **JD Intelligence** — understands the JD.
2. **Talent Discovery** — finds candidates.
3. **Candidate Intelligence** — understands candidates.
4. **Matching & Ranking** — JD ↔ Candidate.
5. **Recruiter Copilot** — recommends what the TA should do next.

Full functional detail for each engine: [01-TA-Requirements/15-mvp-prioritization-and-roadmap.md §Five core engines](../01-TA-Requirements/15-mvp-prioritization-and-roadmap.md).

## Full end-to-end flow

```mermaid
flowchart TD
    %% 1. RECRUITER INPUT
    A["Recruiter / Talent Acquisition"] --> B["Chrome Extension"]
    B --> C["Upload JD (PDF / DOCX / Document)"]
    C --> D["JD Intelligence Engine"]

    %% 2. JD INTELLIGENCE
    D --> E["Recruitment Profile"]
    E --> E1["Required Skills"]
    E --> E2["Nice-to-have Skills"]
    E --> E3["Experience & Seniority"]
    E --> E4["Industry / Domain"]
    E --> E5["Education / Certification"]
    E --> E6["Language / Location"]
    E1 --> F["Matching Configuration"]
    E2 --> F
    E3 --> F
    E4 --> F
    E5 --> F
    E6 --> F
    F --> F1["Must-have / Nice-to-have"]
    F --> F2["Criteria Weight %"]
    F --> F3["Hard Filters"]
    F --> F4["Match Threshold"]
    F --> G["Talent Discovery Engine"]

    %% 3. TALENT SOURCING (authorized sources only)
    G --> H{"Authorized & Connected Talent Sources"}
    H --> H1["LinkedIn"]
    H --> H2["TopCV"]
    H --> H3["VietnamWorks"]
    H --> H4["ITviec"]
    H --> H5["Internal ATS"]
    H --> H6["Internal CV Database"]
    H --> H7["Uploaded CVs"]
    H --> H8["Other Connected Sources"]
    H1 --> I["Candidate Data Layer"]
    H2 --> I
    H3 --> I
    H4 --> I
    H5 --> I
    H6 --> I
    H7 --> I
    H8 --> I

    %% 4. CANDIDATE INTELLIGENCE
    I --> J["Candidate Intelligence Engine"]
    J --> J1["CV / Profile Parsing"]
    J --> J2["Skill Extraction"]
    J --> J3["Experience Extraction"]
    J --> J4["Career History"]
    J --> J5["Industry / Project"]
    J --> J6["Education / Certification"]
    J1 --> K["Candidate Normalization"]
    J2 --> K
    J3 --> K
    J4 --> K
    J5 --> K
    J6 --> K
    K --> L["Candidate Deduplication"]
    L --> M{"Existing Candidate?"}
    M -->|Yes| N["Merge / Update Profile"]
    M -->|No| O["Create Candidate Profile"]
    N --> P["Unified Candidate Profile"]
    O --> P

    %% 5. RESEARCH
    P --> Q["Candidate Research"]
    Q --> Q1["Career / Company Research"]
    Q --> Q2["Relevant Projects"]
    Q --> Q3["Industry Experience"]
    Q --> Q4["Public Professional Data"]
    Q --> Q5["Potential Gaps / Risks"]
    Q1 --> R["Evidence Layer"]
    Q2 --> R
    Q3 --> R
    Q4 --> R
    Q5 --> R

    %% 6. MATCHING & SCORING
    R --> S["JD to Candidate Matching Engine"]
    S --> S1["Hard Requirement Matching"]
    S --> S2["Semantic Skill Matching"]
    S --> S3["Experience Matching"]
    S --> S4["Industry Matching"]
    S --> S5["Career Fit"]
    S --> S6["Education / Certification"]
    S --> S7["Language / Location"]
    S1 --> T["Scoring Engine"]
    S2 --> T
    S3 --> T
    S4 --> T
    S5 --> T
    S6 --> T
    S7 --> T
    T --> T1["Overall Match %"]
    T --> T2["Confidence Score"]
    T --> T3["Evidence Coverage"]
    T --> T4["Criteria Breakdown"]

    %% 7. AI RECOMMENDATION
    T1 --> U["Candidate Intelligence Report"]
    T2 --> U
    T3 --> U
    T4 --> U
    U --> U1["Strengths"]
    U --> U2["Weaknesses / Gaps"]
    U --> U3["Why This Candidate"]
    U --> U4["Why NOT"]
    U --> U5["Suggested Interview Questions"]
    U --> U6["Recommendation"]
    U1 --> V["Ranking Engine"]
    U2 --> V
    U3 --> V
    U4 --> V
    U5 --> V
    U6 --> V
    V --> W["Candidate Ranking"]
    W --> X["Top Candidates"]

    %% 8. RECRUITER DECISION & FEEDBACK
    X --> Y["Candidate Comparison"]
    Y --> Z["AI Recommendation"]
    Z --> AA["Recruiter Final Review"]
    AA --> AB{"Recruiter Decision"}
    AB -->|Shortlist| AC["Interview / Next Stage"]
    AB -->|Reject| AD["Talent Pool / Rejected"]
    AB -->|Override| AE["Adjust Criteria / Weight"]
    AE --> S
    AC --> AF["Recruiter Feedback"]
    AD --> AF
    AF --> AG["AI Feedback Loop"]
    AG --> S

    %% MARKET INTELLIGENCE
    W --> AH["Talent Market Intelligence"]
    AH --> AH1["Available Talent Pool"]
    AH --> AH2["Skill Availability"]
    AH --> AH3["JD Difficulty"]
    AH --> AH4["Candidate Supply"]
    AH --> AI{"JD Too Restrictive?"}
    AI -->|Yes| AJ["AI JD Optimization"]
    AI -->|No| G
    AJ --> F

    %% DASHBOARD
    W --> AK["Recruiter Dashboard"]
    AK --> AK1["Candidate Ranking"]
    AK --> AK2["Match Distribution"]
    AK --> AK3["Talent Pool"]
    AK --> AK4["Skill Analytics"]
    AK --> AK5["Sourcing Analytics"]
```

## Reading the loops

Three loop-backs matter for implementation (see also [01-TA-Requirements/11-end-to-end-workflow.md §The flow is a loop, not a line](../01-TA-Requirements/11-end-to-end-workflow.md)):

1. `AE → S` — an **Override** decision routes back into criteria/weight adjustment, then re-enters the Matching Engine.
2. `AF → AG → S` — every terminal decision (Shortlist or Reject) feeds the **AI Feedback Loop**, which re-enters the Matching Engine to inform re-ranking of the remaining pool.
3. `AI → AJ → F` — when Talent Market Intelligence flags a JD as too restrictive and the recruiter accepts a suggestion, it re-enters **Matching Configuration** (JD weighting).

None of these loops execute without the gating recruiter action shown in the diagram (`AB` decision, `AI` acceptance) — the diagram has no path from AI output straight back into the pipeline without passing through a human decision node.

## Mapping diagram nodes to requirement files

| Diagram stage | Requirement file |
|---|---|
| A–F (JD input → Matching Configuration) | [01-TA-Requirements/01-jd-analysis.md](../01-TA-Requirements/01-jd-analysis.md) |
| G–I (Talent Discovery → Candidate Data Layer) | [01-TA-Requirements/02-candidate-sourcing-and-search.md](../01-TA-Requirements/02-candidate-sourcing-and-search.md) |
| J–K (Candidate Intelligence → Normalization) | [01-TA-Requirements/03-cv-parsing-and-normalization.md](../01-TA-Requirements/03-cv-parsing-and-normalization.md) |
| L–P (Deduplication → Unified Candidate Profile) | [01-TA-Requirements/12-candidate-aggregation-and-deduplication.md](../01-TA-Requirements/12-candidate-aggregation-and-deduplication.md) |
| Q–R (Candidate Research → Evidence Layer) | [01-TA-Requirements/06-candidate-research-and-verification.md](../01-TA-Requirements/06-candidate-research-and-verification.md) |
| S–T (Matching Engine → Scoring Engine) | [01-TA-Requirements/04-jd-cv-matching-and-scoring.md](../01-TA-Requirements/04-jd-cv-matching-and-scoring.md), [03-scoring-and-weighting-engine-spec.md](03-scoring-and-weighting-engine-spec.md) |
| U (Candidate Intelligence Report) | [01-TA-Requirements/05-explainability-and-why-not.md](../01-TA-Requirements/05-explainability-and-why-not.md), [08-candidate-summary-and-interview-prep.md](../01-TA-Requirements/08-candidate-summary-and-interview-prep.md) |
| V–Y (Ranking → Comparison) | [01-TA-Requirements/07-shortlist-ranking-and-comparison.md](../01-TA-Requirements/07-shortlist-ranking-and-comparison.md) |
| AA–AG (Recruiter Decision & Feedback) | [01-TA-Requirements/10-human-in-the-loop-controls.md](../01-TA-Requirements/10-human-in-the-loop-controls.md) |
| AH–AJ (Talent Market Intelligence) | [01-TA-Requirements/13-talent-market-intelligence-and-jd-optimization.md](../01-TA-Requirements/13-talent-market-intelligence-and-jd-optimization.md) |
| AK (Recruiter Dashboard) | [01-TA-Requirements/09-batch-processing-and-dashboard.md](../01-TA-Requirements/09-batch-processing-and-dashboard.md) |
