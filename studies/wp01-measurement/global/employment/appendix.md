# How much do missing employment weights matter?

**WP01-G · Measurement appendix · 14 December 2026**
Exploratory reanalysis of released aggregates. Internal AI calculations and checks. Human review and provider confirmation of the exact aggregation roster remain outstanding.

The employment-weighted difference between the highest and lowest GDP-per-resident quarters of the matched economies grew by **1.2759 percentage points** using only areas with their own 2024 employment row. If the detailed ILO regions are additive over the published roster, accounting for missing weights puts the increase between **1.2784 and 1.2788 points**. The sign survives a much weaker restriction using only the world total. The ratio of the group means tells a less stable story. Its change can have either sign once the displayed use rates are allowed to vary by half a tenth of a point.

These results describe the **displayed Microsoft AI User Share**. Giving larger labor markets more weight does not measure employees' own use, hours saved or autonomous activity. The interval addresses one source of missing information. It gives no bound on hidden differences in national use within a pooled vendor estimate.

## 1 · What is held fixed?

[WP01-G](../design.md) links 147 Microsoft labels to 2024 economic data. The 141 with population and GDP are ranked by GDP per resident in current US dollars. The bottom and top 35 form the fixed low and high groups. This ranking uses neither ILO employment nor the World Bank's income categories. The comparison uses the columns headed Q1 and Q2 in the same Q2 2026 CSV. Microsoft uses a telemetry-based measure for ages 15–64 that can include activity outside work. We make no assumption that each column is an arithmetic average over three months. See [sources E4–E7](sources.md).

Weights are 2024 total employment, both sexes and all sectors, from the November 2026 ILO modelled estimates. The underlying employment concept includes the self-employed and has no matching age-64 ceiling. ILO estimates can include imputation and benchmark adjustments. Here, **direct** means a separate row in this release. It says nothing about whether a national survey generated the figure. The mirror's provisional field is an editorial flag. The raw ILO file has blank observation status for all 263 relevant 2024 totals, including aggregates. We use employment only for weighting and denominators [E1–E3](sources.md).

For a set of labels $S$, use share $p_{it}$ in percentage points and fixed employment weights $m_i$, define

$$
M_S=\sum_{i\in S}m_i,\qquad
P_{St}=\frac{\sum_{i\in S}m_i p_{it}}{M_S},\qquad
C_S=100M_S/W,
$$

where $W$ is the ILO world row X01. Write $H_t$ and $L_t$ for the high and low means. Our two contrasts are

$$
D=(H_2-H_1)-(L_2-L_1),\qquad
R=100\left(\frac{H_2L_1}{H_1L_2}-1\right).
$$

$D$ is in percentage points. $R$ is the percentage change in the high-to-low ratio. The direct comparison drops missing weights within each fixed group. Other comparisons use the same allocation in both periods. The parent study's primary equal-weight estimate of $D$ remains 1.0114 points.

## 2 · The mass that cannot be read from individual rows

The [ILO group table](sources.md) lists 189 included areas across 20 detailed regions. The 175 with 2024 rows sum to 3,501,004,580 employed persons. X01 gives 3,570,841,082. **The difference of 69,836,502 is for the entire ILO roster.** It includes areas without a Microsoft label. Assigning it all to the five missing matched labels would impose an extra restriction.

Among the 147 labels, 138 have a direct row. Eight more occur on the ILO roster. French Guiana (GUF) has no separate entry in that roster of included areas. It receives no separate weight in any calculation. This says nothing about its true employment or its treatment in another area's definition. Five of the 141 matched labels lack a row. Afghanistan, the Central African Republic and Sudan are in the low group. Lebanon and Ukraine are between the two tails. The high group is complete.

| Sample | Direct rows / labels | Direct share of X01 | Conditional regional share of X01 |
|---|---:|---:|---:|
| Microsoft labels | 138 / 147 | 97.4180% | 98.3136–98.9149% |
| GDP-matched labels | 136 / 141 | 96.9560% | 97.6696–98.2710% |
| Low quarter | 32 / 35 | 14.0852% | 14.3066–14.6704% |
| High quarter | 35 / 35 | 16.0606% | 16.0606% |

Source and calculations [E1–E6](sources.md), [audit](audit.csv) and [bounds](bounds.csv). These shares measure employment mass associated with labels. They are neither survey response rates nor shares of workers observed using AI.

For each region $r$ subtract the sum of its available country levels from its published total to obtain $b_r$. Our main restriction imposes $m_i\geq0$ and $\sum_{i\in U_r}m_i=b_r$ on its missing members $U_r$. This assumes matching geographical definitions and an exhaustive additive partition. The ILO's general methods support examining such a partition. The public roster is mutable, and the raw release contains no country-level decomposition of its aggregates. We therefore report conditional allocations, including extreme zero assignments, without attributing them to the ILO.

| ILO area | Missing members | Residual in persons at displayed centers |
|---|---|---:|
| X10 Northern Africa | ESH, SDN | 10,357,391 |
| X17 Central Africa | CAF, GNQ | 2,634,741 |
| X18 Eastern Africa | ERI, SSD | 6,499,318 |
| X31 Caribbean | VIR | 33,892 |
| X36 Arab States | LBN, PSE, SYR | 8,481,272 |
| X45 Eastern Asia | PRK | 16,268,981 |
| X56 Southern Asia | AFG | 7,904,727 |
| X67 Northern Europe | CHA | 79,891 |
| X70 Eastern Europe | UKR | 17,576,284 |

Five regions have just one missing member. Only X56 and X70 attach such a residual to a matched label. The remaining four regions allow several allocations. No country-specific level in this table is a new published national observation. For the weaker benchmark we replace the nine constraints by one sum over the 14 missing areas equal to the world residual. It permits extreme allocations even when they would be economically implausible.

## 3 · Why the bounds are narrow

| Restriction | Low Q1 (%) | Low Q2 (%) | Low change (pp) | $D$ (pp) | $R$ (%) |
|---|---:|---:|---:|---:|---:|
| Direct rows only | 9.7291 | 10.1172 | 0.3881 | 1.2759 | 0.8776 |
| World residual | 9.2866–9.7291 | 9.6518–10.1172 | 0.3652–0.3896 | 1.2744–1.2988 | 0.7569–0.9329 |
| Detailed geography | 9.6271–9.6729 | 10.0127–10.0582 | 0.3852–0.3856 | 1.2784–1.2788 | 0.8623–0.8844 |
| Geography and assumed income groups | 9.6293 | 10.0149 | 0.3856 | 1.2784 | 0.8635 |

Calculations [bounds.csv](bounds.csv), with [attaining allocations](allocations.csv). The high mean moves from 33.9444% to 35.6084% in all rows. The intervals are marginal extrema. Subtracting a lower Q1 endpoint from an upper Q2 endpoint can mix incompatible weights.

The low tail gains the X56 residual at Afghanistan's displayed increase of 0.2 points. The other two missing low labels each rise by 0.4 points, close to the direct low-group increase of 0.3881. In the geography case their combined weight can range from zero to 12,992,132. This explains both the direction and the small size of the correction. The smallest $D$ allocates both residuals to the low labels. The largest allocates them instead to Western Sahara and Equatorial Guinea. The difference from the direct estimate is only 0.0025–0.0029 points.

**Endpoint argument.** Each feasible allocation at the displayed centers is a convex combination of allocations assigning each block's entire residual to one member. For an affine numerator and strictly positive affine denominator, the ratio at a mixture is a weighted mean of the ratios at its vertices, with weights proportional to the original mixture coefficients times the vertex denominators. Levels and changes of each mean have this form. Because the high group is complete, $D$ is a constant minus one such ratio and $R$ depends on the ratio of the two low weighted sums. The low denominators cancel. This argument would require rechecking if both groups had missing members. Enumerating 14 world, 24 geographic and 4 crossed vertices therefore attains the reported endpoints conditional on these restrictions. Ten decimal places in machine output make the arithmetic comparable. They carry no empirical precision claim.

## 4 · A stronger restriction and a failed alternative

The [secondary amendment](amendment.md) adds income totals for Northern Africa, sub-Saharan Africa and the Arab States. It uses the frozen WDI metadata wherever available and the ILO web classification for Western Sahara. These GNI-based classifications are independent of the GDP ranking rule. X11 leaves 246,879 for ESH, so X10 leaves 10,110,512 for SDN. X16 leaves 755,066 for GNQ, so X17 leaves 1,879,675 for CAF. X94 leaves 5,713,037 for SYR, so X36 leaves 2,768,235 for LBN and PSE together. X37 confirms the joint amount, and X14 independently checks the low-income residual in sub-Saharan Africa. The resulting conditional low mass is 522,856,178. Allocation within LBN/PSE still changes matched coverage, which ranges from 98.0054% to 98.0829%.

The [live ILO income column differs](grouping_differences.csv) for six of the 65 WDI-matched members in the three blocks. Substituting it causes [four of nine margins to fail](grouping_test.csv). For instance, Algeria's reassignment alone makes X11's residual negative by 11,795,505 persons. We reject that assignment for this vintage. Closure under the chosen crosswalk is a necessary consistency check. It cannot establish which assignments the publisher used. The geography result does not require this extra assumption.

## 5 · Three distinct precision checks

**Employment rounding.** The 20 displayed regions sum to X01 minus one person. The 11 complete-region discrepancies range from −1 to +3 and sum to +4. Consequently the nine incomplete residuals sum to 69,836,497, five fewer than the world residual. We use the displayed centers for incomplete blocks and the published X01 as denominator. We do not force exact equality of the rounded rows. If each cell is rounded to the nearest person, a residual with $n$ available members can differ by at most $(n+1)/2$ persons. [A constructive test](test_closure.py) distributes each complete discrepancy evenly over its members and raises one country and its regional total by a quarter person each in four other, originally balanced or incomplete, blocks. Every correction is strictly below a half person. All selected margins can then hold jointly for every crossed vertex, with X01 unchanged.

For any admissible rounding error, preserve the shares within each residual block when moving between latent and displayed totals. The sum of absolute weight changes is bounded by 87.5 for the 175 rows, plus 97.5 across 20 regional margins, plus at most 12 for the three secondary splits counted on both sides. This conservative sum is 197 persons. Each tail exceeds 500 million. A weighted mean shifts by at most its outcome range times the absolute weight change divided by the smaller total, by subtracting the initial mean from each outcome. Displayed changes lie between −0.1 and 3.5 points. The resulting error in $D$ is below 0.000003 points. Using the full 0–100 range instead bounds each level error by 0.00004 points. With all four tail levels above 9 and $R<1$, the resulting change in $R$ is below 0.002 percentage points. These bounds concern display precision alone.

**Source versions.** [E5 and E6](sources.md) match on all 147 Q2 cells. The PDF gives Q1 values 0.1 points higher for Algeria, The Gambia, Ukraine and Cambodia. Only The Gambia is in either tail. Using the PDF throughout raises the equal-weight result to 1.0143 points and the geographic employment result to 1.2786–1.2789 points. We retain the CSV as specified. We found no basis here to choose a true national value from either display.

**Usage-rate precision.** Let every label-period rate vary independently by ±0.05 points around the CSV. This is a sensitivity exercise for a one-decimal display. The regional $D$ interval becomes **1.0784–1.4788 points**, while $R$ spans **−0.4470% to +2.2061%**. Both measures increase with $H_2,L_1$ and decrease with $H_1,L_2$. Shifting all relevant rates to the corresponding edges and evaluating the same allocation vertices attains these bounds. The [sensitivity table](sensitivity.csv) includes the PDF version. No intervals here are sampling confidence intervals.

## 6 · What could change the conclusion?

The missing employment rows alone cannot reverse the displayed absolute change under either residual model. A different release roster, nonadditive regional series, or evidence of noncomparable territories would weaken the regional calculation. The world-only result still needs the 14 missing members to exhaust the world residual. A further concern applies to all rows. Twenty-six of the 35 low labels, including all three without employment rows, share their displayed four-period paths with another label. [E7](sources.md) describes a grouping procedure in an earlier period. The precise national rates behind the later display are unknown. A release separating pooled estimates or documenting changes in coverage could matter much more than access to exact employment weights. See the parent [pooling analysis](../pooling-amendment.md).
