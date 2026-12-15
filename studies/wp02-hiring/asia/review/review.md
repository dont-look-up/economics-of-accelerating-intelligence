# How far does the result survive a change of margins?

## Scope of the second calculation

The [review scope](scope.md) specified a separate implementation using the same dates and core transcriptions. The [initial calculations](FIRST.sha256) were made without consulting the main code or numerical contrasts. The Japanese edition conflict was known. This was a one-directional computational check within the same AI-assisted study. There is no independent sample or human peer review.

The review reconstructed the Korean stocks using rational arithmetic, all one- and four-year changes, product allocations, the education split, waiting-time thresholds and age-band subtraction. For Japan it computed levels at each available cutoff, two-year comparisons, the two designated historical slopes and all historical endpoint pairs ending by 2022. The additional Japanese extract was independently transcribed. See [source checks](sources.md), [initial tables](first/) and the [subsequent challenge](challenge-scope.md).

The comparison against the chapter now checks 5,284 numeric fields in 994 rows across 15 tables. All agree to an absolute tolerance of $10^{-8}$. The initial comparison routine omitted the additional 2024–25 single-year Japanese comparison. Adding that key resolved the failure. The frozen first pass is unchanged. The separate reconstruction and the chapter's results share many input cells. Matching digits alone cannot detect a shared source error.

## Korea

### What rose and what fell

The 15–29 leaver stock without current employment fell by 87 thousand from May 2022 to May 2026, as that population's size fell by 688 thousand. Its nonemployment share rose by 2.700 percentage points. The change in the share without post-school experience was +2.927 points and the change in the experienced share out of work was −0.228. In the last year these contributions were +1.559 and +0.463. People with experience and out of work decreased by 8 thousand even in that last comparison. Changing denominators matter in both directions. The contribution gap is also positive for several windows of declining nonemployment. It cannot serve as a stand-alone deterioration index.

I treated each count at first as a rounded level with an independent half-thousand tolerance. The coupled check additionally requires $G=E+U=H+N$ at a date. Given $G$, the admissible $U$ interval is the intersection of its printed band with $G$ minus the printed employment band. The analogous intersection gives $N$. For a fixed $G$ each linear numerator is extreme at a corner. Between clipping points the resulting fraction has form $A+B/G$, so only the endpoints and the integer center of each $G$ band are needed. These are marginal ranges, with other rounding constraints omitted.

The 2026 release reports a one-year increase of 2.1 points, equal to $31.1-29.0$ from its rounded rates. The [coupled interval](first/kr_ranges.csv) for the underlying difference is 1.993826 to 2.030785 points. A single nearest-tenth rounding of a difference inside that interval cannot give 2.1. Differencing rounded rates can. The count-center change is 2.021771. The contribution ranking survives both rounding checks. These ranges describe publication precision only.

### Could the three broad age weights explain the increase?

This is an exploratory restriction test. Ages 15–19, 20–24 and 25–29 have known numbers of school leavers but unreported counts without experience in the tables used here. Let $p_i,q_i$ be baseline and terminal age shares among leavers. A candidate unchanged set of within-age rates $r_i$ must satisfy $0\leq r_i\leq1$ and $\sum_i p_i r_i=n_0$. Maximize $\sum_i q_i r_i$ by filling baseline mass $p_i r_i$ in decreasing order of $q_i/p_i$. Transferring any available mass from a lower ratio to a higher one improves the objective. Reversing the order gives the minimum. These extrema are sharp for those margins alone.

Using normalized age cells and the printed baseline $N/G$, the largest implied 2026 share is 13.8141% from 2022 or 14.3837% from 2025. The printed counts give 15.1636%. Replacing aggregate $G$ in both dates by the sum of its age cells yields the same ordering in [the denominator check](second/age_profile_restriction.csv).

The review also relaxed every rounding constraint in the direction most favorable to a composition explanation. Denote the printed counts by lower-case letters and the unit by one thousand. An upper bound for the terminal count predicted by baseline rates is

$$
M=\max_{0\leq r_i\leq1}
\left\{\sum_i(g_{1i}+0.5)r_i\ \bigg|\ \sum_i(g_{0i}-0.5)r_i\leq n^{\rm count}_0+0.5\right\}.
$$

The same sorting rule solves this larger problem. The upper bounds are 554.759 and 577.530 thousand against a terminal minimum of 606.5 thousand. Dividing the shortfall by the largest terminal $G$ gives the first row below. Reversing time, minimizing projected baseline counts with terminal rates and reversing the rounding allowances gives the second. The third averages the two lower bounds. All displayed guarantees are rounded **down** to three decimals.

| Lower bound for within-age change, points | 2022–26 | 2025–26 |
|---|---:|---:|
| Terminal age weights | 1.292 | 0.723 |
| Baseline age weights | 1.204 | 0.708 |
| Midpoint weights | 1.248 | 0.716 |

[Exact computations](second/age_relaxation.csv) reject a pure shift across these three age groups for the rounded survey estimates. They cannot tell which group changed. Changes in the exact ages inside a band, the time since leaving school, schooling, selection or sample variation remain possible.

### Does a larger stock without experience establish longer waiting?

The survey defines current nonemployment duration for people without experience from the date of school exit. Let $D$ be the number out of work at least a year in $U$. The unknown overlap with $N$ lies between $\max(0,N+D-U)$ and $\min(N,D)$. Both extremes follow by filling the short and long duration cells in opposite orders. At printed binary margins the intervals are 0–565 thousand in 2025 and 0–605 in 2026. Applying the limits to rounded centers alone leaves a consistency question since some displayed components fail to add.

The review constructed [two allocations per date](second/duration_witness.csv) using a common set of unrounded counts compatible with the reported $G,E,U,H,N$, five duration bins, two duration subtotals, their count changes and associated rounded level percentages. The source inputs and pseudo-counts are explicit in [challenge.py](challenge.py). Displayed percentage-point changes match subtraction of printed rates. Assigning all long cases to the experienced in 2025 and as many as possible to the inexperienced in 2026 gives a rise of 604.6 thousand in long nonentry. Reversing those assignments gives a fall of 565.4 thousand. These are logical witnesses for selected margins. Neither is a likely allocation or an estimate of a transition. Cross-tabs or histories could rule them out. An increase in the stock without post-school experience does not identify an increase in year-long first-job waits.

## Japan

### Which departure counts can be reconciled?

Starts and final cumulative losses agree across the industry and duration tables in the matched extracts. Earlier losses can differ. In 2022 the duration table has 54,237 first-year losses versus 53,840 in the industry table. By the second cutoff the comparable totals are 107,482 and 107,215. This discrepancy makes it impossible to preserve both industry second-cutoff totals and all duration-year totals simultaneously. The ministry tables alone do not assign the discrepancies to industries.

The review evaluated two conditional reconciliations. Let $A$ be first-year national losses from the duration table, $C_I,C_R$ the fixed later cumulative losses in information and the rest. The information first-year cell $i$ must satisfy

$$
\max(0,A-C_R)\leq i\leq\min(A,C_I).
$$

For a full annual reconciliation hold only the final cumulative sector totals. The region is sharp since each sector's residual can be distributed over the later annual totals up to their capacities, assigning the rest to the other sector. For a first-year-only reconciliation preserve all later cumulative sector totals, using the nearest one as the cap. The corresponding second-year increments and every later increment are then nonnegative. This latter check deliberately drops the conflicting annual restrictions. When year one is the final horizon, both versions retain its observed split.

The gap in continuation growth decreases in the later cohort's $i$ and increases in the earlier cohort's $i$. Thus opposite endpoint choices attain the extremes. The first row uses the industry series as printed. The other rows substitute the national duration first-year total. Ranges below are rounded to the nearest hundredth.

| Information growth less rest, 2022–24, percentage points | June 2025 | June 2026 |
|---|---:|---:|
| Published industry counts | 5.94 | 6.42 |
| Each sector's first losses can only rise or stay fixed | 5.82 to 6.88 | 5.65 to 7.46 |
| Preserve all later cumulative losses, allow offsets | −3.91 to 19.84 | −13.91 to 30.82 |
| Preserve only final cumulative losses, allow offsets | −3.91 to 38.13 | −13.91 to 50.44 |

### How much offset would overturn the sign?

In the [additional threshold test](decision-check.md), count the total downward revision mass across the two sectors and two cohorts. Let $e,f$ be national continuation totals after substituting the duration counts in 2022 and 2024. Let $k,l$ be corresponding information continuation counts. The growth gap has the sign of $le-kf$. Start at the most adverse allocation with zero downward corrections. A one-person reduction in 2022 information losses increases $k$ by one and lowers this expression by $f$. A one-person reduction in 2024 rest losses lowers $l$ by one and the expression by $e$. Other downward adjustments go in the opposite direction. Since $f>e$, the minimum required correction is $\lceil(le-kf)/f\rceil$ if capacity allows.

The [witnesses](second/revision_stress.csv) need 2,294 downward corrections under the first extraction and 2,226 under the second. In each case the entire adjustment fits the 2022 information cell, which becomes 1,650 or 1,718 respectively. One fewer leaves the gap positive. This quantifies a sensitivity under explicit restrictions. It gives no probability of reporting error. The industry comparison survives the observed published update, while a unique revised sector timing pattern remains unidentified.

## Reproduction

From the study directory run `python3 -B review/verify.py`. This checks the study inputs, review design, initial and supplemental outputs and the named chapter tables using the Python standard library. The first implementation can run separately with `python3 -B review/independent.py`. Neither invocation contacts a remote service or changes the study. All references in the review point to the installation within the chapter. Public digests verify the files as distributed.
