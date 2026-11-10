# Epic 03 — CV Parsing & Normalization

Maps to: [01-TA-Requirements/03-cv-parsing-and-normalization.md](../01-TA-Requirements/03-cv-parsing-and-normalization.md)

## Epic goal

Turn any CV — PDF, DOCX, or scanned image — into a normalized, comparable candidate record without a recruiter re-keying anything.

---

### US-CV-001 — Upload a single CV
As a TA Specialist
I want to upload one CV at a time
So that I can quickly add a candidate I just received

Satisfies: FR-CV-001, FR-CV-002
Priority: P0

Acceptance Criteria:
- AC1 — Given a PDF or DOCX CV, when I upload it, then the system parses it and shows a normalized candidate record within a few seconds.
- AC2 — Given a corrupt or unreadable file, when I upload it, then I get a specific error, not a blank/failed candidate record.

### US-CV-002 — OCR for scanned CVs
As a TA Specialist
I want scanned/photographed CVs to be readable too
So that I'm not stuck manually transcribing them

Satisfies: FR-CV-003
Priority: P1

Acceptance Criteria:
- AC1 — Given an image-based PDF (no selectable text), when uploaded, then OCR runs automatically and produces the same normalized fields as a native-text CV.
- AC2 — Given a low-quality scan OCR can't confidently read, when processed, then affected fields are flagged for manual review rather than filled with garbled text.

### US-CV-003 — Review normalized candidate fields
As a TA Specialist
I want to see extracted fields (name, position, experience, skills, education, etc.) in a standard layout regardless of source CV format
So that I can compare candidates from different CV styles apples-to-apples

Satisfies: FR-CV-004, FR-CV-005
Priority: P0

Acceptance Criteria:
- AC1 — Given any successfully parsed CV, when I view the candidate record, then I see all fields listed in FR-CV-004 in a consistent layout.
- AC2 — Given two CVs with differently formatted dates/skill names, when normalized, then both display using the same date format and canonical skill naming.

### US-CV-004 — Flag low-confidence parses for manual review
As a TA Specialist
I want the system to tell me when it isn't confident about a parsed field
So that I never unknowingly act on a wrong extraction

Satisfies: FR-CV-006, BR-CV-01
Priority: P0

Acceptance Criteria:
- AC1 — Given a field parsed below the confidence threshold, when I view the candidate, then that field is visibly flagged "needs review" rather than shown as a confident value.
- AC2 — Given a flagged field, when I correct it manually, then the flag clears and the correction is retained.

### US-CV-005 — See employment gaps
As a TA Specialist
I want employment gaps surfaced automatically
So that I know to ask about them without re-reading the full CV timeline myself

Satisfies: FR-CV-007
Priority: P1

Acceptance Criteria:
- AC1 — Given a CV with an unexplained gap over a configurable threshold (default 3 months), when parsed, then the gap is shown as a distinct labeled item on the candidate record.

### US-CV-006 — Always reach the original CV file
As a TA Specialist
I want to open the original CV file from any normalized candidate record
So that I can verify anything the extraction might have gotten wrong

Satisfies: FR-CV-008, BR-CV-02
Priority: P0

Acceptance Criteria:
- AC1 — Given any parsed candidate, when I click "View original CV," then the exact uploaded file opens, unmodified.
