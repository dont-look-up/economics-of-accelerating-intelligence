# Internal audit of the historical diffusion calculations

15 December 2026 UTC. This is a separate AI calculation using the chapter's data and working environment. It provides computational checks with a common input source. Human or external peer review remains outstanding.

## Verdict

**The proposed primary comparison is empty.** Among 154 matched economies, 17 PC and five tractor histories satisfy the central one-to-four per thousand passage rule. The tractor cases are Brazil, Iran, Japan, South Korea and Syria. None of them is in the PC set. None of the five calendar-thinning phases restores a completed pair. At lower starting points of .25 and .5 there are two and one pairs respectively, falling short of the multi-region rule. At two per thousand there are no pairs. A numerator of zero favourable cases over an empty denominator cannot be reported as 0%.

**The supplementary comparisons answer different questions.** For the earliest available five-year move from the prescribed band, all 21 matched economies have a larger PC growth factor. Eleven PC series and no tractor series quadruple. Seven countries remain when initial intensities must be within a factor of 1.25. Twenty have complete annual observations on both windows. The dates need not coincide. Comparing earliest windows on the same dates, without matching the stage, gives 100 of 100. Requiring shared dates and both initial values in the band gives twelve. None identifies a five-year saving in the original first-passage estimand. The [frozen membership record](membership.txt) includes denominators and independent country lists.

For the seven comparable main-line histories the unrestricted lower and upper counts at five years saved are 4 and 7. Local persistence gives 7 and 7. For the eight comparable power histories the counts are 3 and 7, then 7 and 7. The archival website check gives US telephone marks in 1899 and 1966, hence 67 years. This is outside the declared ±2 around the target of 70. The corresponding internet marks in 1991 and 2001 reproduce ten. The series describe different units of adoption. The target check does not validate a common clock.

Allowing pre-observation entry also does not settle the primary claim. On the 55-country sample with both upper marks recorded, even imposing PC onset at its recorded lower mark gives only 14 guaranteed cases at a five-year advantage under local persistence, with all 55 possible. Missing early observations and selection into the sample are substantive limitations.

## What was blinded

The [scope](scope.md) records the input boundary and [BLIND.sha256](BLIND.sha256) fixes the initial code, logs and seven tables. SHA-256 of that digest list at the handoff was `4178ce9a57e45c3eb4acd2a1d069e67498e450046dadc5025a52dac22a13c550`. Only the dated design and amendment, input manifest and provenance, and designated data were examined before the first pass. The reported website target and issues in the amendment were known. No external timestamp is claimed.

[blind.py](blind.py) propagates three states forward. They represent no passage, lower passage with a set of possible onset years, and completed passage with a set of possible durations. An observed low can erase a candidate during the period in which persistence is required. Later reversals leave previously confirmed marks intact. For both missing-year rules, 2,186 short calendar checks match explicit completion of every missing category. First-pass factors and signs use rational arithmetic. `first/growth.csv` records natural log differences. The comparison with the chapter's base-2 differences divides by ln 2. State names `eligible` and `left_and_right` correspond to `complete` and `both`. The first-pass shares omit empty sets. The post-freeze comparison explicitly checks the publication's empty cells.

After the freeze, [compare.py](compare.py) checked the 2,464 country-measure-threshold states, available event dates, recorded dips and both duration intervals, 55 matched pairs of series at all thresholds, their fixed-population classifications, common support under calendar thinning, the website marks, memberships, 1,840 weighted or deletion cases and 1,180 independently computed growth cases. [later.py](later.py) adds the 385 censoring calculations. I found no disagreement in these fields. This does not imply that every displayed cell, source edition or geographical decision has been independently established.

## The shared reports and the critical radius

[blocks.py](blocks.py) verifies the joint bounds by optimising whole partitions. If the observed device ratio is q, multiply the admissible ratio interval by the same positive constant at every date to obtain [q,zq], where z=((1+r)/(1−r))². A block can avoid every strict increase precisely if z reaches the maximum of one and all later-to-earlier reported ratios inside the block. To attain the bound, choose at each date the largest remaining lower endpoint within the block. That sequence is weakly decreasing and each selection is feasible. Any realised sequence with b−1 increases has b such blocks. Conversely, piecing together b feasible blocks uses at most b−1 increases.

For each prefix and each b, the algorithm tries every final block and minimises the larger of its critical value and the best critical value on the earlier prefix with b−1 blocks. This yields the entire multiset of breakpoints, with repeats. A tie removes the strict increase. Exact weighted sums across countries then locate the first break at or below one half. The method works on separate chains whenever required endpoint observations are missing. It does not assert a common adversarial assignment across gaps, lags, normalisations or deletion rules.

The method agrees with exhaustive endpoint enumeration on 1,440 small interval cases, all 6,768 country-level rows and 84 totals. It reproduces 468 weighted thresholds, their exact critical ratios and binding countries, 252 probe rows and all 2,619 equal-country frontier knots. In the 54-country balanced sample with five-year lags at 20%, 193 of 324 resident-based edges are guaranteed versus 139 of 324 on sector-worker denominators. The equal-country breakpoints are 21.8160% and 18.3651%. An equal-region worker calculation remains above one half at 20%. The denominator comparison therefore depends also on weighting. Neither radius estimates the accuracy of the original source. A constant reporting factor by country and technology cancels within a ratio change.

## What a flagged date means

The chapter's shared-year `open_clean` panel drops the isolated trough only. The separate complete-window screen also checks intervening observations. The [additional design](screens.md) and [results](screens.csv) use a third rule, deleting endpoints themselves and then rebuilding the open chains. The extra exercise followed inspection of the shared-year results.

|Five-year resident comparison, 20% box|Economies|Edges|Observed rises|Separate minimum|Joint minimum|
|---|---:|---:|---:|---:|---:|
|All observed endpoints|100|626|623|412|452|
|Remove isolated date|100|625|623|412|452|
|Remove isolated date and the later date of each flagged jump|100|621|619|408|448|
|Remove isolated date and both dates of each flagged jump|99|617|615|404|444|

The last rule excludes 14 country-dates, of which 12 have both devices. Peru loses all valid five-year edges. A jump larger than a factor of four does not establish which report, if either, is inaccurate. The final share, 444/617, weights edges. In this open panel some economies contribute many more edges than others.

## Reassessment of the service-offshoring test

The [IMF working paper by Amiti and Wei](https://www.imf.org/external/pubs/ft/wp/2005/wp05238.pdf#page=33), Table 13, explicitly reports a one-restriction test of the sum of the two service coefficients. Indexed original table text and surrounding discussion were checked on 15 December after unblinding. Direct retrieval of the PDF was unavailable in that check. [Search terms](a8-search.csv) and the chapter's short transcription preserve the evidence. The source describes 450 manufacturing industries with offshoring measures assigned at a coarser 96-industry BLS input-output level and clustering at that level. A finer dependent variable does not create 450 independent exposure measures.

Given the printed F(1,93) reference, [later.py](later.py) uses a high-precision incomplete-beta expansion and inversion of the one-restriction statistic. The test of the sum takes precedence over an unrestricted covariance sweep. The third specification gives a two-sided p of approximately .09645. Only column 4 lies below .05 at this reference. In column 1, F rounded to 2.37 permits p between .126687 and .127479, outside the nearest-rounding interval for the printed .12. The five other entries agree within rounding. This finding concerns displayed numbers only. It does not establish the underlying cause. The implied correlations assume the same covariance convention for the joint statistic and marginal standard errors. There is no replication of the underlying regressions.

## Reproduction

From this review directory, run `python3 -B verify.py`. From the chapter directory, run `python3 -B review/verify.py`. The verifier uses Python 3.10+ with assertions and local files, rebuilding into a temporary directory. It compares exact categories, dates, rational outcomes and frontiers. Small platform variation is allowed in natural logarithms. No package install or network request is required. The [manifest](SHA256SUMS) covers this audit only.

The optional `--source DIRECTORY` argument adds independent checks if the original source material is available locally under its five recorded filenames. The [source log](raw.txt) records the earlier check of SHA-256 and object IDs, 41,699 historical keys, all paired series conversions, the 218 modern rows and 1,661 workforce calculations. External source files are omitted. This audit reuses the same published inputs, label screen and source terms as the chapter. It cannot validate the inputs against an independent historical archive or infer any causal rate of displacement.
