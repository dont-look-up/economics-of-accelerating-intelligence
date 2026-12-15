# WP02 • Entry data and identification audit

14 December 2026. Independent computation by a second AI agent within the project. This is an internal check, without access to confidential records or external peer review.

**Verdict.** Retain the Canadian descriptive contrasts. Qualify the headline, show the American flow results, and give the coding reversal equal prominence. No evidence of fabricated, interpolated, or transposed Canadian values emerged. Agreement with the published table cannot validate the source survey or identify a causal effect.

## Independent extraction and reproduction

[Mehdi and Frenette, Statistics Canada, Chart 1 and note 3](https://www150.statcan.gc.ca/n1/pub/36-28-0001/2026010/article/00003-eng.htm). I reopened the primary HTML data table in overlapping text windows, collected the year and month rows from January 2006 through August 2026, and converted the 21 year headers and 248 month records into a dated extract. The independent digest agrees with the submitted CSV. The independent rendering and temporary duplicate extract are omitted from this edition. An adapted script verifies the original independent digest and accepts a new chart body as an optional extra input. A fresh audit can repeat the extraction by expanding “Data table for chart 1” and reading the first year through the August 2026 row inclusive. The script does not check for subsequent website revisions.

The headers repeat high exposure/high complementarity, high exposure/low complementarity (HELC), low exposure and coding within ages 15–29, 30–49 and 50–64, in that order. The 2,976 cells match exactly. A decimal recomputation from within-cell time changes, without importing the submitted script, agrees on all 150 contrasts, six summaries and 60 composition scenarios. No discrepancies in those calculations.

**Attribution.** Adapted from Statistics Canada, *Hiring and job separation rates in the era of generative artificial intelligence: Early evidence*, 28 October 2026. This does not constitute an endorsement by Statistics Canada of this product.

## Where the reading could fail

- Define a rate as the share of employees **within** an age–occupation cell reporting one month of tenure. Neither entrants among all graduates nor youth among all hires is measured. The sample covers ten provinces. Seasonal adjustment using X-13ARIMA-SEATS precedes the six-month average. Write “occupation” in place of “sector”. The coding subset includes data scientists, cybersecurity and business systems specialists. It overlaps HELC by construction. The four series cannot be summed, and the composition examples are marginal exercises whose extremes may fail jointly.
- At the same horizon of 45 months, start each month from January through November 2022 and move the endpoint accordingly from October 2025 through August 2026. For ages 15–29 versus 30–49 the HELC differential spans −0.5 to +0.7 points, the coding differential −3.1 to +0.1. Both signs occur even holding duration fixed. For coding, every January–July start is below −0.4 against **each** older comparator, beyond the worst-case rounding allowance. None of the subsequent starts clears +0.4. This adverse reading deserves attention alongside the late baseline. It includes a hiring decline that preceded ChatGPT, and shifting both dates changes both economic contexts. These overlapping windows furnish no independent tests. Unknown sampling error may exceed rounding uncertainty.
- The Canadian authors also report youth coding separations rising from 2.4% to 3.5% (Chart 2 discussion), volatile and potentially affected by small samples. Separations are inferred from hires and changes in paid employment. They cannot corroborate the hiring calculation independently. A coding-specific concern remains plausible alongside the broader slowdown.

## United States • stronger evidence on mechanism, persistent ambiguity on cause

[Brynjolfsson, Chandar and Chen, August 2026](https://digitaleconomy.stanford.edu/app/uploads/2026/08/Canaries_August2026.pdf), pp. 3, 16, 26, 82 and 140, and the [authors' release, notes 1 and 3](https://digitaleconomy.stanford.edu/news/canariesaug26/). The release and manuscript represent the same evidence. The age 22–25 payroll comparison pools Q4–5 against Q1–3. Approximate employment changes of −11% and +10% yield 0.89/1.10 − 1 ≈ −19.1% between November 2022 and June 2026. This is a relative shortfall. Subtracting the growth rates gives a different quantity, −21 percentage points. The comparable July 2025 descriptive shortfall was 15%. Earlier regression headlines are a different series.

**Do not leave the stock identity as the last word.** Fact 4 and notes 17–18 find no meaningful explanation in aging or switches across exposure quintiles. Separations fell at least as much in the most as the least exposed young group. Hiring accounts for the divergence. Appendix K counts new and broken worker–firm matches month to month, sums twelve months of flows and divides by headcount a year earlier. The Canadian denominator, window, ages and exposure measure differ. Neither series identifies first-ever starts. A general hiring contraction may hit graduates entering exposed jobs later particularly hard. Differential pandemic trends, attenuation with education controls and divergence from national survey benchmarks constrain causal interpretations.

|Within-firm Poisson estimates, ages 22–25 vs Q1|Q5 log points (p)|Q4 log points (p)|
|---|---:|---:|
|August 2025 strict|−11.7 (.02)|−10.5 (.02)|
|June 2026 data, strict|−5.3 (.26)|−12.8 (.02)|
|June 2026 data, minimal|−6.8 (.03)|−11.3 (.003)|

Appendix L reproduces the older estimates. The strict comparison requires at least ten hires in the age group in every period and at least 100 summed worker observations per quintile across periods. Minimal filters retain positive totals for each firm-month and firm-quintile. Standard errors are clustered by firm. −6.8 log points corresponds to roughly −6.57% under exponentiation. Report Q4 under minimal filters as well as Q5. Its estimated decline is larger, weakening a simple monotonic dose interpretation. A test of equality would require covariance information. The changed occupation crosswalk, imputation from worker histories and longer horizon preclude identifying a single source of the vintage difference. Neither attenuation nor significance alone establishes whether AI reduced entry.

*Editorial note for the 0.2 release.* The original timing of the review, reasoning, numerical statements and objections are preserved. The reproduction instructions describe the portable adaptation of the script. The review concerns the initial design and 14 December results only. See [response.md](response.md) for later work.
