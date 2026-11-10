# Epic 09 — Batch Processing

Maps to: [01-TA-Requirements/09-batch-processing-and-dashboard.md](../01-TA-Requirements/09-batch-processing-and-dashboard.md) (batch half)

## Epic goal

Let a recruiter throw hundreds of CVs at JoSe in one action and get a fully parsed, deduplicated, scored, ranked, and summarized pipeline back.

---

### US-BATCH-001 — Upload a batch of CVs
As a TA Specialist
I want to upload hundreds of CVs at once
So that I don't process a high-volume requisition one CV at a time

Satisfies: FR-BATCH-001
Priority: P0

Acceptance Criteria:
- AC1 — Given a folder/zip or multi-select of CV files, when I upload, then all files are accepted and queued for processing.
- AC2 — Given at least 300 CVs (per the reference workflow), when uploaded, then the batch is accepted without a hard size error.

### US-BATCH-002 — Automatic end-to-end batch pipeline
As a TA Specialist
I want each CV in a batch to be automatically parsed, deduplicated, matched, ranked, and summarized
So that I get a ready-to-review pipeline, not raw files

Satisfies: FR-BATCH-002
Priority: P0

Acceptance Criteria:
- AC1 — Given a batch upload against an active JD, when processing completes, then every candidate has been parsed, checked for duplicates, scored, ranked, and given a summary.
- AC2 — Given a low-confidence parse within the batch, when processing completes, then that candidate is flagged for manual review, not silently included or excluded.

### US-BATCH-003 — See batch progress and funnel result
As a TA Specialist
I want to see a live progress indicator and a funnel summary when a batch finishes
So that I understand how the pool narrowed down

Satisfies: FR-BATCH-003
Priority: P1

Acceptance Criteria:
- AC1 — Given an in-progress batch, when I view it, then I see a progress count (e.g. "182 / 300 processed").
- AC2 — Given a completed batch, when I view the summary, then I see a funnel like "300 uploaded → 218 Qualified → 87 Relevant → 32 Strong Match → Top 10 Shortlisted."

### US-BATCH-004 — Pause, resume, cancel a batch
As a TA Specialist
I want to pause or cancel a large batch job without losing progress already made
So that I can free up resources or fix a mistake mid-run

Satisfies: FR-BATCH-004
Priority: P2

Acceptance Criteria:
- AC1 — Given a running batch, when I pause it, then already-processed candidates remain available and processing halts cleanly.
- AC2 — Given a paused batch, when I resume it, then it continues from where it left off, not from the start.

### US-BATCH-005 — Background completion notification
As a TA Specialist
I want to be notified when a large batch finishes, even if I've switched tabs
So that I don't have to babysit the upload

Satisfies: FR-BATCH-005
Priority: P2

Acceptance Criteria:
- AC1 — Given a batch running in the background, when it completes, then I receive a browser notification I can click to jump straight to the results.
