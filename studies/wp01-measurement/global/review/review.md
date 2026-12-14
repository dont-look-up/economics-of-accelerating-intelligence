# WP01-G independent reconstruction

I read only the protocol and raw source tables for this exercise. I constructed a separate 20-name crosswalk, using exact country names elsewhere, and independently calculated weighted means. Computation is deterministic. Run `python3 audit.py /path/to/upstream` using ms26q1.csv, ms26q2.csv, age.zip, employment.csv, gdp.csv and population.csv. Assertions are regression guards added after calculation. No external validation of source data or vendor model is implied.

## Counts and contrasts

All 147 labels can be reconciled after normalizing Czechia/Czech Republic. All 441 overlapping displayed values match between releases. No 2024 WDI pair for Taiwan or French Guiana and no 2024 GDP for Syria, Eritrea, Cuba or South Sudan. Treating French Guiana as France would reuse an observation. Verify whether France's totals already include overseas residents and whether the vendor's definition of China and the demographic sources have common coverage. No serious matching error detected in the independently constructed frame.

The 141 included economies account for 97.68% of world population. The two tails actually used account for only 31.52% of population, 29.10% of ages 15–64, 30.15% of employment and 61.12% of GDP. This contrast excludes both India and China by construction. Dropping China, India, Germany and the US jointly with fixed bins removes just two effective observations. Never describe this as a world trend estimate.

|2024 weight|low Q1→Q2 (%)|high Q1→Q2 (%)|change in gap (pp)|change in log ratio|
|---|---|---|---:|---:|
|Equal|9.5971→9.9457|35.4143→36.7743|1.011429|0.002007|
|Population|9.6134→10.0011|33.9858→35.6218|1.248253|0.007474|
|Ages 15–64|9.6579→10.0470|34.1701→35.8141|1.254986|0.007497|
|Employment|9.7291→10.1172|33.9444→35.6084|1.275868|0.008738|

Fixed bins have 35 economies per tail. The employment table lacks AFG, SDN, CAF, LBN and UKR, including three in the lower tail. On the common 136-country frame, keeping the original bins, the equal-weight result is +1.010000 pp and +0.002581 log units. Unweighted absolute changes range from +0.94849 to +1.03378 pp under single deletions, +0.89574 for thirds and +0.69857 for halves. Preceding half-year baselines preserve the positive absolute gap change but reverse the log sign (−0.006048 and −0.008442). The time horizon matters even without changing the estimator.

## Precision risk

For low a→b and high c→d the sign of the log change equals the sign of da−cb. The equal-weight ratio moves 3.69009→3.69750. Allowing any source-cell deviations up to u, the adverse cross-product becomes (d−u)(a−u)−(c+u)(b+u). Equality occurs at u=0.007715 pp. The corresponding absolute threshold is 0.252857 pp, or 0.505714 pp for bounded quarter-to-quarter bias drift per observation. For time-constant additive errors the absolute gap change cancels measurement offsets, while the log sign can reach zero at 0.414209 pp using opposing group offsets. These thresholds permit equality. Strict reversal requires larger errors.

All quarters lie on a tenth-point grid even though Q1 displays two decimals. An assumed ±0.05 pp in both quarters allows the log sign to reverse under every weighting. The alternative ±0.005 in Q1 and ±0.05 in Q2 preserves weighted positive signs but leaves equal-weight ambiguity. The raw grid alone does not establish a rounding rule. These represent worst-case alignments, not confidence intervals. Correction changes for connectivity and product mix could easily exceed rounding uncertainty, but no magnitude is identified by this comparison.

Finally, two close boundaries (MRT/LAO, URY/HRV) motivate a rank perturbation check. Swapping the closest excluded and included economy in either tail leaves the absolute sign intact. Wider structural changes to the income measure might change the groups more substantially. No evidence here identifies causal effects on productivity, working hours or hiring.
