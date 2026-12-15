# WP03-L · Audit of the advice evidence

Internal second AI computation. The paper versions, coefficients, outcome signs and design came first. No original implementing code or output was seen until the first independent solution was sealed. The later checks explicitly use additional information. This is a numerical and interpretive audit of reported statistics, without access to the underlying regressions or individual data.

## Central judgment

Advice can change who succeeds at a given exposure. This alone cannot certify a change in the number of matches. Denmark provides the cleanest variation here in how many other applicants were treated. Its fitted **relative advantage** weakens for several outcomes as exposure rises. A control change is needed to infer even the fitted change for a given treated group. Recovering an aggregate gain over a no-program market would additionally require a support point outside the observed exposure range, a population weighting rule and a mapping from the included job seekers to everyone affected. No such gain, or corresponding loss, is identified by these calculations.

The [source audit](sources.md) records versions, selection, ambiguous definitions and access limits. The archive preserves unsuccessful sensitivity restrictions, as well as successful reconstructions.

## 1. Denmark

An arm’s low-exposure direct estimate is $\alpha$. Write $\delta$ for its interaction with a higher intensity, and $\gamma$ for the change faced by a control. The three distinct quantities are $\alpha+\delta$ within the higher intensity, $\gamma+\delta$ against recipients in the low tercile, and $\delta$ for the change in relative advantage. For occupational recommendations and any job finding in the high tercile they are −0.9, −1.3 and −1.9 percentage points. The high relative level for hours is −11.5 and for earnings −DKK 1,782. These use the September 2023 paper. All nine fitted continuous zero crossings lie between .716 and .829. Display rounding does not move any of them outside the .30–.86 range. The fitted zeros do not estimate policy tipping points.

Let $q_i$ be the net coefficient on regressor $i$ after combining repeated terms, and $s_i$ its reported SE. Every positive semidefinite correlation matrix is a Gram matrix of unit vectors. Conversely any such vectors give an admissible correlation matrix. The SE of the sum is therefore the length of a vector sum with freely chosen orientations and lengths $|q_i|s_i$. These lengths can align to give their sum. A dominant length can oppose all the others, or a polygon can close when no length dominates. For independent length intervals $[l_i,h_i]$ the exact minimum and maximum are

$$
\max\left(0,\max_i[l_i-\sum_{j\ne i}h_j]\right),\qquad \sum_i h_i.
$$

To see attainability for a zero minimum, start with all lengths at their upper endpoints. If one dominates, lower it to the sum of the rest, feasible under the displayed condition. For positive minimum use its lower endpoint and the other upper endpoints. Independent coefficient rounding adds its own absolute radius to each side of the widest normal-multiplier interval. These are projections given the diagonal alone. The different extrema need not hold simultaneously and additional reported joint tests could constrain them.

For the −0.9 pp direct estimate, the possible SE spans .4 to 1.8 pp at printed precision and .3 to 1.9 pp after rounding allowance. The widest 1.96 projection is −4.724 to +2.924 pp. Among 18 shifts, five clear an unadjusted two-sided .05 cutoff. The high-tercile recommendation interactions for hours and earnings clear the nine-test cutoff under both references. Among all eighteen, only earnings clears under a normal reference, and none under $t_{97}$. These decisions survive half-digit perturbation. The degrees of freedom are a sensitivity choice. The linear forms and the families were examined after the reported estimates were known.

[mixtures.csv](first/mixtures.csv) adds all medium-to-high pairs to the requested comparisons. A linear contrast is affine in the two sets of weights. A lower rounded projection subtracts a weighted absolute-value expression and is concave. The upper is convex. Their extrema in the relevant directions occur at vertices. For equal arm composition the probability region is a rectangle or triangle. For free composition, at fixed totals every arm mix is a convex combination of pure choices, after which only the extreme totals matter. The code checks the six projected endpoints for all 48 subsequent domains. For hours at high versus low, the fitted equal-mix range across the unit square is −32.8667 to −0.6, compared with −48.3 to −0.6 when each side can choose its own mix. The envelope accounting for covariance and sampling precision covers zero. Arbitrary assignment weights and realized commuting exposure remain distinct.

## 2. Survey denominators and the US example

**Initial weak-information set.** Assume unweighted binary employment. For an arm with $N$ reached participants, a wave count $1\le n\le N$ and integer employed count $k$ require $k/n$ to round to the published mean. The usual sample variance is $k(n-k)/(n(n-1))$. Check its squared display interval separately. For the pooled column sum all three numerator and denominator counts. With arbitrary response overlap, each wave size at most $N$ and their sum at least $N$ suffice to cover all $N$ people. A cyclic allocation of the three groups of observations across $N$ slots proves this. The eligibility split by enrollment date remains unobserved. The initial enumeration imposes no arm-specific third-wave calendar totals. It relaxes the coverage condition when one or two item responses may be absent.

At 1,725 records and half-unit closed intervals, the means and sample SDs leave 1,496,231 aggregate count profiles. These are distinct margins, with no probabilities placed on them. First-survey observed differences between the AI-assigned and other groups span +7.0653 to +7.9514 pp. Completing all missing outcomes arbitrarily gives −47.00 to +54.13 pp. Using population SDs is incompatible with the displayed entries, as a binary population SD cannot exceed .5. The first stage assumes three-decimal reporting with suppressed trailing zeros for A.5. It is retained even though stronger conditional checks became possible.

**Nested-margin challenge.** Assume, separately, that A.9 gives the available reports by arm and A.12 omits just one of them. The missing preference report would then belong to the AI arm. Allow its wave to be unknown. With 1,725 employment observations these margins leave three profiles from binary means, and one with sample SDs. The latter survives either half-up or nearest-even ties. If one employment item is missing, no admissible 1,724-row table remains under the arm caps. With two missing, six tables satisfy the binary and sample-SD tests plus both margins. None can impose the same denominators on all three activity means. This is precisely why it is unsafe to transfer the ANCOVA size to the descriptive table.

**No transferred denominators.** Require only common item denominators, unweighted binary employment, and nonnegative integer counts of applications, interviews and offers in A.5. A denominator gives each printed mean an interval of admissible integer totals. For each variable, add the three wave intervals and test intersection with the pooled interval. There is no individual linkage in this calculation. Given these assumptions, contiguous integer intervals and the lack of other cross-variable restrictions suffice. Even allowing each wave as many people as enrolled in its arm, there is one surviving table. This conclusion holds with the literal decimal precision of each figure and also with three decimals throughout. The result is conditional on the sharing and rounding assumptions. It does not establish actual response for any person.

| Arm | Employed / reports, first | Second | Third | Total reports |
|---|---:|---:|---:|---:|
| Generic | 79 / 157 | 69 / 123 | 83 / 141 | 421 |
| Preference | 77 / 158 | 68 / 124 | 85 / 151 | 433 |
| AI | 77 / 142 | 62 / 112 | 90 / 149 | 403 |
| Combined | 102 / 171 | 81 / 129 | 106 / 168 | 468 |

The [derived margins](counter/reconstruction.csv) independently recover A.9. Wave totals are 628, 488 and 609, which reconcile with A.12 under the nested hypothesis. Under the three-decimal convention and A.4 respondent ceilings, employment paired with applications alone or interviews alone yields the same solution. The recovered application totals are compatible with A.7's conditional positive counts and one-decimal means.

**Missingness.** The first survey was initially accessible on day 28 in both calendar designs. The unadjusted respondent difference is $179/313-156/315=7.66469$ pp. Among 561 and 556 original enrollees the missing counts are 248 and 241. If their corresponding employment fractions are $a$ and $b$, the completed difference is

$$
D(a,b)=\frac{179+248a}{561}-\frac{156+241b}{556}.
$$

Over the unit square the endpoints are −39.4956 and +48.0565 pp. Equal missing proportions give at least +3.84975 pp. When $b-a\le d$ the continuous minimum is $\min(D(0,0),D(1,1))-d\min(248/561,241/556)$. The first reversal requires $d\ge.08881591$. Exhausting all 60,258 pairs of missing success counts gives minimum adverse difference $22/241$ with counts 0 and 22. This compares two pooled assigned groups. It does not identify the study's ANCOVA coefficient or a population response to eligibility.

The chapter’s subsequent arm-specific odds model was verified separately. At a common multiplier the pooled and preference-balanced signs are positive throughout. Five exact evaluations per policy identify the two polynomials of degree at most four after clearing the denominators. Every coefficient of each displayed numerator and denominator is positive. With independent arm multipliers the first continuous pooled reversal occurs at about 1.413646 and the integer set first spans zero at $5467/3770$. Integer endpoint changes were checked by listing all attainable within-arm ratios. Spanning zero does not require zero to be an attainable lattice point.

## 3. Swedish measurement check after disclosure

I initially identified the conflicting descriptions on pp. 19 and 46. I subsequently saw the chapter's second-moment argument, code and target values. The following is a separate verification and extension of that argument.

Assume the same sample for both outcomes, one unweighted observation per user and an intercept plus treatment indicator. With $p_g=n_g/N$, group mean $\mu_g$ and $r_g$ the group mean of $Y(1-Y)$, the within-group variance with divisor $n_g$ is $\mu_g(1-\mu_g)-r_g$. Thus for HC0 or HC1 factor $f$ the reported error satisfies

$$
\sum_g r_g/p_g=\sum_g \mu_g(1-\mu_g)/p_g - Ns^2/f .
$$

Multiplying the nonnegative terms by each group's squared share gives bounds on $R=E[Y(1-Y)]$ using the smallest and largest allowed squared shares. The two-group minimum of $a/p+b/(1-p)$ is $(\sqrt a+\sqrt b)^2$. The maximum over a closed interior share interval occurs at an endpoint. The code uses rational bounds on the square root, liberal display rounding and exact squared-error checks for the examples. The third column cannot be binary under either error formula at any group share. This statement concerns the assumed formula for the printed SE. It is silent about its inferential validity.

- With balance up to a single observation, the first column has at most 2.817% interior values if fractions count at most 15 binary months. The third has at least 33.54% interior values because $Y(1-Y)\le1/4$. Under nesting $Y_3\le Y_1$, every interior third value implies a positive first value. Removing interior first values leaves at least **30.72%** with $Y_1=1$ and $0<Y_3<1$ under either HC convention. This event is not a contradiction. Under the binary reading it can mean that someone earned in some but not all months. Under the alternative reading it may mean earnings throughout but a shorter continuous spell.
- A different event needs neither nesting nor the monthly grid. Let $D=|Y_1-Y_3|$, $u=E D$, $p=\Pr(D>0)$, and let $g$ lower-bound the difference of the two means in absolute value. If $r$ lower-bounds $R_3-R_1$, then $r\le E[D(1-D)]\le u-u^2/p$. The first step uses $|1-Y_1-Y_3|\le1-D$ pointwise. The second follows by Cauchy on the nonzero support. When $g>2r>0$, the function $u^2/(u-r)$ increases for $u\ge g$. Consequently $p\ge g^2/(g-r)$. At the near-half split at least **34.88%** differ in value in some direction. This is a conservative implication of common bounded outcomes, rather than a distinction between competing labels.
- Table 2's group sizes rounded to thousands, if transferable, imply controls from 121,709 through 122,500 allowing ties at both ends. The half split is outside this interval. Under this additional sample hypothesis the first lower bound is still 30.17% and the second 34.55%. Registration definitions may prevent that transfer. The chapter's ±1 pp scenario covers the entire range.

The original example, the new [closed-interval example](sweden/joint.csv) and a [strict-interior example](strict.csv) all pass both HC rules and the mean, difference and percent checks. The first new split includes an endpoint tie at 123,500. The strict calculation uses 121,710 and 123,499. With six-month ticks, the third variable takes 0, 1, 4 or 6. The binary first variable equals 6 for any positive third tick. A distinct fractional version changes one pair of ticks $(0,0)$ to $(1,0)$ and one $(6,1)$ to $(5,1)$ per group. These are compatible ordered variables. They need not satisfy a more restrictive definition of an actual employment spell. Neither the adjusted columns nor the actual survey calendar are fitted.

## 4. Replication and record

From the advice directory run `python3 -B review/compare.py`. This requires standard Python 3.10 or later with assertions active. For a separately staged review supply `--chapter PATH`. The check creates temporary files and reads the archived inputs, without regenerating the chapter's outputs in place.

| UTC on 15 December 2026 | Protocol and result | Scope |
|---|---|---|
| 06:06:56–06:09:11 | [Plan](plan.md), [first freeze](FIRST.sha256) | Danish contrasts and multiplicity, other reported estimates, US response totals and weak count restrictions before seeing primary code |
| 06:11:34–06:12:46 | [Bridge](bridge-plan.md), [freeze](BRIDGE.sha256) | A.12 suggested after first results, with independent A.9 and A.7 checks |
| 06:13:26–06:14:06 | [Count challenge](counter-plan.md), [freeze](COUNTER.sha256) | Reconstruct without fixing total margins after observing a candidate |
| 06:16:04–06:16:57 | [Sweden](sweden-plan.md), [freeze](SE.sha256) | Post-disclosure moment check, broader inequality and additional examples |

The digests preserve the local order without external proof of timing. The final comparator checks all 219 initial rows against the sealed first pass, six endpoints across 48 policy domains, Swedish moment and bound calculations, US record counts, 56 odds rows, seven thresholds and both common-multiplier sign claims. The first independent and primary Student calculations used the same angular identity. The comparator also integrates the original density numerically as a different check. Other than rounding there was no discrepancy in matched computations. The largest difference over 2,185 numerical field checks was $8\times10^{-11}$. Scope checks, exact rational assertions and source comparisons are additional. [Sources](sources.md) documents version limitations and unresolved endpoint differences.
