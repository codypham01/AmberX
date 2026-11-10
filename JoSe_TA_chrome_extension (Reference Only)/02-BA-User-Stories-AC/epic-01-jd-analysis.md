# Epic 01 — JD Analysis

Maps to: [01-TA-Requirements/01-jd-analysis.md](../01-TA-Requirements/01-jd-analysis.md)

## Epic goal

Let a recruiter turn a raw JD into a structured, weighted set of screening criteria in minutes, with full control to correct the AI's read before it drives any matching.

---

### US-JD-001 — Upload a JD file
As a TA Specialist
I want to upload a JD as a PDF or DOCX file
So that I don't have to manually retype the job description

Satisfies: FR-JD-001
Priority: P0

Acceptance Criteria:
- AC1 — Given the extension is open on a requisition, when I select a PDF or DOCX file under 10MB, then the file uploads and a processing indicator appears.
- AC2 — Given I upload an unsupported file type (e.g. .txt image, .zip), when the upload completes, then I see a clear error naming the supported formats.
- AC3 — Given a successful upload, when processing finishes, then I am taken to the extracted-criteria review screen (US-JD-003).

### US-JD-002 — Paste JD text directly
As a TA Specialist
I want to paste raw JD text instead of uploading a file
So that I can use a JD I only have in an email or chat message

Satisfies: FR-JD-001
Priority: P0

Acceptance Criteria:
- AC1 — Given a text box for pasting a JD, when I paste text and submit, then it is processed identically to an uploaded file.
- AC2 — Given I submit an empty or near-empty paste (e.g. under 50 words), when I submit, then I'm warned the JD may be too short to extract reliable criteria, with an option to proceed anyway.

### US-JD-003 — Review AI-extracted criteria
As a TA Specialist
I want to see everything the AI extracted from my JD (title, seniority, skills, experience, etc.) in an editable list
So that I can confirm or correct it before sourcing candidates

Satisfies: FR-JD-002, FR-JD-003, FR-JD-004
Priority: P0

Acceptance Criteria:
- AC1 — Given a processed JD, when I open the criteria review screen, then I see Job Title, Seniority, Required Skills, Nice-to-have Skills, Years of Experience, Industry, Education, Certification, Language, Location, and Salary Range, each pre-filled where extractable.
- AC2 — Given the extracted criteria, when I view the list, then each item is visibly tagged Must-have or Nice-to-have.
- AC3 — Given the extracted criteria, when I view the list, then the items the AI judged most critical are visually highlighted.

### US-JD-004 — Edit criteria and reclassify must-have/nice-to-have
As a TA Specialist
I want to add, edit, remove, or reclassify any extracted criterion
So that the screening reflects what I actually need, not just what the AI guessed

Satisfies: FR-JD-005
Priority: P0

Acceptance Criteria:
- AC1 — Given the criteria review screen, when I edit a criterion's text or toggle Must-have/Nice-to-have, then the change is saved immediately and reflected in the weighting step.
- AC2 — Given the criteria list, when I click "Add criterion," then I can add a new custom criterion with a name, classification, and weight.
- AC3 — Given a criterion I no longer want, when I remove it, then remaining weights are flagged as needing rebalancing (see US-JD-005).

### US-JD-005 — Set and validate criteria weighting
As a TA Specialist
I want to assign a weight to each criterion and be blocked from proceeding until they sum to 100%
So that the match score is built on a deliberate, transparent formula

Satisfies: FR-JD-006, FR-JD-007
Priority: P0

Acceptance Criteria:
- AC1 — Given confirmed criteria, when I open the weighting screen, then I see an AI-suggested default weighting that already sums to 100%.
- AC2 — Given the weighting screen, when I adjust any weight, then a running total is shown live.
- AC3 — Given a running total that isn't 100%, when I try to proceed to sourcing/matching, then I'm blocked with a message showing the current total and the gap.
- AC4 — Given weights summing to exactly 100%, when I confirm, then the JD's criteria+weights are saved as v1 for this requisition.

### US-JD-006 — Recalculate after later weight changes
As a TA Specialist
I want existing candidate scores to be recalculated whenever I change JD weights later
So that I never act on stale scores

Satisfies: FR-JD-008, BR-JD-03
Priority: P0

Acceptance Criteria:
- AC1 — Given a requisition with already-scored candidates, when I change any weight and save, then every affected candidate is marked "score outdated — recalculate" until recalculation runs.
- AC2 — Given outdated scores, when I trigger "Recalculate all," then updated scores replace the outdated ones and the outdated flag clears.
