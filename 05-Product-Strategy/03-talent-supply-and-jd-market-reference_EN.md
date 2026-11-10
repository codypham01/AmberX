# 03 — Market Reference: Talent Supply by Region & How to Write a JD

> English version of [03-talent-supply-and-jd-market-reference.md](03-talent-supply-and-jd-market-reference.md) (Vietnamese). Both versions carry the same content.

## 1. Purpose

Summarizes external research as **context** for the talent-supply and JD-effectiveness analytics in [`02-BA-Specification/14`](../02-BA-Specification/14-talent-supply-and-jd-effectiveness-spec.md). This document answers four questions:

1. For each kind of job, in which region, city, or country are candidates usually concentrated?
2. Which jobs are easy to fill, and which are hard?
3. Is candidate supply rising or falling?
4. How should a JD be written to get many (or few) candidates?

> **How to use this document:** external figures are for orientation only and do not replace the organization's own data. In the product, these figures sit in the "External market" block, always with source and period, and are not blended into formulas computed on internal data (spec 14 §10). AmberX does **not** crawl job boards to get them. This is the boundary settled in [00 §4](00-strategic-direction-decision-log_EN.md).

Compiled: 2026-11-09. Reliability of each source:

| Level | Meaning |
|---|---|
| 🟢 Platform data | A job board's or platform's own report, based on its postings. Reliable within that platform, not the whole market |
| 🟡 Research / survey | Peer-reviewed academic research, or a survey of job seekers (self-reported) |
| 🔴 Secondary | A blog or aggregator quoting another source. **Check the original** before entering it into `market_benchmark` |

## 2. Where candidates are — by region / city / country

### 2.1 Vietnam: concentration by city

| Indicator | Value | Period | Source | Reliability |
|---|---|---|---|---|
| Share of IT developers by city | HCMC ~59%, Ha Noi ~35%, Da Nang ~4% | 2024–2025 | [TopDev Vietnam IT Market Report 2024–2025](https://shiftasia.com/wp-content/uploads/2024/12/TopDev_VietnamITMarketReport2024_2025_VietnamITTechTalentLandscape.pdf) | 🟢 (the PDF extraction was partly broken; re-check against the original) |
| Same, previous period | HCMC ~56.7%, Ha Noi ~33.8%; over 90% in the 2 big cities | 2023 | [TopDev Vietnam Tech Talents Report 2023](https://topdev.vn/TopDev_VietnamITMarketReport2023_VietnamTechTalentsReport.pdf) | 🟢 |
| Hiring-demand index: Ha Noi overtakes HCMC | Ha Noi 130.8 points; nationwide 125.5 | Q2/2026 | [VietnamWorks — Q2/2026 report](https://www.vietnamworks.com/hrinsider/bao-cao-thi-truong-tuyen-dung-q2-2026-vietnamworks.html) | 🟢 |
| Ha Noi leads in postings, HCMC recovers faster | Nationwide 122.3 points (+5.4% vs Q1/2025) | Q1/2026 | [VietnamWorks — Q1/2026 report](https://www.vietnamworks.com/hrinsider/bao-cao-thi-truong-tuyen-dung-viet-nam-quy-1-2026.html) | 🟢 (based on postings from over 19,000 businesses) |
| Da Nang | No separate index found in the reports above | — | — | — |

**How to read the figures:**
- For **technology and highly specialized jobs** (SAP, IT): candidates are very strongly concentrated in HCMC and Ha Noi. Hiring in Da Nang or another province usually relies on **candidates willing to relocate** or on **remote work**. This is why spec 14 tracks "Relocatable supply" separately.
- **Demand** (postings) and **supply** (candidates) are two different things: Ha Noi having the most postings does not mean it has the most candidates for your job.

### 2.2 Data trap: the 2025 provincial merger

From 1 July 2025, Vietnam has 34 first-level units (Resolution 202/2025/QH15) and the district level is abolished. HCMC absorbed Binh Duong and Ba Ria–Vung Tau; Da Nang absorbed Quang Nam ([Vietnam Briefing](https://www.vietnam-briefing.com/news/vietnams-government-introduces-official-plan-for-provincial-mergers.html), [Tuoi Tre News](https://news.tuoitre.vn/legislature-approves-mergers-to-reduce-vietnams-cities-provinces-to-34-103250612173225559.htm)).

Consequences for analytics:
- Comparing "HCMC candidate supply" before and after July 2025 without conversion shows a false jump, because the Binh Duong share has been added.
- CVs will keep saying "Bình Dương", "Quảng Nam", "Quận 1" for years.
- That is why spec 14 §4.1 requires the `location_reference` table to have `legacy_units`, and rule LOC-2 (one taxonomy for both compared periods).

### 2.3 Outside Vietnam

No reliable reference source was found for other markets (Singapore, Thailand, Malaysia) in this round of research. When the organization hires in those countries, an admin enters benchmarks into `market_benchmark` with their source.

## 3. Which jobs are easy or hard to fill, and rising or falling

### 3.1 Vietnam market signals 2026

| Sector | Signal | Period | Source | Reliability |
|---|---|---|---|---|
| Accounting / Audit | Demand +56.7% year on year (the strongest rise) | Q2/2026 | [Navigos — VietnamWorks Q2/2026](https://www.navigosgroup.com/news/vietnamworks-releases-the-q2-2026-hiring-market-report/) | 🟢 |
| Architecture / Construction | ~+42% year on year; led Q1 growth (+28.7%) | Q1–Q2/2026 | Navigos Q2/2026; VietnamWorks Q1/2026 | 🟢 |
| Business / Sales | One of the three groups driving nationwide demand | Q2/2026 | Navigos Q2/2026 | 🟢 |
| Marketing / Advertising / Communications | Demand fell the most, but **competition among candidates is the fiercest**: many job seekers, few postings | Q1–Q2/2026 | Navigos Q2/2026 | 🟢 |
| IT / Telecom | Demand down year on year in Q1/2026; 4th in Ha Noi in Q2 | Q1–Q2/2026 | [Navigos Q1/2026](https://www.navigosgroup.com/news/vietnamworks-releases-the-q1-2026-hiring-market-report/), VietnamWorks Q2/2026 | 🟢 |
| Manufacturing / Engineering (FDI) | Hiring orders up ~70% year on year in H1/2026 | H1/2026 | [InvestVietnam blog](https://blog.investvietnam.co/vietnam-recruitment-trends-h1-2026-market-outlook/); FDI context: [The Investor](https://theinvestor.vn/fdi-shaping-vietnams-labor-market-in-2026-expert-d18570.html) | 🔴 |
| Candidates actively looking | 42% of candidates are actively looking for a new job | 2026 | Navigos survey | 🟡 |

### 3.2 How to read "easy / hard to fill"

From the recruiter's point of view, "easy to fill" means **many qualified candidates per position**, not just many CVs. From the signals above:

| Market type | 2026 example | Consequence for the recruiter |
|---|---|---|
| Low demand, plenty of supply | Marketing / communications | Many CVs come easily; the hard part is **screening**. AmberX saves a lot of time, but the per-CV AI cost is high. Write a tighter JD |
| Fast-rising demand | Accounting, construction, FDI manufacturing | Competition for candidates → time-to-hire and offer-decline rates rise. The JD should state salary and work mode clearly |
| Narrow specialty, supply concentrated in 2 cities | SAP / specialized IT | Hard to fill in the sense of a thin pool; hiring outside HCMC / Ha Noi relies almost entirely on relocating or remote candidates |

Spec 14 §6 turns this into the **Hiring Difficulty Index**, computed on the organization's own data. The index is split into 4 components to show *why* a job is hard: thin supply, a requirement bar that is too strict, slowness, or offer declines.

## 4. How to write a JD to get many / few candidates

### 4.1 External evidence

| JD factor | Effect on candidate numbers | Source | Reliability |
|---|---|---|---|
| **Stating salary** | 91% of respondents (US) say a salary range in the posting affects their decision to apply | LinkedIn survey, via [Search Engine Journal](https://www.searchenginejournal.com/linkedin-data-91-of-applicants-want-salary-range-in-job-posting/479267/) | 🟡 (self-reported) |
| Stating salary | The share of Indeed postings with salary doubled within a few years, even where not required | [Money.com on Indeed Hiring Lab](https://money.com/job-posts-include-salary-ranges-indeed) | 🟢 |
| Stating salary | "Postings with salary get 40–75% more applications" | Blog quoting Indeed; original not found | 🔴 do not use as a benchmark |
| **Remote / flexible** | In the US in 2022, remote jobs were ~20% of postings but received ~50% of applications | LinkedIn Global Talent Trends, via [CNBC](https://www.cnbc.com/2022/11/02/is-the-era-of-flexible-working-over-linkedin-data-shows-it-might-be-.html), [Fortune](https://fortune.com/2024/01/29/remote-jobs-scarce-many-applications-labor-market-linkedin-report/) | 🟢 (US market) |
| **JD length** | Short JDs get a higher application rate than long ones, but the difference is small | LinkedIn 2018 research, via [HeroHunt](https://www.herohunt.ai/job-posting-checker/) | 🔴 |
| **Gendered wording** | JDs with many "masculine" words (competitive, aggressive, dominant…) make women find the job less appealing, through a feeling of "not belonging" | Gaucher, Friesen & Kay (2011), *Journal of Personality and Social Psychology* 101(1) — [Duke Fuqua](https://www.fuqua.duke.edu/duke-fuqua-insights/employment-ad-gender-roles) | 🟡 (peer-reviewed) |
| **Long requirement lists** | May stop some candidates from applying when they don't meet 100% | Tara Mohr (HBR, 2014), found only through secondary citations | 🔴 read the original |

### 4.2 Vietnamese law: what must NOT be written

- The Labor Code 2019 prohibits discrimination in employment (Article 8; definition in Article 3(8)). A posting saying "men under 30 only" for a role with no specific requirement shows signs of a violation ([Thư viện Pháp luật](https://thuvienphapluat.vn/lao-dong-tien-luong/phan-biet-doi-xu-trong-lao-dong-co-bi-cam-trong-cong-ty-khong-20243.html), [Luật Minh Khuê](https://luatminhkhue.vn/muc-phat-khi-phan-biet-tuyen-dung-lao-dong.aspx)).
- **The penalty is not settled:** sources cite either Decree 12/2022/NĐ-CP or Decree 125/2021/NĐ-CP (gender equality). Legal must check the original texts before any penalty amount enters the product. That is why spec 14 JC-1 cites only Labor Code Article 8 and no penalty amount.
- This is why spec 14 treats phrases about age, gender, appearance, marital status, and place of origin as **compliance errors to fix**, not as "levers to increase candidate numbers".

### 4.3 JD writing guide (for recruiters)

| Goal | Do | Avoid |
|---|---|---|
| **More qualified candidates** | State a salary range; state the work mode (onsite / hybrid / remote) and location clearly; keep *mandatory* requirements to what is really needed (about ≤5) and put the rest as *preferred*; a short title using the job name the market commonly uses; a concrete description of the work (projects, responsibilities) | Writing "salary negotiable"; listing 10–15 mandatory requirements; asking for years of experience that don't match the level (Junior asking for 5 years) |
| **Fewer irrelevant CVs** (lower screening cost) | State the 2–3 real knock-out requirements (e.g. "S/4HANA required"); state the location and whether relocation is supported; describe seniority through concrete responsibilities | Generic titles ("IT Specialist"); a JD so short it doesn't say what the job does |
| **Lawful and fair** | Describe the competencies the job needs | Limits on age, gender, appearance, marital status, place of origin / household registration, health not tied to the duties |

**Important for AmberX:** more candidates is not always better. AmberX's scoring cost grows with the number of CVs, so the JD's goal is **more qualified candidates**, not more CVs. That is why spec 14 (JE-4) shows qualified candidates in the first 14 days (Q14) with the same prominence as CVs received (A14).

## 5. Uncertainties to check before use

| # | Item | Action |
|---|---|---|
| 1 | TopDev 2024–2025 figures (59/35/4) come from a broken PDF extraction | Download TopDev's original PDF and compare |
| 2 | No separate figures for Da Nang or markets outside Vietnam | Find regional reports, or wait for internal data |
| 3 | "40–75% more applications with salary" and "100% qualified" (Mohr) only have secondary sources | Don't enter them into `market_benchmark` until the original is read |
| 4 | The penalty decree for recruitment discrimination (12/2022 or 125/2021) | Legal to confirm |
| 5 | Most evidence on JD writing comes from the US market | Verify with internal data (spec 14 §8) once there are enough requisitions |

## 6. Related

- [`02-BA-Specification/14-talent-supply-and-jd-effectiveness-spec.md`](../02-BA-Specification/14-talent-supply-and-jd-effectiveness-spec.md): formulas, data, display rules
- [`03-Workflows/05-talent-supply-and-jd-check-workflow.md`](../03-Workflows/05-talent-supply-and-jd-check-workflow.md): operating flow
- [00-strategic-direction-decision-log_EN.md](00-strategic-direction-decision-log_EN.md) §9: why this feature does not break the "no sourcing" decision
- CV side (which CVs go with offers): [04-cv-signals-and-offer-reference_EN.md](04-cv-signals-and-offer-reference_EN.md)
