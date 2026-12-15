# Reading the two sets of tables

Every public table was accessed on 15 December 2026. We store selected factual cells and our transformations. Source documents belong to the institutions listed below. The digests in [INPUTS.sha256](INPUTS.sha256) cover the transcriptions. They cannot certify a remote PDF version. No borrower, worker, firm or household identifiers were obtained.

## South Korea · May EAPS youth supplements

Series name in Korean is 경제활동인구조사 청년층 부가조사 결과. The issuer was Statistics Korea (통계청, KOSTAT) and is now the Ministry of Data and Statistics (국가데이터처, MODS). The reference week contains 15 May. Each release covers the previous and current May. PDF page references below use printed page numbers. A link may enter the PDF on another page. The release number, file sequence and date identify it if the former agency hostname redirects. Some direct downloads failed while indexed copies of the same agency's PDF were readable. We transcribed the table text, without digitizing curves or copying agency graphics.

|Key and release|May pair|Role|School status and employment|Experience, education|Out of work|First job, wait, persistence|
|---|---|---|---|---|---|---|
|[K18 · 18 July 2018](https://mods.go.kr/boardDownload.es?bid=210&list_no=368927&seq=2#page=6)|2017, 2018|Main|2–4|10|12|13–14|
|[K19 · 16 July 2019](https://mods.go.kr/boardDownload.es?bid=210&list_no=376289&seq=2#page=5)|2018, 2019|Overlap|2–4|10|12|13–14|
|[K20 · 22 July 2020](https://mods.go.kr/boardDownload.es?bid=210&list_no=383994&seq=2#page=6)|2019, 2020|Main|2–4|10|12|13–14|
|[K21 · 20 July 2021](https://www.kostat.go.kr/boardDownload.es?bid=210&list_no=390712&seq=2#page=8)|2020, 2021|Overlap|3–5|11|13|14–15|
|[K22 · 19 July 2022](https://mods.go.kr/boardDownload.es?bid=210&list_no=419347&seq=2#page=1)|2021, 2022|Main|3–5|11|13|14–15|
|[K23 · 18 July 2023](https://mods.go.kr/boardDownload.es?bid=210&list_no=426365&seq=4#page=2)|2022, 2023|Overlap|3–5|11|13|14–15|
|[K24 · 16 July 2024](https://sri.kostat.go.kr/boardDownload.es?bid=210&list_no=431803&seq=3#page=3)|2023, 2024|Main|4–6|12|14|15–16|
|[K25 · 24 July 2025](https://mods.go.kr/boardDownload.es?bid=210&list_no=437676&seq=9#page=3)|2024, 2025|Overlap|4–6|12|14|15–16|
|[K26 · 23 July 2026](https://mods.go.kr/boardDownload.es?bid=210&list_no=446080&seq=3)|2025, 2026|Main|4–6|12|14|15–16|

**Additional K26 cells.** The 2017–26 all-youth totals are from p. 31. The leaver percentages on p. 32 are separately rounded, and the survey description on p. 33 distinguishes work while at school from subsequent work. For ages 15–34 the population, school status, and leaver employment tables are on p. 21, the work history and education rows on p. 26, nonemployment on p. 27 and first-job tables on p. 28. The [English summary](https://mods.go.kr/boardDownload.es?bid=11735&list_no=446469&seq=3#page=2) checks the two headline conditional measures. It is less precise on the denominator. The term “young population” in its experience paragraph must be read with the Korean leaver table.

### Dictionary

The observation is a weighted national stock in thousands at each May interview. Waiting times are months. Published rates are percentages. No price, currency or deflator applies. We use the displayed May levels without seasonal adjustment, smoothing, interpolation, or changes to the source weights. Rounding can move a total one thousand away from a sum or push a displayed rate across a tenth. We retain all such centers. The survey represents a household frame and includes routes outside formal payrolls. It does not enumerate the entire youth population directly. See [sources.md](sources.md) for scope and the limits of recovered methodology.

|Field|Source label or reference|Interpretation|
|---|---|---|
|P, T|청년층 인구, 취업자|Population and employed in the specified age band, including those in school|
|G|최종학교 졸업자 or 졸업(중퇴)자|Left most recent school, with completion and dropout conventions below|
|E, U|취업자, 미취업자 under G|Employed, or currently without employment including inactivity|
|H, N|취업경험 있음, 없음|With or without work experience since leaving, current work included in H|
|below, tertiary|고졸이하, 대졸이상|High school or less, tertiary including shorter college programmes. Each group supplies G, H and N|
|W|임금근로자 in the first-job table|First job after leaving school was wage work. Later entry into wage work after a first non-wage job is outside W|
|LT3, 3to6, 6to12, 12to24, 24to36, GE36|첫 취업 소요기간|Consecutive waiting bins among W. Lower endpoints inclusive, upper endpoints excluded, final bin open. Use the publication's convention, without changing months into exact days|
|mean_months|첫 취업 평균 소요기간|Published mean among W, converting whole years to 12 months where needed|
|left, R|첫 직장 그만둔 경우, 계속 다니는 경우|Left the first wage job or still there, irrespective of later destinations for leavers|

**School definitions.** Earlier releases emphasize graduation and dropout. K23 explicitly includes completion (수료) as well. This appears in the [official briefing](https://www.korea.kr/briefing/policyBriefingView.do?newsId=156581081). K23 reproduces the core 2022 levels in K22. We found no numerical break in those cells and cannot certify unchanged routing from displayed totals. University time-to-degree tables have their own narrower definition. Re-enrolment may remove a person from G. The residual T−(G−U) includes people outside the classification as well as students and those on leave. It cannot be called a student-only count. The 2026 preliminaries document revisions to pre-2018 population estimates and to 2013–24 industry and occupation classifications. The first pair comes from the 2018 release after the population correction. We use no Korean industry code from this survey.

**Files.** [kr_15_29](inputs/kr_15_29.csv) contains all main annual cells. [kr_edition_checks](inputs/kr_edition_checks.csv) supplies independent editions for the eight interior years. Every overlapping G, E, U, H and N agrees. This checks publication consistency with a shared survey. [kr_five_year](inputs/kr_five_year.csv) contains P, T, G for each age group identified by its lower bound, from the main pairs' opening labour and school tables. [kr_15_34](inputs/kr_15_34.csv) and [kr_ages](inputs/kr_ages.csv) together give the wider band in K26. P, T occur only in the latter file. The direct P, T, G in that file refer to 30–34. The analysis uses subtraction to match the other derived older-band numerators. A one-thousand discrepancy in 2025 G is retained. We never subtract two means to get a subgroup mean.

## Japan · Ministry of Health, Labour and Welfare

Source in Japanese is [厚生労働省「新規学卒就職者の離職状況」](https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000137940.html), accessed 15 December 2026. Processed by this study. MHLW infers recent school starters from employment-insurance registration, reason, birth date and join date. The [method example](https://www.mhlw.go.jp/content/001757258.pdf) and the dated matrix on the landing page assign the March 2023 university proxy to people marked as newly graduating who joined between 1 March and 30 June 2023 and were born by 1 April 2001. The definition permits older entrants. Cutoffs are 31 March 2024, 2025 and 2026. A separation is from the filing establishment, whatever the reason or subsequent employment. The unit is an insured starter in the Ministry's count. Neither a verified degree nor a complete lifetime work history is available. No worker weights or seasonal adjustment were applied.

**J1.** [University-proxy industry table](https://www.mhlw.go.jp/content/11800000/001319024.pdf), 新規大学卒業就職者の産業別離職状況. Use the final three panels, pp. 4–6, beginning with Heisei 27, Heisei 31 and Reiwa 5. The two rows are 調査産業計 and 情報通信業. After starts, columns ①, ② and ③ run from the third cutoff back to the first. Blanks mean that later outcomes were unavailable. A sector is the industry's whole insured intake including nontechnical jobs, without selecting occupations. The rest is the all-industry residual. [J2, duration table](https://www.mhlw.go.jp/content/11800000/001318985.pdf) has a different ordering. The university rows give starts, total reported exits to date, then separate first-, second- and third-year exits and their rates. Use the latest reported cumulative total, with earlier timing differences left visible. [The October 2025 release](https://www.mhlw.go.jp/stf/houdou/0000177553_00010.html) and [October 2026 comparison](https://www.mhlw.go.jp/content/001757260.pdf) anchor the completed three-year totals [J3].

**Two vintages for one URL.** Indexed table text returned panels ending in 2024, including June 2025 counts for the 2023 and 2024 cohorts. Direct file requests returned a later edition ending in 2025, with June 2026 counts for 2023–25. Earlier cohorts are collected in June three years after the designated graduation year. The issue years describe the file's final extract, rather than the date of each cell. A future click may serve a new file. The original agency URL does not identify an immutable vintage. We hold both recovered sets separately and include the affected cells for offline verification.

- [jp_industry](inputs/jp_industry.csv) and [jp_duration](inputs/jp_duration.csv) are the 2025 file. The suffix “update” indicates rows in the later file for March 2023–25. Rows through March 2022 are common to both. Every contrast uses one vintage at a time.
- [jp_residual](inputs/jp_residual.csv) contains the 17 top-level rows other than information and communications on the newer p. 6. Exclude sub-industries already inside manufacturing. The sums equal the residual independently in all nine populated columns. In particular the repeated start count of 55,713 is supported in both 2024 and 2025.
- Starts and exits in these files are persons, not thousands. Calendar months in Japan and Korea have different meanings. A gap of one percentage point always means a subtraction of percentages reported on a 0–100 scale. Log points are 100 times a natural-log difference.

The versions in each country remain separate from the [contextual sources](sources.md). Reusing a common administrative label across agencies or countries does not establish a common risk set.
