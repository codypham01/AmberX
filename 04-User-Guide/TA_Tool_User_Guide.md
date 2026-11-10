# TA Candidate Scoring & Analytics Tool

## User Guide for Recruiters

**Version 1.0 — Single-user MVP** · For: whoever is running screening today, on one account with full access

> **Single-user MVP note:** this build runs on one account — there's no separate "administrator" to escalate to. Every setting mentioned in this guide (privacy rules, scoring templates, AI configuration) is something **you** configure yourself, in the same account you screen with. Multi-account roles and team visibility are a later phase, not a missing feature.

---

# 1. What this tool does

You upload **one Job Description** and **as many CVs as you like**. The tool reads every CV, compares it against the criteria you set, and gives each candidate a score you can explain — with the evidence behind it.

It also keeps a record of everything you screen, so you get performance reports without filling in a spreadsheet.

**Two things to understand before you start:**

**You always decide.** The tool scores and ranks. It never shortlists, rejects, or hides a candidate on its own. Nothing happens to a candidate without you clicking something.

**The AI never sees who the candidate is.** Before any analysis, the tool removes names, photos, contact details, addresses, ID numbers and dates of birth. The AI evaluates "Candidate CAND-000412" on skills and experience alone. You still see the real person; the AI does not.

---

# 2. The five-minute version

```text
1.  Create a requisition and upload the JD          (once per role)
2.  Check the criteria and set the weights          (must total 100%)
3.  Add CVs - one, many, a folder, or a ZIP
4.  Run the analysis
5.  Review the ranked list and decide
```

Then, as the process moves on, record what happened — interview, offer, hired. That is what turns your daily work into the reports in section 9.

---

# 3. Step 1 — Create the requisition and upload the JD

| Do this | Notes |
|---|---|
| Click **New requisition** | Fill in title, department, location, seniority |
| Upload the JD, **or** paste the text | One JD per requisition — PDF, DOC, DOCX, TXT or XLSX |
| Wait a few seconds | The tool reads the JD and pulls out the requirements |

**You only do this once per role.** Every CV you add later — today or next month — is compared against this same JD. You never re-upload it.

If you select more than one file, the tool will ask you which one is the JD. It will not guess.

### The JD Check

Right after the JD is read, a **JD Check** panel lists anything worth fixing before you post the job:

| You may see | What to do |
|---|---|
| ⛔ **Possibly discriminatory wording** — an age limit, a gender preference, "good appearance", marital status, hometown / household registration | Remove it. If it truly is a job-specific requirement, keep it and write the reason — the reason is recorded |
| ⚠ Too many mandatory requirements | Move the nice-to-haves to "preferred"; a long mandatory list shrinks the pool of qualified people |
| ⚠ Work mode or location not stated | Say onsite / hybrid / remote and where — candidates elsewhere cannot tell if they may apply |
| ⚠ Your scoring has a mandatory rule the JD never mentions | Add it to the JD so candidates know |
| ℹ Salary not stated | Consider adding a range. Once you have history, the tool shows how your JDs with a salary performed |

The JD Check is advice. It never blocks you and never edits your JD.

**Also record:** the date the job was posted, where you posted it, and whether the CVs you will upload are **all** applicants or a pre-selected few. These three answers are what make the "Talent supply" report possible later — they can't be filled in afterwards.

---

# 4. Step 2 — Set your criteria and weights

The tool proposes criteria from the JD. Your job is to check them and decide what matters most.

| Do this | Why |
|---|---|
| Review the proposed criteria | The AI read the JD; you know the role |
| Add, remove or rename criteria | Nothing is fixed |
| Mark each as **Mandatory**, **Preferred** or **Optional** | Mandatory criteria get special treatment |
| Set the weights | **They must total exactly 100%** — you cannot continue until they do |
| Set what happens if a mandatory requirement is missed | Reject · Penalty · Warning only |

**Example**

```text
Relevant Experience    30%      Mandatory:  5+ years SAP     -> Penalty 15%
Technical Skills       25%      Mandatory:  S/4HANA          -> Reject
Industry Experience    15%      Mandatory:  English          -> Warning only
Education              10%
Certification          10%
Location                5%
Soft Skills             5%
                      ----
                      100%
```

**Tip:** You can change weights later at any time. The tool recalculates all your candidates instantly — and it costs nothing, because it reuses the analysis it already has.

---

# 5. Step 3 — Add CVs

Four ways, all available at any time:

| Mode | How | Use when |
|---|---|---|
| **Single** | Pick or drag one file | One CV arrived by email |
| **Mass** | Select many files at once | A batch from your inbox |
| **Folder** | Choose or drag a whole folder | Your folder for this role or client |
| **ZIP** | Upload a `.zip` | A client sent a zipped pack |

**Accepted:** PDF (including scanned), DOCX, DOC, TXT, and photos of CVs (JPG/PNG).
**Not accepted:** password-protected files, ZIPs inside ZIPs, and spreadsheets — a spreadsheet is a candidate list, not a CV.

### What you will see before anything uploads

```text
312 files found
287 CVs queued
 25 skipped     18 unsupported format
                 5 system files (.DS_Store, ~$ lock files)
                 2 empty files
```

Check this summary and confirm. Nothing is uploaded until you do, and nothing is ever skipped without telling you.

**Good to know:**
- Subfolders are included automatically.
- The same CV twice (`CV.pdf` and `CV(1).pdf`) counts as one candidate.
- You can close your browser — large uploads continue and resume if your connection drops.
- You can add more CVs to a role that already has scored candidates. They just join the ranking.

---

# 6. Step 4 — The privacy check

This happens automatically. You do not have to do anything — but it is worth knowing what it does.

**Removed before the AI sees anything:**

| Removed | Kept |
|---|---|
| Name → replaced with `CAND-000412` | Skills and technical skills |
| Email, phone, messaging IDs | Work experience and job history |
| Street address → kept as city and country only | Education and certifications |
| LinkedIn, Facebook and other profile links | Languages |
| Photograph | Years of experience |
| Date of birth and age | City and country |
| Passport, national ID, tax ID, bank details | Professional achievements |
| Gender, marital status, religion, health | |

**Want to see it?** Open **Privacy preview** on any candidate. You get a side-by-side view of the original and exactly what will be sent to the AI. It is the real thing, not an example.

### If a candidate is blocked

Occasionally a CV cannot be fully cleaned — usually an ID number in an unusual format. That candidate is marked **Privacy blocked** and is not analyzed. The rest of your batch carries on normally.

You can exclude the candidate, fix the source document and re-upload, or review the detection rules yourself in Privacy Configuration.

---

# 7. Step 5 — Run the analysis

| If you have | Do this | Expect |
|---|---|---|
| One candidate | Open them, click **Analyze** | A few seconds |
| Many candidates | Click **Analyze all** | Minutes — you will see an estimate first |

For a batch you get a cost and time estimate before you confirm. Once it is running you can close the browser; you will be notified when it finishes.

**When it completes:**

```text
287 CVs submitted
    279 scored
      4 privacy blocked
      3 could not be read (image-only PDF)
      1 analysis failed
```

Anything that failed stays visible with the reason and a retry button. Nothing disappears quietly.

---

# 8. Step 6 — Read the results

Every candidate shows **four numbers together**. Reading only the first one is the most common mistake.

| What you see | What it means |
|---|---|
| **86 / 100 · Strong Match** | The weighted score against your criteria |
| **Confidence: High (84)** | How complete and reliable the underlying data was |
| **Evidence coverage: 83%** | How much came from the CV itself rather than being inferred |
| **⚠ Mandatory: warning** | A must-have could not be confirmed |

**Why this matters:** a candidate scoring 91 with 60% coverage is *less* proven than one scoring 89 with 96% coverage. The first has a thinner CV, not a stronger profile.

### The score breakdown

Click any score to see how it was built:

```text
Relevant Experience   93 x 30%  = 27.90   "7 years SAP delivery, 3 projects"
Technical Skills      92 x 25%  = 23.00   "S/4HANA EAM implementation 2021-2024"
Industry Experience   87 x 15%  = 13.05   "manufacturing client"
Education             90 x 10%  =  9.00   "BSc Information Systems"
Certification         70 x 10%  =  7.00   inferred only - capped
Location              80 x  5%  =  4.00   Ho Chi Minh City
Soft Skills           50 x  5%  =  2.50   not stated
                                 ------
                                  86.45
```

Every line shows the quote it came from. If a hiring manager asks "why this person?", the answer is on the screen.

### Three labels to watch

| Label | Meaning | How to treat it |
|---|---|---|
| **From CV** | Stated in the candidate's own document | Solid |
| **AI inferred** | The AI concluded it; the basis is shown | Verify in a screening call |
| **Not stated** | Not in the CV | Something to ask about — **not** a negative |

**Missing information is never counted against a candidate.** A blank is a question, not a fault.

### "Why NOT this candidate"

Next to the positive summary is a "Why NOT" view, deliberately given equal prominence. Read it before you decide — it is there to stop a high score going unchallenged.

It lists two kinds of item:
- **To validate** — "Notice period not stated — confirm with candidate"
- **Concern** — "No regulated-industry experience found"

---

# 9. Step 7 — Compare and decide

| Action | What happens |
|---|---|
| **Sort and filter** | Changes the list order only — never a score |
| **Compare** | Put 2–5 candidates side by side |
| **Shortlist** | Records your decision |
| **Reject** | Asks for a reason — this feeds your reports |
| **Override score** | You set your own number; a reason is required |
| **Add note** | Visible to you; shared with teammates once multi-user is enabled |

**About overrides:** your number replaces the AI's in the ranking, but the original stays visible underneath. Nothing is overwritten, and every override is logged.

**Bulk actions** always tell you exactly how many candidates they will affect before anything happens.

### Changing your mind about the criteria

Reviewing real candidates is often when you realise a weight is wrong. Change it — the tool marks affected scores as **out of date** and recalculates on request. Scores are never silently changed behind your back.

---

# 10. Step 8 — Record what happened

This is the step people forget, and it is the one that makes the reports work.

```text
Shortlisted  ->  Interviewed  ->  Offered  ->  Accepted  ->  Onboarded
```

The tool records CV received and screened by itself. **The rest is up to you** — either entered here or imported from your ATS.

**If you skip this, your funnel stops at "shortlisted"** and you will have no interview conversion, no offer acceptance rate, no onboarding rate and no time-to-hire. Missing outcomes are shown as "not recorded" — the tool never guesses.

---

# 11. Step 9 — Your reports

Same data, four time windows:

| Report | For | Shows |
|---|---|---|
| **Daily** | Your day | What is waiting for review, new strong matches, anything that failed |
| **Weekly** | Your week | Funnel, shortlist rate, conversion, time-to-screen, where the bottleneck is |
| **Monthly** | Your month | Full funnel, quality, efficiency, specialization, regional performance |
| **Annual** | Your year | Yearly trends, best months and regions, top categories, model accuracy |

*(Once teammates are added, Weekly gains a team view, Monthly a manager/HR view, and Annual a leadership view — the report content doesn't change, only who else sees it.)*

Filter by date, department, position, category, industry, region, candidate status or score range. In this single-user MVP you see everything you've screened — role-based filtering activates once teammates are added.

**Reading rates correctly:**
- Every rate names its denominator — "Onboarding rate (of accepted offers): 80%".
- Every rate shows its counts. 82% from 11 offers is not 82% from 400.
- Month-on-month changes are in **percentage points** — 72% to 80% is **+8 points**.
- Small samples are flagged. Daily figures are counts only, never rates — one day is too few people to draw a rate from.

**Export** to PDF, Excel or CSV. Every export is logged. (Role-based export limits apply once teammates are added.)

### Talent supply — where your candidates are, and how hard a job is

Once you have screened a few requisitions in the same job category, the **Talent supply** page answers:

| Question | What you see |
|---|---|
| Where do candidates for this job live? | Candidates and **qualified** candidates by country, region and city — plus how many from elsewhere said in their CV they would relocate |
| Is this job easy or hard to fill? | A difficulty score (Easy / Moderate / Hard) **with the reasons**: few qualified per job, slow to reach 5 qualified, many failing the mandatory bar, or offers declined |
| Is supply rising or falling? | Candidates per open job per month, compared with the previous three months |
| How did my JD wording do? | For JDs in the same category: applicants and qualified applicants in the first 14 days, by salary stated or not, number of mandatory requirements, and so on |

Read it carefully:
- These numbers are **your organization's** candidates, not the whole market. Market figures from published reports appear in a separate box with their source and date.
- More CVs is not the goal — **more qualified** CVs is. Every CV costs screening time and AI cost.
- JD comparisons show association, not proof. Small groups say "insufficient data".
- Cities are grouped on Vietnam's current provinces (after the July 2025 merger), so "Bình Dương" counts under Ho Chi Minh City. Very small groups are hidden to protect privacy.

### CV signals — which CVs go with offers

The **CV signals** page shows, for one job category, how the way CVs are written relates to who got an interview and an offer in your organization:

| Column | Meaning |
|---|---|
| With / Without | Offer rate (or interview rate) for candidates whose CV has the signal, and for those whose CV doesn't. Examples: at least 3 results with numbers, skills shown inside project descriptions, a title that matches the job |
| Raw lift | With ÷ without |
| **At equal score** | The same comparison among candidates with the **same score band**. This is the column to read |
| n | How many candidates are in each group |

How to read it:
- A large raw lift that disappears "at equal score" means the score already explains it: good CVs simply belong to stronger candidates.
- A **content** signal that still differs at equal score (for example measured results) suggests your interviewers value something your criteria don't capture. You may add or re-weight a criterion yourself; nothing changes automatically.
- A **presentation** signal that still differs at equal score (for example CV length) suggests people may be reacting to how a CV looks rather than what it says.
- Offers are rare, so expect "insufficient data" for the first months.

The **fairness tab** (admin) checks signals that should not matter: employment gaps, a removed photo, a well-known employer or school. If candidates with one of these advance clearly less often at equal score, it is shown as a finding to review your interview practice. It is never advice to penalize anyone.

This page never changes a candidate's score and never shows a "CV quality score" for a person.

---

# 12. Common messages

| Message | What it means | What to do |
|---|---|---|
| **Weights must total 100%** | The gap is shown next to it | Adjust and save |
| **Privacy blocked** | Sensitive data could not be fully removed | Exclude, fix the file, or review detection rules in Privacy Configuration |
| **Needs review** | A field could not be read confidently | Confirm it against the original CV |
| **Could not read this file** | Image-only PDF, or a damaged file | Re-save as PDF or type the key details |
| **Password-protected document** | The tool never opens protected files | Remove the password and re-upload |
| **Score out of date** | You changed the criteria | Click recalculate |
| **Throttled by provider** | The AI service is busy | Nothing — it continues on its own |
| **25 files skipped** | Unsupported or system files | Open the list to check nothing important was missed |

---

# 13. What this tool will never do

| Never | Why it matters |
|---|---|
| Reject or hide a candidate by itself | Every decision is yours and is recorded |
| Send a name, photo, ID number or contact detail to the AI | The AI judges qualifications, not identity |
| Search social networks or the internet for a candidate | It only reads what you upload. The talent supply report is also built only from CVs you received |
| Use hometown or household registration for scoring or statistics | Only the current city of residence (generalized) is kept |
| Score a CV on how it is written, or rate a person's "CV quality" | CV signals are shown only as group statistics and never change a score |
| Post or message anyone on your behalf | It is read-only towards the outside world |
| Score anyone on age, gender, marital status, religion, ethnicity or health | These cannot even be set up as criteria |
| Show a score without letting you see how it was built | Every number opens into its evidence |
| Penalise a candidate for information that is simply missing | A blank is a question, not a fault |

---

# 14. Quick answers

**Do I upload the JD again for each CV?**
No. Once per role. Every CV you add is compared against it.

**Can I add CVs after I have already scored some?**
Yes, at any time. They are scored on the same criteria and join the ranking.

**Does changing weights cost anything or take long?**
No and no. It reuses the existing analysis and recalculates in seconds.

**Can I use the same candidate for another role?**
Today, upload their CV to the other requisition. Reusing a candidate across roles without re-uploading is planned.

**Why did two candidates with the same score rank differently?**
Ties are broken by evidence coverage, then confidence, then mandatory status.

**Someone failed a mandatory requirement but is still in my list. Why?**
Nothing is hidden from you. Their score is capped and the failure is shown — if you later relax that requirement, you can still see how strong they were.

**Is anyone else seeing this data?**
Not in this single-user MVP — it's one account. Every time you view a candidate's real identity, it's logged to your own audit trail. Once teammates are added, they'll see scores and evidence with the candidate shown as `CAND-000412` unless their role permits identity access — and every identity view stays logged, same as now.

**Where do the report numbers come from?**
Your own screening records — never a separate count. Any figure can be clicked to reach the candidates behind it.

---

*Privacy settings, scoring templates, and AI configuration are yours to set in this single-user MVP — there's no separate administrator to ask. Find them under Configuration in the app.*
