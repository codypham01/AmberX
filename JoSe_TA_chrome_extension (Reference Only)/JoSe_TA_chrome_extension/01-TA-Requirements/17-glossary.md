# 17 — Glossary

| Term | Meaning |
|---|---|
| **JD** | Job Description — the source document defining a role's requirements. |
| **TA** | Talent Acquisition — the recruiting function/persona this product serves. |
| **Requisition (Req)** | A single open role being actively recruited for; the unit of work a JD, its criteria/weights, and its candidate pipeline attach to. |
| **Must-have / Nice-to-have** | Classification of a JD criterion: must-have gates a match (see BR-MATCH-01), nice-to-have contributes positively but is not disqualifying. |
| **Criteria & Weighting** | The recruiter-configurable set of scored factors for a JD and the % weight assigned to each, summing to 100%. |
| **Overall Match Score** | The 0–100% headline score for a candidate against a JD, always accompanied by a breakdown, Confidence Score, and Evidence Coverage. |
| **Confidence Score** | How much JoSe trusts a given Match Score, based on data completeness/consistency. |
| **Evidence Coverage** | The proportion of scored criteria backed by explicit CV-confirmed or verified evidence, as opposed to missing or inferred data. |
| **Explainability** | The requirement that every score be traceable to Criteria → Weight → Evidence, never a bare number. |
| **Why NOT** | The counterpart view to "why this candidate matches" — items the recruiter should validate before proceeding, framed as validation needs, not rejection verdicts. |
| **Provenance (CV-confirmed / Externally researched / AI inference)** | The three labels every fact shown to a recruiter must carry, so confirmed data is never visually confused with a guess. |
| **Unified Candidate Profile** | A single candidate record assembled by merging matches found across multiple sources (LinkedIn, ATS, uploaded CV, etc.), retaining links to every source record. |
| **Talent Market Map** | An estimated funnel (Potential → Highly Relevant → Strong Match → Interview-worthy → Top Tier) showing the addressable candidate pool for a JD within connected, authorized sources. |
| **JD Optimization** | AI-suggested adjustments to an overly restrictive JD, each with an estimated impact on candidate pool size; always recruiter-approved before taking effect. |
| **Ranking Engine** | The six-stage scoring pipeline: Hard Filter → Semantic Matching → Experience Matching → Industry Matching → Career Fit → Candidate Quality. |
| **Recruiter Copilot** | The proactive, dismissible "what should I do next" suggestion layer, derived from existing dashboard/feedback-loop data. |
| **AI Feedback Loop** | The mechanism by which recruiter decisions (shortlist/reject/override) inform re-ranking of the remaining pool for the same requisition. |
| **Human-in-the-loop (HITL)** | The guiding principle and control set ensuring the recruiter can see, override, and audit every AI output — AI never decides alone. |
| **Authorized/Connected Source** | A platform (LinkedIn, ATS, job board, internal DB) JoSe can read from because it is either an official API integration or a browser-assisted read within the recruiter's own authenticated session — never independent backend crawling using harvested credentials. See [04-Integration-Requirements](../04-Integration-Requirements). |
| **Batch Processing** | Uploading and running the full parse → dedup → match → rank → summarize pipeline over many CVs (hundreds+) in one action. |
| **Funnel** | The standard reporting shape for a requisition's progress: Total Candidates → Qualified → Relevant → Strong Match → Shortlisted. |
