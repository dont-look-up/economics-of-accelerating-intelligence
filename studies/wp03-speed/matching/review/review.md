# Independent dynamic review · interpretation and numerical evidence

## What the model establishes

The lifetime and peak questions have different answers in these equations. Across the eleven assigned settings and all 15 pairs of durations within each, the faster ramp produces the higher peak of excess applicants in this calculation. Lifetime excess instead rises in six settings, ties in the accounting control, and falls in four. The sign in any one setting is the same for its 15 lifetime contrasts. These are designed paths under specified equations. There is no stochastic sampling scheme or estimated exposure process here.

For the nominal 12-month change versus 60 months, signs below are faster minus slower. Lifetime columns are in stock-months. A positive ordinary component indicates a larger signed integral of b−B for the faster schedule. Peaks and month-60 entries are stock units.

| Setting | Lifetime total | Ordinary | Exposed | Peak total | Month-60 total |
|---|---:|---:|---:|---:|---:|
| Base | .017720 | −.015956 | .033677 | .035285 | −.008990 |
| Fixed recruiting | .150408 | .056943 | .093466 | .046065 | −.014713 |
| Immediate tracking | 0 | 0 | 0 | .025007 | −.006666 |
| Delayed tracking | .015590 | −.004463 | .020053 | .031417 | −.006645 |
| Nonlinear response 1 | −.045875 | −.058462 | .012586 | .029945 | −.008483 |
| Nonlinear response 4 | −.141907 | −.116462 | −.025444 | .021897 | −.007092 |
| Direct recruitment | .000755 | .002360 | −.001605 | .024826 | −.006226 |
| Impairment | .026774 | −.013253 | .040027 | .037413 | −.011190 |
| Priority | .006953 | −.019566 | .026519 | .026615 | −.006402 |
| Repeated displacement | −.195813 | −.072073 | −.123741 | .045517 | −.022893 |
| Combined | −.180198 | −.065923 | −.114275 | .030144 | −.015044 |

Rounded columns need not add exactly. `first/contrasts.csv` retains unrounded calculations and the four channels in the signed aggregate decomposition. Dates are measured from the common exposure start. Month 60 occurs 48 months after the shorter ramp ends, exactly at the longer ramp's end. Neither window matches elapsed time since completion. The longer 120- and 240-month runs have delivered just one-half and one-quarter of D at this date. No continuation has been added to the month-60 level.

## Why the comparisons differ

1. **Same throughput, different peaks.** With immediate matching capacity the ordinary path remains fixed. Exposed person-time equals D/h=.4 for every ramp. A faster arrival process nonetheless raises the transient peak. This example rules out a theorem asserting that a higher peak necessarily entails a larger lifetime loss.
2. **Recruitment can absorb or reverse congestion.** At fixed V the shorter schedule raises both peak and lifetime burden by direct comparison. In the setting with response coefficient 1, the contribution of the mismatch wedge to the lifetime difference is +.006657, whereas the additional recruitment response contributes −.052532. That accounting reverses the lifetime sign. Holding the assigned direct boost η fixed across schedules cancels its integrated term but still changes the time profile of capacity. With the direct boost the ordinary contrast is negative for 6 versus 12 and 6 versus 24, positive in the other 13 ordered pairs.
3. **Ordinary and exposed person-time have separate meanings.** In the base setting the two lifetime ordinary deviations are .110054 and .126010. They are both positive even though the difference is negative. The delayed tracking case instead has deviations −.004664 and −.000202. Both are negative, as the signed ordinary identity in `proof.md` requires for the stated parameters. Short-lived crowding can coexist with later relief as previously activated capacity persists. This signed integral is distinct from the integral of the positive part of b−B.
4. **Repeated loss is an endogenous treatment margin.** The repeated-loss contribution to the 12-minus-60 difference is −.217885 in its single-channel experiment. It dominates the positive mismatch contribution .022071. The process scales the reentry hazard by c and exposes only y. Faster ramps can leave fewer reemployed people at risk. Equality of initial displacement D is therefore compatible with different numbers of total transitions. Treating this comparison as equal total displacement would obscure the mechanism.
5. **Weights and duration.** Effective search E and the number X diverge when w or k differs from one. In the priority experiment the mismatch and composition contributions are +.022864 and −.015911. In the impairment experiment they are +.014479 and +.012296. A weighted match-flow identity alone cannot determine the applicant-time effect without the composition correction.

## Interpretation under adversarial assumptions

A vacancy here is an adjustable recruiting state with a specified target. The equations contain no employer optimization, financing constraint, profit condition, lagged cost of raising capacity or depletion of V upon a match. Unlimited activation can therefore shorten measured search at no recorded resource cost. The fixed-V and nonlinear alternatives expose sensitivity to that closure. An empirical interpretation would need a measurable unit of capacity and a design separating exogenous demand from recruitment responding to observed search.

The variable y tracks successful exits of the exposed population. There is no corresponding employment or participation state for ordinary applicants. Their exogenous inflow hB continues indefinitely. A change in b can describe crowding within that open pool. It does not identify losses in employment, earnings or welfare for a fixed population. The ordinary equation also assumes that ordinary and exposed people share the same aggregate friction apart from the stated efficiency weights. Composition, local vacancies, on-the-job search, nonparticipation, matching of jobs to skills and repeat risk outside the ramp are additional margins the model omits. The stock identities cannot validate these assumptions.

The absence of a wage, consumption or policy objective prevents ranking the schedules by social cost. Concentrated displacement can create larger transient needs even when its total applicant-time integral is smaller. Conversely the signed crowding measure credits every later month of ordinary relief equally. Truncation or discounting would define a different estimand.

## Numerical review and provenance

The independent implementation uses Cash–Karp fifth-order weights on a regular grid. The exposure and post-exposure phases meet exactly at T. It tracks the ordinary and recruiting deviations directly. Employment y is integrated independently of the identity X+y=D A. Sixteen substeps per month sufficed under the stated refinement test on all 66 paths. Across the 8- and 16-step calculations the largest lifetime difference was below 1.51×10⁻¹¹ and the largest peak-level difference was below 1.15×10⁻¹². The maximum omitted absolute tail bound was below 10⁻¹¹ stock-months. The analytic controls differed from the lifetime calculations by less than 10⁻¹¹. The largest error in X+y=D A was below 4.7×10⁻¹⁵. Each integrated identity was within 10⁻¹¹. These are deterministic checks of the implementation with finite precision. They give no empirical confidence interval.

A first pass overrode a valid numerical ordinary peak with the ramp-end value for fixed recruiting. The post-ramp closed form exposed this mistake before comparison. `correction.md` and `superseded/` retain it. The corrected 12-month fixed case peaks in ordinary excess at month 15.452260 with level .022611, after the total peak at month 12. The corrected and original lifetime integrals, detailed channel integrals, month-60 values and ramp-end stocks agree byte for byte. The correction also improved handling of numerically flat maxima. Mesh comparisons of reported peak dates can still differ by one sixteenth of a month. On nearly flat paths the range of near-maximal candidate dates can be much wider than that difference. Calendar precision should reflect this.

The first two calculations, including the timing correction, were developed without viewing the study lead's numerical results. The specification and its limitations are in `design.md`. `FIRST.sha256` covers the corrected independent calculation. `python3 -B paths.py` replays seven tests and all eight CSV tables with the standard library. Python 3.10 or later is required. The statistical work and the mechanism calculations remain separate.
