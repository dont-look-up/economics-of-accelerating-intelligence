# WP03 · When does faster displacement increase total time out of work?

**Theory note T1 · 14 December 2026 · Synthetic experiments · Not peer reviewed**

A faster rollout can put more people out of work at once, yet reduce total time without work. A single badly timed hiring slowdown can also mimic congestion. We derive a way to distinguish the two mechanisms inside a model by comparing the slow rollout with a portfolio of differently timed fast rollouts. The portfolio is a mathematical counterfactual. Observing only two time series does not recover it.

## 1. Which effect?

Take a unit mass of initially employed workers. A nonnegative flow $d_t$ loses employment at the end of month $t$. Its members become eligible to re-enter next month and leave this cohort permanently on re-entry. No one enters twice. The sum of inflows is $D$. Write $x_0=0$ and let $F_t$ denote the mass remaining after matching but before new inflows.

$$
x_t=F_t(x_{t-1})+d_t,\qquad W(d)=\sum_{t\ge1}x_t.
$$

W has units of person-months per member of the initial population. Divide by D for the mean per displaced worker. A stock is measured at month end. An exit at the first opportunity means one month in the stock. This is a fixed-displacement experiment. It does not derive job destruction from adoption. There is no wage, utility, entry, inactivity, or employment effect on outsiders. The latter matters when successful placements take jobs from another applicant. See [Crépon et al., France, randomized placement study](https://economics.mit.edu/sites/default/files/2022-08/121106%20jd%20paper.pdf) for a design addressing such spillovers. The distinction between entry and exit hazards follows the question in [Shimer, NBER 13421](https://www.nber.org/papers/w13421).

The slow schedule L spreads D uniformly over months 1–60. Each $B_j$ spreads D over one 12-month block, $j=1,...,5$. The central fast schedule is $B_3$, months 25–36. The central and slow mean displacement dates are both 30.5. Their cumulative displaced inflows integrated through month 60 both equal $30.5D$. They have different start and end dates.

## 2. A sign theorem with calendar effects

Suppose each remaining-stock function is increasing, vanishes at zero and satisfies $0\le F_t(x)\le r x$ for one $r<1$ on $[0,D]$. All sums are then finite by geometric domination. Allow arbitrary common calendar shocks that preserve these conditions.

**Proposition.** If all $F_t$ are convex, the average lifetime stock across the five fast schedules weakly exceeds the lifetime stock under L. If all are concave the inequality reverses. For linear maps the average agrees exactly, even when re-entry varies by calendar date.

**Proof.** The pointwise average of the five inflow vectors equals L. Assume at the previous date that the L stock is no larger than the mean of the five stocks. Applying the common increasing map preserves the inequality. Jensen's inequality bounds the map at the mean by the mean of its values under convexity. Adding the average inflow preserves the ordering. Start at zero and sum over dates. Under concavity reverse both inequalities. Strict inequality follows if a strictly curved period sees distinct lagged stocks. The reasoning also works for arbitrary weighted mixtures. It does not order two unrelated paths merely because their peak speeds differ. QED.

Let $\bar W$ be the average of the five fast outcomes. The observable target in a two-schedule experiment decomposes as

$$
W(B_3)-W(L)=[W(B_3)-\bar W]+[\bar W-W(L)].
$$

The first term measures the central block's timing relative to alternative dates under the same mechanism. It vanishes under stationary maps with full follow-up. The second isolates the effect of pooling flows under common maps. It vanishes under linear maps. The terms may interact with the same shock. Neither is a structural parameter without further assumptions. An economy with policy feedback specific to the announced schedule violates the common-map assumption. An arbitrary mix of concave and convex dates has no guaranteed sign.

## 3. What baseline outcomes cannot identify

For $k=0.02$, define the matching rate and stock transition by

$$
h_b(x)=p\left(1+b\frac{x}{k+x}\right),\qquad F_b(x)=x[1-h_b(x)].
$$

All cases share the rate p at zero, with k equal to the stock at half the asymptotic change. Negative b represents crowding and positive b represents enhanced matching, for example if employers search more intensively in thick markets. These are rival reduced forms. The data in this archive do not select one. In particular k is a synthetic scale, not a threshold estimate.

$$
F_b'(x)=1-p-pb\left[1-\frac{k^2}{(k+x)^2}\right],\qquad
F_b''(x)=\frac{-2pbk^2}{(k+x)^3}.
$$

With $0<p\le 0.5$ and $|b|\le0.8$, all derivatives of first order lie between zero and one, bounded strictly below one at fixed positive p. Every case is stable. A larger peak is consistent with all three curvature regimes. The matched local derivative $1-p$ is insufficient to identify even the sign of the lifetime contrast.

A further diagnostic follows by summing inflows and matches. In the stationary model

$$
W=D/p-b\sum_{t\ge1}\frac{x_{t-1}^2}{k+x_{t-1}}.
$$

As D tends to zero the correction is at most $|b|DW/k$, hence of order $D^2$ for fixed p and k. Small shocks contain weak information about the term driving the comparison. Simulations near the linear case may therefore agree while large-shock extrapolations differ.

## 4. Numerical results

The unit is the initial worker. Set D and p each to 0.10. Percentage columns are separate maxima. Last columns are differences in months, fast less slow. All inputs are hypothetical.

|b|Fast peak %|Slow peak %|Gap at 60 months, cumulative|Lifetime gap|
|---:|---:|---:|---:|---:|
|−0.8|7.944|2.956|0.4846|0.4460|
|−0.4|6.853|2.070|0.2348|0.1164|
|0|5.980|1.664|0.1068|0|
|0.4|5.278|1.428|0.0348|−0.0567|
|0.8|4.709|1.271|−0.0093|−0.0885|

At b = 0.4 the evaluation date alone reverses the cumulative comparison. In the stationary linear case both sums equal D/p. This equality survives arbitrary common, time-invariant duration dependence if all cohorts have the same finite mean duration, as proved in the [pilot review](../../series/reviews/RD01-review.md).

Now replace the entire rate in month 37 with 0.05 for every schedule. At b = 0 the lifetime gap becomes +0.02175 solely from timing. At b = 0.4 the timing term is +0.02437 and the pooling term −0.05618, leaving −0.03182. These diagnostics are an exploratory extension after the [protocol](protocol.md). They use 120 shock dates, three replacement rates and five curvature values. The test for each path uses the flow identity above with the shock period removed from the sum and $(p-q)x_{t-1}/p$ added for that date. Tests use synthetic paths only.

## 5. Empirical design and threats

A prospective test would need predetermined waves of equivalent rollouts, such as a genuinely randomized allocation of limited implementation teams across comparable local markets. Randomize a slow schedule and each of the five fast blocks within a common calendar and stratify on pre-period hiring. Count displaced and non-displaced applicants, filled and newly posted vacancies, competing exits, repeated spells and employment in neighboring markets. Estimate the equally weighted mean of block outcomes minus the slow-arm mean, alongside the central comparison. Treat markets as assignment clusters, track attrition and report randomization inference. A pilot is required to estimate cluster variance before setting sample size. No such assignment is claimed here.

The randomized estimand would be an intention-to-treat effect of deployment. It tests the structural proposition only if the induced inflows average to the slow schedule and matching maps are invariant conditional on market history. Failing either check invalidates a pure curvature interpretation. Conditioning on realized displacement may itself introduce selection. Examine preannouncements, migration, sector-specific shocks and anticipation. If lifetime follow-up is unavailable, report the finite contrast and tail bounds separately. With permanent exit and no lower bound on re-entry the upper bound may be infinite.

[Evidence entry E19](../../series/evidence/evidence_matrix.csv) suggests prior work on queues under rapid AI diffusion. Full text comparison is outstanding. We claim no priority for a congestion mechanism. The contribution examined here is narrower, a calendar-balanced inequality and its failure conditions.

## 6. Reproduction

Run in this directory with Python 3.14.1, no packages.

    python3 speed.py
    python3 decomposition.py
    python3 -m unittest -v

[Focus](synthetic_focus.csv) uses the centered 60-month frame. [Grid](synthetic_grid.csv) uses a separate 240-month frame for all six durations and three alignments. Identical schedules at 240 months are retained with all three labels. [Linear shocks](synthetic_calendar.csv) and [decomposition](synthetic_decomposition.csv) cover months 1–120 in the 60-month design with post-ramp follow-up. The tail after stopping is bounded by the current stock divided by the lower bound on the re-entry rate. We require this to fall below 1e−11. These deterministic computations validate implications and implementation, not real-world parameters. The planned second code review was interrupted. The same AI process wrote this note and its checks.

## Kurzfassung

Im Modell lassen sich zwei Fragen trennen. Fällt die schnelle Umstellung zufällig in eine ungünstige Konjunkturphase? Und finden viele gleichzeitig Suchende langsamer oder schneller Arbeit? Dazu vergleichen wir den langsamen Verlauf mit fünf zeitversetzten schnellen Verläufen. Der durchschnittliche Vergleich beseitigt bei linearen Übergängen den Einfluss gemeinsamer Kalenderschocks. In allen fünf Modellvarianten ist die Spitze beim schnellen Übergang höher. Die gesamte Dauer ohne Arbeit kann dennoch steigen, gleich bleiben oder sinken. Welche Variante reale Arbeitsmärkte beschreibt, ist offen.
