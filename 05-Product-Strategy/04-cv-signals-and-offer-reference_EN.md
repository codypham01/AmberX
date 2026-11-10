# 04 — Reference: How CVs That Get / Don't Get Offers Are Written

> English version of [04-cv-signals-and-offer-reference.md](04-cv-signals-and-offer-reference.md) (Vietnamese). Both versions carry the same content.

## 1. Purpose

Summarizes external research as **context** for the "CV signals ↔ hiring outcome" analytics in [`02-BA-Specification/15`](../02-BA-Specification/15-cv-signals-and-hiring-outcome-spec.md). It answers three questions:

1. How should a CV be written to be more likely invited to interview and offered a job?
2. How are CVs that tend to be rejected written?
3. Of those factors, which **reflect real ability**, and which are only **how the reader reacts** (and may be bias)?

> **How to use this document:** an offer is a human decision made after interviews. A well-written CV usually belongs to a strong candidate, so "CVs like X get more offers" mostly measures ability, not writing. That is why spec 15 always compares **within the same score band** (score-adjusted lift). Every result is an association, not a cause. AmberX does **not** use these signals to add or subtract points automatically.

Compiled: 2026-11-09. Reliability levels as in [03](03-talent-supply-and-jd-market-reference_EN.md): 🟢 platform data · 🟡 peer-reviewed research / survey · 🔴 secondary, check the original.

## 2. External evidence

### 2.1 What increases the chances

| CV factor | Effect | Source | Reliability |
|---|---|---|---|
| **No spelling errors** | Many errors lowered the probability of an interview invitation by 18.5 percentage points; even a few errors lowered it by 7.3 points. About half of the penalty comes from recruiters inferring the candidate is less careful and less able | Sterkens et al., "Costly Mistakes" ([IZA DP 14614](https://iza.org/publications/dp/14614/imprint)), experiment with 445 real recruiters | 🟡 (scenario experiment, not real hiring) |
| **Clear, scannable layout** | The first read averages ~7.4 seconds, focused on job titles and section headers. Cluttered layouts, multiple columns, and long sentences were read less well | Ladders eye-tracking 2018, via [HR Dive](https://www.hrdive.com/news/eye-tracking-study-shows-recruiters-look-at-resumes-for-7-seconds/) | 🔴 (thinly published method) |
| **Written for the specific role** (title, skills matching the JD) | Many blogs report higher response rates when a CV is "tailored" to each JD, but the figures vary very widely | Blog roundups, e.g. [scale.jobs](https://blog.scale.jobs/resume-changes-that-improve-callback-rates-fast), [Mirrai Careers](https://mirrai-career.pages.dev/insights/how-to-make-a-resume) | 🔴 do not use as a benchmark |
| **Achievements with numbers** | Consistently cited as positive ("cut downtime 18%" rather than "responsible for maintenance"). No controlled study found | As above; advice article on [VnExpress](https://vnexpress.net/loi-thuong-gap-trong-cv-xin-viec-4270845.html) | 🔴 |
| **Explaining a gap** | An explained gap got more responses than an unexplained one (e.g. 25.6% vs 23.3% in one experiment). Writing years worked instead of dates helped people returning to work after childcare get more callbacks | Namingit ([ASHEcon 2018](https://ashecon.confex.com/ashecon/2018/webprogram/Paper5280.html)); Kristal et al., field experiment N = 9,022 ([Exeter](https://news-archive.exeter.ac.uk/2022/december/articles/modifiedcvscanhelpworking.html)) | 🟡 |

### 2.2 What lowers the chances, but SHOULD NOT matter

| Factor | Evidence | Source | How AmberX handles it |
|---|---|---|---|
| **Candidate name** | CVs with "White" names got 50% more callbacks than the same CVs with "African-American" names | Bertrand & Mullainathan (2004), *American Economic Review* ([NBER w9873](https://nber.org/system/files/working_papers/w9873/w9873.pdf)) | The name is replaced by a `CAND-…` code before the AI reads it |
| **Photo** | The attractiveness effect is small (~6 percentage points), but a photo reveals ethnicity and religion (e.g. a headscarf) and causes large gaps | Studies in Germany, the Netherlands, Spain ([UPF 2024](https://repositori.upf.edu/server/api/core/bitstreams/8fa06109-a998-46fd-890d-2afa1cb02bcc/content)); method caveat: [Rich](https://researchportal.port.ac.uk/en/publications/do-photos-help-or-hinder-field-experiments-of-discrimination/) | The photo is removed at the Privacy Gate; only "photo present" is recorded, for the fairness check |
| **Long gap** | The likelihood of a callback drops sharply over the first 8 months of unemployment | Kroft, Lange & Notowidigdo (2013), *Quarterly Journal of Economics*; original not opened in this round 🟡 | Used only in the bias-check panel; never advice to subtract points |
| **Well-known employer / school** | Valued by readers even though it doesn't directly reflect ability (blogs, a small interviewing.io study) | via [Mirrai Careers](https://mirrai-career.pages.dev/insights/how-to-make-a-resume) | A "proxy" signal, shown only in the bias-check panel |

**Main lesson:** many of the factors that make a CV "not get a call" are actually **reader bias**, not ability. That is why spec 15 separates the "proxy" signal group and uses it only to detect bias (§7), never to advise candidates or to score.

### 2.3 Vietnam context

No survey of Vietnamese recruiters with concrete figures on CVs was found. Advice articles from [TopCV](https://www.topcv.vn/bang-kiem-tra-loi-cv), [VietnamWorks](https://www.vietnamworks.com/hrinsider/vi-sao-nha-tuyen-dung-khong-chon-ban.html), and [VnExpress](https://vnexpress.net/bon-loi-khi-viet-cv-4437822.html) repeat the same points as international research: one CV for every role, a generic career objective, listing duties without results, overly elaborate CV templates. **Profile photos** remain disputed; VietnamWorks argues a photo builds rapport. 🔴 (advice, no figures)

## 3. For AmberX: how a CV should be written to be scored on real ability

This section is not external research but **how AmberX scores** ([spec 03](../02-BA-Specification/03-scoring-and-weighting-engine-spec.md)). It explains why two CVs with the same ability can get different scores:

| What the CV says | AmberX reads it as | Criterion score |
|---|---|---|
| "7 years implementing SAP EAM, 3 S/4HANA projects" | `cv_explicit`, matched | 100 |
| Only the title "SAP Consultant", no module named | `ai_inferred` | At most 70 |
| Not mentioned | `unknown` | 50 (neutral, excluded from evidence coverage) |
| Stated, but below the requirement | `partially_matched` | 40–80 |

So, for recruiters: a strong candidate who writes a vague CV gets **low evidence coverage** and **low confidence**, not a score of 0. The Why NOT screen says "needs validation", not "does not meet". Ask the candidate rather than rejecting them.

## 4. Summary: which CVs do / don't get offers

| Usually goes with **an offer** | Usually goes with **no offer** | Should not matter (but often does) |
|---|---|---|
| Years, tools, modules, certifications stated clearly (direct evidence) | Skills only listed, not tied to any project | Name, photo, age, gender, place of origin |
| Achievements with numbers | Generic description of duties | Career gaps (childcare, illness, service) |
| Title and recent experience match the role | One CV used for every role | "Well-known" employer / school names |
| Standard layout, consistent dates | Many spelling errors, overlapping dates | CV language different from the JD (when the job doesn't require that language) |

The third column is the **recruiter's** job, not the candidate's. Spec 15 §7 checks whether, at equal score, these factors change the interview or offer rate in your own organization.

## 5. Uncertainties

| # | Item | Action |
|---|---|---|
| 1 | "Tailoring a CV gives X times more responses" figures only have blog sources | Don't enter them into `market_benchmark` |
| 2 | Ladders' 7.4 seconds has a thinly published method | Use only as an illustration |
| 3 | The spelling-error study is a scenario experiment in Belgium, in Dutch | Don't extrapolate to Vietnamese CVs; spec 15 defers the spelling-error signal to P2 |
| 4 | Almost no research measures **offers**; most measures **interview invitations** | Internal data (spec 15 §5) is the only source for offers |
| 5 | No Vietnamese survey with figures yet | Look for TopCV / VietnamWorks reports with a CV statistics section |

## 6. Related

- [`02-BA-Specification/15-cv-signals-and-hiring-outcome-spec.md`](../02-BA-Specification/15-cv-signals-and-hiring-outcome-spec.md): signal definitions, formulas, display rules
- [`03-Workflows/06-cv-signals-and-outcome-workflow.md`](../03-Workflows/06-cv-signals-and-outcome-workflow.md): operating flow
- [03-talent-supply-and-jd-market-reference_EN.md](03-talent-supply-and-jd-market-reference_EN.md): the JD side and talent supply by region
- [00-strategic-direction-decision-log_EN.md](00-strategic-direction-decision-log_EN.md) §10: why this feature is not used for scoring
