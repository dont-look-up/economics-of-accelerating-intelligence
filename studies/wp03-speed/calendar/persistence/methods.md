# Identification and numerical certificates

WP03-C, appendix C4 · 15 December 2026 UTC. All results concern the stated family. The row conditions do not single it out. [Plans and main findings](README.md) · [Data](sources.md) · [Second implementation](review/review.md).

## What is observed

Let $P_t$ have origin in month $t-1$ and destination in month $t$. Divide each row of the nine counts by its own sum. Write $w_t=w_{t-1}P_t$ for a hypothetical closed population. The main initialization uses the normalized origin counts of January 1995. The equal initialization uses thirds at that date. For current $j$ in U or N use

$$
r_{jt}=\Pr(E_{t-1}\mid j_t)=\frac{w_{E,t-1}P_{Ej,t}}{w_{j,t}}, \qquad
p_{jt}=P_{jE,t+1}.
$$

The paired E, U and N counts are measured in thousands. They exclude movement into and out of the population universe. Consecutive tables need not have matching shares. The local variant reinitializes the previous shares separately from every table and obtains the same reverse probabilities as direct column conditioning. It is a set of local restrictions with no guaranteed single population behind them. For the main calendar, the largest discrepancy between consecutive observed endpoint and origin distributions is 0.109 percentage point or less in total variation (TV). The largest difference between a propagated and measured endpoint is below 0.383 point for the main initialization. Both diagnostics use the three reported statuses as the denominator.

## The family preserves the rows

Conditional on $j_t$, let $a$ be the probability of employment both one month before and one month after. With $r,p$ as above, define

$$
\ell=\max(0,r+p-1), \qquad u=\min(r,p), \qquad
a=(1-|\theta|)rp+|\theta|\begin{cases}u&\theta\ge 0\\ \ell&\theta<0.\end{cases}
$$

These are the exact cell limits of a two-by-two table with the given margins. The hazards of next employment are $h_R=a/r$ and $h_O=(p-a)/(1-r)$, where R is a recent job and O is no job last month. The data have interior $r$. Keep the original conditional U and N split upon failure to enter employment, multiplying by $1-h$ for the corresponding stratum. The conditional E row is fixed. Order the five states as E, UR, NR, UO, NO. A transition from E to either nonemployment state produces R. A transition from any other state to nonemployment produces O.

The mixture $rh_R+(1-r)h_O=p$ preserves the E destination. The fixed split preserves both remaining destinations. The only inflow to recent nonemployment comes from E at the observed rate. This proves by induction that the propagated population produces the same three-state rows and reverse shares at every date for every calendar of choices in this family. It does not prove equality of three-month tables. For the linked and equal references, the program also checks every five-state stock against the next one. The largest numerical check over all reference rows is below $1.74\times10^{-16}$.

The hypothetical entrant does not affect these background flows. In the arrival experiment, the loss observation is UR. In the anonymous experiment, it is U with RECENT membership mixed in the observed proportion, so the first step uses the U row directly. During the first spell all later nonemployment states have type O. First observed E stops that clock. In survey calculations E remains a live state. An E arrival allows a job change without observed unemployment. Neither interpretation counts hours or earnings.

## Dates, outcomes and sign conventions

There are 369 contiguous months and 310 possible entry dates with at least 60 observations remaining. For start $s$, slow arrivals are uniform at offsets 0 through 59. Fast arrivals are uniform at offsets 24 through 35. Both sum to one and have mean offset 29.5. For a permitted age limit $H$ the probability of no E observation since entry $b$ is $S_b(i)$ for $i=0,\ldots,H-1$, with $S_b(0)=1$, and is set to zero outside that interval. For weights $d_b$ the stock is $W_t=\sum_b d_b S_b(t-b)$. Its sum over the 119 calendar observations is the average restricted wait. Taking the maximum of $W_t$, its value at offset 59 and its sum through that offset gives the other outcomes. The maximum of a difference would be a different statistic.

* **diagnostics.csv** gives the two TV errors in percentage points, followed by linked and local reverse probabilities in percent. **checks.csv** gives the maximum discrepancy multiplied by $10^{15}$.
* **starts.csv** gives the two waits and four fast-minus-slow gaps at age limit 60. **grid.csv** summarizes 251 starts for each rule, age and metric. Wait and through60 use months per entrant. Peak and at60 are fractions of the cohort. **reversals.csv** separates a change of sign, the magnitude of the new contrast, and the change in the contrast. Grid signs use $10^{-9}$ as absolute tolerance.
* **targets.csv** gives minimum TV in percentage points at each of the nine parameter values with U entry and free timing. **published.csv** contains the external table of 18 histories, in percent. Its two samples overlap. **screen.csv** and [source notes](sources.md) identify the observations. Display rounding never stands in for sampling variability.

## Why the continuous reversal counts are certified

On either signed half let $x=|\theta|$. Every live row is affine in $x$. For each possible start, compute the wait backward. With $d$ transitions left put $B^{(0)}_0=\mathbf{1}$. In the degree-$d$ Bernstein basis, where the time argument of the rows advances one month in the continuation,

$$
B^{(d)}_i=\mathbf{1}
+\frac{d-i}{d} Q_0 B^{(d-1)}_i
+\frac{i}{d} Q_{\rm edge} B^{(d-1)}_{i-1},\qquad 0\le i\le d.
$$

Terms with a zero multiplier are omitted. This follows by multiplying the lower-degree basis by $1-x$ and $x$. The two live coordinates are U and N. The recent row is used only on the last backward step, $d=59$. The contrast weights for the 60 consecutive entries are $4/60$ for the middle twelve and $-1/60$ otherwise. Each weight has that sign because the middle starts enter both schedules. All probabilities are generated from the integer counts using rational arithmetic, then bracketed by multiples of $1/S$ with $S=10^{24}$. Each operation in the nonnegative recursion rounds down for lower and up for upper. Negative weights exchange the endpoints. The remaining denominator is $60S$.

A polynomial lies in the convex hull of its Bernstein coefficients. If that does not resolve its sign, de Casteljau subdivision at one half, rounding outward at each step, produces tighter bounds. A strict sign on all first differences proves monotonicity. Opposite endpoint signs then identify one simple crossing. Trailing exact zero coefficients with all other coefficients strictly on one side certify an endpoint contact. A contact alone does not count as a reversal. The sign of the baseline multiplies the contrast. Adding 0, $10^{-9}$ or 0.1 gives the three reporting margins. A negative value satisfies the corresponding strict reversal condition.

At depth 35 the code stops on an unresolved root. The first attempt to totally order all dyadic brackets encountered overlaps for the tolerance margin near +1. We retained these brackets. In a cluster of intersecting brackets, count all entries before exits for an upper bound and take the exact parity change for the next interval. Count each start only once within a cluster. An open interval outside the clusters attains the same maximum, checked again at a dyadic midpoint. No within-cluster order is claimed. **roots.csv** stores absolute numerators with the sign of the half reported separately. **continuous.json** gives the common denominator, maximum coefficient width, open intervals, witnesses, contacts, ambiguous orderings and counts. A start can reverse and later return to its original sign.

## Linked histories and the effect of changing the comparison group

Take reported next-E rates in percent for people with a specified sequence of three previous statuses. If a partition of those histories and a common calendar distribution suffice, rates within a partition cell agree. For observed range $D$, the smallest worst error is $D/2$ at the midrange. Rounding each displayed rate to a whole percent lowers this error to $\max(0,D-1)/2$. As a probability bounded between zero and one is a permissible TV score, the remaining spread in percentage points is also a lower bound on the TV in percentage points between date distributions needed to reconcile the most distant rates with a common monthly hazard. It need not be attainable at observed hazards.

**memory.csv** lists each cell of five partitions. All keep current status. Recent retains the previous employment bit. Last pair retains exact previous status. Either retains whether either of the two earlier dates was E. Both bits retains each of those two employment indicators. The letter O groups U and N. The first and last histories report the two extremes with lexical tie breaking. For **admissible.csv**, allow each history separately to mix any of the 278 candidate dates around the modern sample. For each date the two affine segments are monotone in one direction for the recent and the opposite direction for the other stratum. Invert the two requirements that some date can reach the highest lower display edge and some date can attain or undershoot the lowest upper edge. Intersect the restrictions across groups. A lower limit above the upper limit is infeasible. A dot denotes a cutoff outside the support, or a month field inapplicable to combined groups. This is a relaxation of the common-weight condition.

**relax.csv** discards the common parameter. At a given date any stratum of conditional size $s$ with next-employment rate $h$ must satisfy $sh\le p$. Its rate can be at most $\min(1,p/s)$. Use the lower display edge as $h$. With $m=\max(0,sh-p)$, the minimal one-sided allowances to restore this inequality are $m$ on the conditional rate $p$, $m/h$ on the share $s$, or $m/(1+h)$ if both may move by the same absolute allowance. The choice of most favorable month is separate for each column. The formulas use probabilities. CSV rates are in percent and shifts in percentage points. A zero shortfall permits the inequality alone. It offers no guarantee of a simultaneous table or an admissible panel under actual weights.

## Fitting a single parameter to surveys

For three nonnegative shares summing to one the TV equals the largest absolute coordinate difference. Given $\theta$, let $C_w(\theta)$ be the convex hull of all date and entry-status vectors for survey $w$. The 36 potential entry dates are survey-specific. Retain the correct extra step for February 2000. Each survey can have different entry weights. Within each profile solve

$$
\min_{-1\le\theta\le1} \max_{w\in J}
 \min_{z\in C_w(\theta)} \operatorname{TV}(y_w,z).
$$

A separate $J$ omits each survey in turn. The U variant places everyone in UR at entry. EU includes E and UR vertices, with arbitrary dependence between status and date. The point target is the vector of printed values divided by its sum. The alternative display set uses the intersection of the unit simplex with the three original intervals of half-width 0.05 percentage point.

A lower bound on a closed parameter cell uses one survey and one terminal score $a$ in $[0,1]^3$. Subtract from $a\cdot y$ the highest reachable expected score, or a conservative upper bound on that expectation. Work backward, relaxing the common choice to independent choices in each date and state. On either signed half it suffices to compare the two endpoints at every step since the transition is affine. Allowing all dates and eligible initial states gives a bound for any mixture. Minimize the target score over the display polytope vertices for a simultaneous rounding allowance. Take the smallest lower bound on the verified cover. An upper bound uses one fixed parameter across all surveys and an explicit feasible mixture for each. Interior triangle containment also certifies zero distance when all three orientations have the same strict sign.

**fits.json** stores 28 profiles, sharing 94 distinct cell records. Coordinates on the parameter line have denominator $2^{32}$. Each record contains both endpoints, a survey and a score. Mixtures use zero-based date indices. The search uses ordinary arithmetic. Its checker reconstructs the full cover and every witness, reading decimal weights as fractions and renormalizing. After interpolation each of the two live probabilities has flooring error below $2/S$. The E residual then yields TV error at most $4/S$. One more unit covers flooring the next expected score. Maxima and probability weights do not amplify the prior sup error, so the allowance after $d$ steps is $5d/S$. The orientation bound is eight times the largest coordinate error by expanding each product of differences in the two-by-two determinant. The box and point certificates are separate. **pooled.csv** reports outward point bounds in percentage points, the rounded-target lower bound, covering cell count, candidate parameter, and a survey giving the largest witness upper error. The difference between bounds is computational. **mixtures.csv** displays the two complete-survey fits at limited precision. Consult the certificate for the actual weights. In an interior triangle a strictly positive margin certifies the existence of exact weights independent of the display approximation.

## Peak experiment

For a given entry and fixed subsequent U/N path, the probability of surviving the first transition is nonincreasing in the parameter. Each subsequent survival factor is nondecreasing. All remaining factors are nonnegative. For a cell $[l,r]$ one can bound every survival from below using $r$ at the first step and $l$ thereafter. Reverse the choices for an upper bound. Add over paths and entrants. Take the largest calendar lower bound for the fast schedule and subtract the largest upper bound for the slow schedule. This bounds the difference between the two maxima even if they occur on different dates. The inequality continues to hold under changing parameters in the cell. The opposite extremes at different ages need not be feasible in one population.

**peak-cover.csv** gives a contiguous 243-cell cover spanning $[-1,1]$ after 484 cell evaluations, with dyadic endpoints on a $2^{-24}$ grid. The minimum numerator of each leaf and its limiting start give the lower certificate. **peak-min.csv** gives the global bracket, one parameter numerator and denominator and the two peaks used for the upper witness with their calendar dates. Integer masses use denominator $60S$. Bounds are propagated outward on each live row. Prefix sums at a fixed date aggregate the cohort masses. Exhaustive maximization covers 119 dates per start. The earliest date wins a tie.

**switch-paths.csv** gives the separate peaks and their dates under the chosen calendars. The two switch dates refer to the **origin** months for the first live transitions. The positive range coincides with the twelve fast arrivals for the aligned rule. The three fixed variants refer to zero-based indices of the start defining that range. **switch.csv** reports counts and extrema. **bands.csv** applies the two opposing age envelopes on a symmetric interval. Its flags identify the last verified positive and first nonpositive bound within the search precision. **onset.csv** describes the 65 prescribed amplitudes for a single selected start. Switch peaks and gaps are fractions of one cohort. The band and onset results concern different questions.

## Independent check and remaining threats

The [independent implementation](review/scope.md) had the same designs and primary data. It uses a different recursion and root transformation. Run these commands from this directory.

    (cd review && python3 -B verify.py ../.. && shasum -a 256 -c SHA256SUMS)

The [report](review/review.md) also derives a sharper interpretation of the adjacent missing-month exercise. Its first-pass timing and the later change of materiality metric are recorded separately. Agreement on the common inputs cannot resolve survey attrition, measurement revisions, representativeness, omitted histories, or calendar transport. The later pooled, linked and peak certificates use separate checks within the main analysis. They have no claim to external replication.
