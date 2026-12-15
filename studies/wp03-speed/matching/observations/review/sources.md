# Independent source and interpretation checks

Inspected on 15 December 2026 UTC. The two new US establishment series were retrieved directly from their public data tables. No other matching study code or outputs were used in the independent reconstruction. The accompanying household series were checked against their manifest and the recent-month official flow crosswalk. The complete historical CPS extraction was outside this specific audit.

## Public establishment data

| Series | Observed unit | Monthly coverage | Fingerprinted positions |
|---|---|---|---:|
| [JTSJOL](https://fred.stlouisfed.org/data/JTSJOL) | Total nonfarm openings, thousands | December 2000 through October 2026 | 311 |
| [JTSHIL](https://fred.stlouisfed.org/data/JTSHIL) | Total nonfarm hires, thousands | December 2000 through October 2026 | 311 |

Source is the U.S. Bureau of Labor Statistics, Job Openings and Labor Turnover Survey, via FRED, Federal Reserve Bank of St. Louis. Both tables were monthly, seasonally adjusted and marked updated 1 December 2026 at 9:10 AM CST. I extracted the month-start dates and integer values from both original rendered tables and compared by key with `jolts.csv`. All 622 date-value positions agreed, with no duplicates or omissions. Hires are a source check only. The shape exercise uses the job-openings stock in its numerator.

`record.py` checks the three listed inputs and compares the data against `source-audit.csv`. Each source fingerprint uses chronological lines with series ID, YYYY-MM, and printed integer separated by commas, each ending LF in ASCII. Optional `--tables` accepts the two original rendered text tables in JTSJOL, JTSHIL order, with rows displayed as month-start date, vertical bar and integer. The parser checks the original vintage. The current public pages may roll forward. The default replay needs no web access or local page images.

The [BLS copyright information](https://www.bls.gov/bls/linksite.htm), [FRED terms](https://fred.stlouisfed.org/legal/) and the public-domain citation tags on the two series pages ([openings](https://fred.stlouisfed.org/series/JTSJOL), [hires](https://fred.stlouisfed.org/series/JTSHIL)) were inspected. These checks use numerical observations with attribution for research. No FRED charts, logos, source HTML or publisher text are reproduced. No source institution reviewed or endorsed the analysis.

## Timing and population

The [BLS JOLTS definitions](https://www.bls.gov/jlt/jltdef.htm) and [technical note](https://www.bls.gov/news.release/jolts.tn.htm) describe an end-of-month openings stock subject to external recruiting and readiness to start within 30 days. Payroll additions are counted through the entire month. Vacancy withdrawal, within-month creation and filling, multiple payroll events and recalls prevent a one-to-one correspondence between hires and positions open at the prior month-end. Weighting and benchmarking can revise estimates over time.

The [CPS flow description](https://www.bls.gov/cps/cps_flows.htm) gives the first status as the preceding month and the second as the current month. Core flows cover employment, unemployment and nonparticipation among people. BLS also tracks movement into and out of the civilian noninstitutional population in scope. The nine core cells alone need not equal the corresponding published stock totals. The [CPS definitions](https://www.bls.gov/cps/definitions.htm) describe classification over survey reference weeks. A change between those classifications is neither an enumeration of payroll events nor a count of matches traceable to the previous vacancy snapshot.

The [current flow table](https://www.bls.gov/web/empsit/cps_flows_current.htm) and [recent months](https://www.bls.gov/web/empsit/cps_flows_recent.htm) illustrate the distinction in the December 2026 release. For October 2026 the three core inflows to unemployment sum to 7,055 thousand. BLS also lists 13 thousand other inflows, for 7,068 thousand. In the next transition the three core outcomes of the previously unemployed sum to 7,066 thousand. A further two thousand leave scope, reaching the same total. The core-core gap of 11 thousand has an accounting explanation in this example. This illustration does not prove that every historical discrepancy has the same source.

The [BLS shutdown note](https://www.bls.gov/cps/methods/2025-federal-government-shutdown-impact-cps.htm) records the absence of October 2025 CPS collection. The paired household file also lacks November transitions. In contrast, a December transition is published. Its previous-month core destination denominator remains missing under this study's definition. This produces three excluded targets and leaves 11 observations in the final 12-month window. The December and November flows must not be replaced by the September value. The [BLS account of temporary layoffs](https://www.bls.gov/opub/ted/2021/temporary-layoffs-remain-high-following-unprecedented-surge-in-early-2020.htm) gives context for the early-pandemic observations. There is no individual recall indicator in the reconstructed ratios.

## Closest methodological objections consulted

- [Davis, Faberman and Haltiwanger, 2013](https://doi.org/10.1093/qje/qjt002) study establishment-level vacancy filling and recruiting intensity. Constant efficiency per observed vacancy is a restriction, even at a common vacancies-to-unemployment ratio.
- [Sedláček, 2016](https://doi.org/10.1016/j.red.2016.03.001) includes job search by employed and inactive people. The present denominator does not measure that wider search pool.
- [Lange and Papageorgiou, NBER Working Paper 26972](https://doi.org/10.3386/w26972) address flexibility of matching technology and unobserved matching efficiency using identification assumptions. The numerical shape exercise here does not supply their identification conditions.
- [Stout on uniform isotonic regression](https://web.eecs.umich.edu/~qstout/pap/LinfinityIsoReg.pdf) provides background on minimax order restrictions. An optimal radius need not imply a unique fitted function. The audit uses a direct finite construction.

The web checks used the two named series, the current BLS flow and JOLTS methodology pages, source reuse terms, temporary-layoff context and targeted searches on aggregate matching, search outside unemployment, recruiting intensity and uniform shape restrictions. This is a focused verification log. It is not a systematic literature review.
