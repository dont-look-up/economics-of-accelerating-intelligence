# WP03-C6 · Independent audit of the calendar attribution

15 December 2026 UTC · Internal AI review. The original question is whether calendar variation in movement into work or in movement between jobless states accounts for a centred 12-month versus 60-month difference in first-job waiting time. This calculation has the same survey data, model family and conditional first-order assumptions as the chapter. It cannot independently validate those assumptions or measure the causal effect of displacement. No human peer review has been completed.

## Main finding

The large contribution of the unemployment-to-employment probability is reproducible under the proposed factorisation. Its sign agrees with the full comparison on 241 of 251 possible starts. It is the largest single component on 197 starts. For 188 starts with an absolute full gap of at least 0.1 month the corresponding counts are 187 and 165. These are overlapping dates from one historical record.

**A stronger statement survives a change in coordinates.** Treating the complete transition row out of unemployment as one player and the complete row out of nonparticipation as another leaves the first row larger in magnitude at 191 of 251 starts, including 161 of 188 material starts. This two-player decomposition is invariant to how a given row is factorised. The origin of the largest individual contribution, by contrast, changes on 44 of 251 starts when both of the original rows are rewritten as persistence and the probability of employment conditional on leaving that status. Both representations reproduce every observed and reference row exactly.

The two comparisons answer different questions. For a worker currently unemployed, a lower chance of finding a job can mean staying unemployed, moving to nonparticipation, or both. Holding the next destination conditional on no job fixed is one convention. Holding persistence fixed while altering the destination of those who leave is another. Neither type of intervention is directly observed in the monthly table. A decomposition conditional on the former convention remains valid. An interpretation as a unique primitive cause does not follow.

## What was blinded

The initial [scope](scope.md), [four input hashes](inputs.sha256) and the input design notes defined the boundary. The reviewer was given the named raw flow file, original calendar design, attribution design and its checksum. The two dates of the extreme calendar comparisons and an existing concern about first-order transport were known. Before seeing any target code, numerical tables or manuscript results, the reviewer froze [the independent program](blind.py), [log](before.txt) and 13 CSVs in [BLIND.sha256](BLIND.sha256). Its digest at handoff was `1b0e1d682c3acf9d427523249f50ff542c1811bbdc8794d228ac8ef814c56bde`. The independent conditional-factorisation challenge was specified in that scope before computing. This is an internal record without an external time authority.

## Reconstruction

For origins U and N the transpose issue matters. In a field such as UE the first letter is the origin. For each month I formed two vectors of three integer counts in E, U, N order. I separately pooled those counts through September 2025 and December 2007. This gives 369 and 156 reference months. The reference conditional probability of U given no E is the sum of U destinations divided by the sum of all jobless destinations from that origin. An unweighted monthly average would produce a different baseline.

Let $Q_t$ retain just the two jobless columns of both live rows. With vectors indexed by current U or N and $h$ status observations remaining, the backward calculation is

$$
B_t(1)=\mathbf{1},\qquad B_t(h)=\mathbf{1}+Q_{t+1}B_{t+1}(h-1).
$$

The arriving worker's wait is the U element of $B_t(60)$. Entry contributes one full month, and the first transition occurs next month. A separate forward calculation sums the live masses for 60 observations and tests nonincreasing survival. The E row never feeds this recursion. January 1995 through September 2025 gives 310 admissible origin months and 251 schedule starts from January 1995 through November 2015. The last start uses October 2020 as its final slow entrant. The October and November 2025 missing months are outside every path.

### Why curvature appears

Write $W_i$ for the wait of cohort $i$ measured from one start, $i=0,\ldots,59$. The centred fast schedule is the middle of five equal 12-month blocks. The other four are at distances 12 and 24 on either side. Therefore

$$
60g=\sum_{i=24}^{35}\sum_{d\in\{12,24\}}(2W_i-W_{i-d}-W_{i+d}).
$$

For each distance, the corresponding central second difference is a triangular sum of neighbouring one-step second differences. This follows by subtracting the $d$ consecutive first differences to the left of $i$ from those to the right. A second difference $j$ steps away receives weight $d-|j|$ while $|j|<d$. Thus

$$
g=-\sum_{j=1}^{58}\kappa_j(W_{j-1}-2W_j+W_{j+1}),\qquad
\kappa_j=\frac1{60}\sum_{i=24}^{35}\sum_{d\in\{12,24\}}(d-|i-j|)_+ .
$$

The weights are symmetric, strictly positive on the 58 interior positions, maximal at 29 and 30 with value 6, and sum to 144. Constant and linear sequences give zero. For $W_i=i^2$, the difference is −288. Exact comparison on all 60 basis impulses verifies the identity for arbitrary finite waits. The curvature belongs to the sequence of cohort-specific waits, each of which already integrates subsequent calendar conditions. Nothing requires a globally convex or concave matching function.

### Accounting for interactions

For a subset $S$ of the four complete histories, let $v(S)$ be the schedule difference with the other histories held at their pooled values. Reference-only cohorts have identical waits, so $v(\varnothing)=0$. I computed contributions from the finite differences $d_S=\sum_{T\subseteq S}(-1)^{|S|-|T|}v(T)$ by splitting each dividend equally among its members. A player is last within $S$ in exactly $1/|S|$ of permutations, which proves equivalence to the mean marginal increment over all 24 orders. The program also checks the subset weighting by predecessor-set size and every coalition unanimity basis game.

Writing $U$ and $N$ for the two pairs of coordinates, assigning each whole row in either order gives

$$
\Phi_U = [v(U)-v(\varnothing)+v(U\cup N)-v(N)]/2.
$$

The four inputs to that expression use only complete rows. This proves invariance to the within-row choice of coordinates. A different operation is to add the two single-coordinate Shapley terms after computing the four-player game. Their excess over the grouped U contribution satisfies

$$
\sum_{i\in U}\phi_i-\Phi_U=
\frac16\left(
\sum_{|S\cap U|=2,\,|S\cap N|=1} d_S -
\sum_{|S\cap U|=1,\,|S\cap N|=2} d_S
\right).
$$

Pure-row dividends allocate the entire amount to one row. On mixed sets of size two or four, both rules allocate half to U. Only the two-versus-one and one-versus-two splits differ, by $2/3-1/2$ and $1/3-1/2$. The computed maximum absolute discrepancy under the primary coding and full reference is 0.003592 month. Under the alternative coding and pre-2008 reference, even that small distinction changes which origin ranks first on one date.

## Conditional findings

Source files are [summary](first/summary.csv), [origin summaries](first/route.csv), [changes](first/changes.csv), [grouped rows](first/groups.csv) and [full-period terms](first/parts_full_first_E.csv). Each duration is in months. No ties for largest absolute term occur at the stated tolerance.

| Full reference, 251 starts | Mean absolute term | Largest | Sign of gap | Sign changes across orders | Largest in all 24 orders |
|---|---:|---:|---:|---:|---:|
| Job from U | 0.34210 | 197 | 241 | 4 | 192 |
| U given no job from U | 0.13881 | 12 | 37 | 5 | 8 |
| Job from N | 0.08156 | 39 | 212 | 15 | 26 |
| U given no job from N | 0.04483 | 3 | 48 | 15 | 2 |

The one material date where the first component disagrees with the full sign is March 1999. The gap is −0.12699 month. The U job term is +0.01296, while the U persistence term conditional on no job is −0.15577. Across orders the former spans −0.00135 to +0.02862. Even with the prescribed coordinates, the first contribution cannot universally explain the sign.

With the 1995–2007 reference the first component is largest on 199 starts and still matches 241 signs. The winning coordinate changes on three dates across references. With persistence specified first, the leading coordinate changes by index on 89 dates under the full reference and 88 under the early reference. The more interpretable switch in the **origin** of that largest term occurs on 44 dates and 38 dates respectively. Replacing the coding changes neither the grouped U effect nor the grouped N effect for a given reference. The U row wins 191 starts using the full reference and 192 using the earlier one.

The gap obtained by turning on only U-to-E variation has the correct sign on 241 starts. Its mean absolute difference from the full gap is 0.11586 month and 0.13415 on the material subset. Sign agreement is a weak diagnostic of magnitude. A lone coordinate contribution can exceed the aggregate signed change when other contributions offset it.

### The two previously identified extremes

| Start | Total gap | Job from U | U given no job from U | Job from N | U given no job from N | Whole U row |
|---|---:|---:|---:|---:|---:|---:|
| October 2004 | −0.62462 | −0.91033 | +0.24558 | −0.03131 | +0.07144 | −0.66629 |
| December 2006 | +0.70836 | +1.14731 | −0.47806 | +0.16150 | −0.12240 | +0.67284 |

The final column is a separate two-player calculation. The complete 60-origin sequences, weights and contributions to both equivalent formulas are in [extremes.csv](first/extremes.csv). In December 2006 the original coding allocates +1.14731 months to the unconditional U job probability and −0.47806 to the conditional U continuation probability. Rewriting the identical rows allocates +0.32333 to finding a job conditional on leaving U and +0.35003 to remaining in U. The grouped U term remains +0.67284. Holding the probability of employment fixed while shifting the residual mix is different from holding the probability of leaving unemployment fixed while shifting where leavers go.

## File guide and limitations

[Vertices](first/vertices.csv) records all 16 coalition values per start. Bits 1 and 2 designate the two coordinates of the U row and 4 and 8 those of the N row. For `first_E` they correspond in order to `UE`, `UU_noE`, `NE`, `NU_noE`. For `first_stay` the bit order is `UE_move`, `UU`, `NE_move`, `NN`. The last coding puts conditional employment in the same bit position for comparison. Logically the partition is first stay versus move, then destination of moves. In `parts_*`, `only` is the value with just one history switched on, `last` is the last-step marginal, `term` the mean contribution and the bounds range over all orders. The comparison of coordinate positions in `changes.csv` is descriptive. An index match does not make the estimands equal. [Pooled inputs](first/pooled.csv) show the actual count denominators. [Waits](first/waits.csv) and [tests](first/tests.csv) expose cohort-level calculations and maximum absolute deviations.

The 16,064 coalition values cover two references, two coordinate systems and 251 starts. The largest numerical discrepancy over the frozen tests was 1.25 × 10⁻¹⁴ month or less. Calculations test zero-, immediate- and delayed-employment paths, N transitions, entry timing, row feasibility, conservation, the two curvature representations, forward and backward expected times and three contribution formulas. The comparison code uses a tolerance of 10⁻¹⁰ for sign and rank classifications. The observed dates overlap heavily. Neither alternative factorisation validates transport to newly displaced workers. Gross flows do not encode age within the spell, the reason for entry, job quality, latent worker heterogeneity or changes in hiring due to the schedule. A row attribution can remain arithmetically stable under both encodings while the underlying policy counterfactual fails.

## Comparison after the frozen handoff

After handing off the blind digest, I inspected the attribution directory. Its ordering is `U_to_E`, `N_to_E`, `U_split`, `N_split`. This requires swapping the middle two mask bits in my output. The early reference is called `pre08` here. In [channels.csv](../channels.csv) the field `base_gap` is the constant-kernel value, zero. In [reference.csv](../reference.csv) the identically named field is the observed gap in the comparison using the full reference. This distinction matters when joining the tables.

[compare.py](compare.py) imports no chapter calculations. It compares the six tables with the frozen results, using exact labels, keys and counts, and allowing up to 4 × 10⁻¹² month for arithmetic based on already rounded values. The original implementation propagates forward. The independent implementation uses a backward recursion, cross-checked against a separate forward path. The original curvature construction uses accumulated signed weights. The independent equivalent construction starts from the triangular kernels. The original orders and subset calculation agree with the independent interaction splitting.

| Table | Rows checked | Covered fields |
|---|---:|---|
| [Kernel](../kernel.csv) | 60 | All signed coefficients and triangular weights, exactly in sixtieths |
| [Curve](../curve.csv) | 310 | All dates, waits, interior second differences and missing outer differences |
| [Channels](../channels.csv) | 502 | Actual and reference values, U job-only gap, every leader, component, minimum and maximum |
| [Masks](../masks.csv) | 502 | All 8,032 set values for the original factorisation |
| [Summary](../summary.csv) | 20 | Every count, order sign test, mean, minimum and maximum for both samples and references |
| [Reference changes](../reference.csv) | 251 | All dates, gaps, changes in leaders and signs and maximum shifts |

The [comparison log](comparison.csv) records 21,430 fields across 1,645 rows, including key and status fields. The maximum absolute discrepancy of 2 × 10⁻¹² occurred in the second differences of previously rounded waits. No discrepancy exceeded the tolerance. This check uses the attribution tables, the four inputs named above and the frozen reconstruction. It does not validate other chapters or claim additional independent observations.

A boundary caution concerns a row with certain immediate employment. Its first wait is well defined. A split conditional on no job would divide by zero and is unspecified if that split is transported to a different job probability. The alternative partition has the analogous problem when departure has zero probability. Both denominators are positive for every row actually used. The mathematical boundary tests operate directly on the live transition matrix without inventing such a conditional split.

## Reproduction

Use Python 3.10 or newer, the standard library and enabled assertions. From this review directory run

```sh
shasum -a 256 -c SHA256SUMS
python3 -B verify.py
```

The verifier uses the original calendar directory two levels up. It checks all review digests, reconstructs the numerical files in a temporary directory, compares them to the first-pass archive and then verifies all six published attribution tables against the saved comparison. The distributed files are left unchanged. From the attribution directory use `python3 -B review/verify.py`. During separate staging pass `--calendar /path/to/calendar`. To reproduce just the blinded calculation into a new directory, run `python3 -B blind.py ../.. /path/to/new-output` from the review folder. The two input design files, original raw flow file and the attribution design hash are required even for this independent step.
