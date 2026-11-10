# Epic 05 — Explainability & "Why NOT?"

Maps to: [01-TA-Requirements/05-explainability-and-why-not.md](../01-TA-Requirements/05-explainability-and-why-not.md)

## Epic goal

Make every score defensible: show why a candidate matches, what to validate before advancing them, and never blur confirmed fact with AI guesswork.

---

### US-EXPL-001 — "Why this candidate matches"
As a TA Specialist
I want a plain-language explanation of why a candidate scored the way they did
So that I can justify my shortlist to a hiring manager without re-deriving it myself

Satisfies: FR-EXPL-001, FR-EXPL-002, FR-EXPL-003
Priority: P0

Acceptance Criteria:
- AC1 — Given a scored candidate, when I open their profile, then a "Why this candidate matches" section lists concrete, evidenced points (not generic statements).
- AC2 — Given the explanation points, when displayed, then each is labeled Strong Match, Potential Gap, or Risk/Concern.

### US-EXPL-002 — Provenance labeling on every fact
As a TA Specialist
I want to know whether a fact came from the CV, from research, or from AI inference
So that I never mistake a guess for a confirmed detail

Satisfies: FR-EXPL-004, BR-EXPL-01
Priority: P0

Acceptance Criteria:
- AC1 — Given any fact shown about a candidate, when displayed, then it carries one of three visually distinct labels: CV-confirmed, Externally researched, or AI inference.
- AC2 — Given an AI-inference fact, when compared visually to a CV-confirmed fact, then a user scanning the screen can tell them apart without reading the label text closely (color/icon/badge distinction).

### US-EXPL-003 — "Why NOT" as a validation checklist
As a TA Specialist
I want a list of things to double-check before interviewing a candidate
So that I catch risks the raw Match % wouldn't surface

Satisfies: FR-EXPL-005, BR-EXPL-04
Priority: P1

Acceptance Criteria:
- AC1 — Given a scored candidate, when I open "Why should I NOT interview this candidate," then I see items like unknown notice period, unconfirmed salary expectation, or missing industry experience.
- AC2 — Given a "Why NOT" item caused by missing data, when I read it, then it's phrased as something to validate (e.g. "Notice period: unknown — confirm with candidate"), never as a negative conclusion.
- AC3 — Given a candidate profile, when I look for "Why NOT," then it's reachable with the same visual prominence as "Why this candidate matches" — never hidden in a submenu.

### US-EXPL-004 — Stated confidence on AI inferences
As a TA Specialist
I want AI-inferred claims to state their basis
So that I can judge how much to trust them

Satisfies: FR-EXPL-006
Priority: P1

Acceptance Criteria:
- AC1 — Given an AI-inference-labeled fact, when I hover/expand it, then I see the basis for the inference (e.g. "inferred from title progression, not explicitly stated in CV").

### US-EXPL-005 — Flag an inaccurate explanation
As a TA Specialist
I want to flag an explanation that seems wrong
So that the AI's output quality improves over time

Satisfies: FR-EXPL-007
Priority: P2

Acceptance Criteria:
- AC1 — Given an explanation point, when I click "flag as inaccurate," then it's logged with the candidate/JD context for review, and I get a confirmation the flag was recorded.
