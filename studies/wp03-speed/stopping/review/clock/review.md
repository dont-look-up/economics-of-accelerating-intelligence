# WP03-R independent check | 14 December 2026

Scope frozen in precheck.md. Read only the project design and external materials before computing. No comparison to project outputs or inspection of its implementation. I use published simultaneous-onset margins as restrictions and bound an alternative policy comparison. This does not independently recover those restrictions from a stopping-equilibrium solver. The proof concerns load one, speeds 0.30 and 1 and the specified accounting criterion.

## Which delay?

Let X be time to an arrival randomly sampled from remaining displacement at speed one. By (1)–(4), its survival is 10/(9+exp(t)), and arriving mass is .315. Therefore E[X]=log(10)/.9 by integration. A share p of the entire envelope is reached at log(9p/(1−p))/k. The .50 date is the peak, not the median remaining arrival, which occurs at .55. With baseline share .10 held fixed until onset, delays matching .50, the mean and .90 are respectively 5.126857, 5.969665 and 10.253715 years.

By (18), B(k)=E[exp(−βX/k)]/(αβ). At equal mean dates the slow path is a strict mean-preserving spread of the delayed fast path. Indeed the latter arrival is the common mean plus .30 times the deviation of the former from that mean. Strict convexity gives a smaller discounted benefit for delayed fast adoption for every positive discount rate. The conclusion needs no numerical solution. The equal-mean delay lies above the benefit switching delay log(F/S)/β, with F=B(1), S=B(.30). The ordering relative to the .50 date requires parameters.

check.py integrates the discounted survival subtracted from 1/β, dividing by α. On [0,100], the absolute second derivative of discounted survival is bounded by (β+k)² since the survival is at most one, the logistic hazard is at most k and its logistic derivative gives |S''|≤k². The composite midpoint error before dividing by α is bounded by 100 h²(β+k)²/24 and the omitted tail by 10 exp(−100(β+k))/(β+k). Rerun at fivefold spacing. These are quadrature bounds with a numerical allowance, not certified interval floating point. Results S=30.18751508, F=37.67975230, each within 0.000001. The switch is 5.542361 years. Relative benefits zF−S with z=exp(−βd) are +.505914, −.511585 and −5.185053 respectively.

## Partial identification from printed costs

With stationary primitives, rolling age horizons, zero pre-onset queue and no investment or anticipation response before displacement, costs and benefits both shift by z. Delay is an imposed pause outside (1). Costs are relative to the initial state, so no additional pre-onset flow enters. Common-horizon truncation would require an explicit tail check. If age, capacity or destination wages change during the pause this experiment ceases to be a pure translation.

Let C be waiting plus (1−ξ) times exit losses. Table 8 gives only the simultaneous difference G=Cfast−Cslow. It implies G=(F−S)[(1−p).1195+p .07237] with p=ξ/.58. Allow ±.00005 and ±.000005 respectively, multiplying by absolute weights, including extrapolation for ξ=.72. At delay d the difference is zG−(1−z)Cslow. Multiplying G alone by z would overstate the difference.

**An analytic upper bound on Cslow.** At load one Φ=Z sech²(.30(t−t50)/2), Z=.02625. For U≥u₀=Z log(5)/1.26, completions are at least .8Z. Integrating the positive excess of inflow over .8Z since the last upcrossing, or bounding it by the same integral over the full line, gives

    U ≤ u₀ + (4Z/.30)[√.2 − .8 atanh(√.2)] < .055316.

Thus r>.44119 per year. Discounted mass balance from (7) gives ∫ exp(−βt)U(t)dt ≤ .315 αβS/(β+.44119). Wages never exceed one and the earnings multiplier is below .946, so waiting costs are below .451. The reported slow exit share of 8.0% at one decimal percent, the ceiling J≤13.45, and mass .315 give exit costs below .342 for the reported horizon. Any extension past year 100 is negligible under this envelope because U decays at least at rate .44119 apart from inflow bounded by .945 exp(−.30t). Hence

    zG − (1−z)[.451 + (1−ξ).342] ≤ ΔC(d) ≤ zG.

At ξ=.58 the analytic lower bounds exceed .3313, .3006 and .1596 respectively. Even allowing rounding, positivity holds through the .90 delay for all ξ in [0,.72], by checking both endpoints and the rounding kink .58. At .50 a gain of .10 or less loses. At the switch and beyond through .90 no nonnegative gain compensates. This statement must stop somewhere. For sufficiently long delays ΔC becomes negative because the entire fast path is discounted away. A zero-gain policy could then win solely by postponing losses. This is not a permanent ban or an estimated optimal delay.

A sharper preplanned numerical comparison replaces each interval's inflow by its maximum and removes withdrawals. With x=exp(ρU/Z), x'=ρ+(ρΦ/Z−ρ)x solves each interval exactly. Its endpoints bound the within-step peak. Discount and integrate the peak for an upper sum, then hold all unprocessed and future arrivals at year 100 forever for a tail bound. At the printed weighted hazard and calibrated .07966 slow exit share this gives waiting below .29510 and exits below .33742. Conditional ξ=.58 differences fall in [.36065,.44172], [.33422,.42708], [.21279,.35982]. The looser analytic check above is supplementary and avoids depending on the last digits. Bounds condition on published margins being internally consistent, with no allowance for an unknown original discretization bias or sampling error.

## What the UI evidence anchors

Valletta's published Table 5B column 2 has a sign error corrected officially in 2015. The corrected ten-week effect is −.00514 (SE .00224) on monthly exits to nonparticipation. The earlier Federal Reserve version already has the negative sign. Table 2 agrees on .171 total, .078 employment, .093 nonparticipation for the long-duration 2007–11 job-loser proxy. Eligibility is proxied, not verified benefit receipt. This is not a randomized trial of permanent withdrawal. The slope mapping uses an immediate stream, 52% replacement, quarter persistence and a probability-equivalent hazard, as the paper discloses.

I get 2.81702 and χ=.29284. Supplementary diagnostics varying one assumption at a time indicate the fragility of an empirical interpretation.

* Transforming just the reported effect ±1.96 SE through (31)–(33) gives [.412,5.211]. This is neither joint inference for the calibration nor an uncertainty interval for the policy result.
* Assuming 13 weeks remaining entitlement, unchanged discount and survival rates and the same reduced form would discount the extension by exp(−(β+hU)/4), raising the inferred slope to 4.994. The logistic local derivative cannot exceed χλ/4=4.330 at printed parameters. Recalibration would be essential. This example does not identify a better lag.
* Under constant competing hazards within each month, the withdrawal intensity is −12 log(1−u)n/u for total u and withdrawal n. Updating both monthly transitions using Table 5B columns 1–2 and leaving the stream discount fixed yields 3.044. These marginal effects and descriptive levels need not describe the same individual. This is a diagnostic only.

Weighted arithmetic from Appendix B yields H=13.44462, ρ=1.26469, exit=.07965846. The paper's 1.26 and 1.265 correspond to different precision. These checks do not validate WIOA spell selection, CPS coding, the persistence bridge or capacity. Two fitted moments alone do not prove global uniqueness of the nonlinear equilibrium calibration. The earnings-based net gain is not a direct utility or GDP measure. Nonwork weights .58 and .72 in Mas and Pallais use different denominators and cost concepts. Comparing them is scenario analysis.

## Verification paths

* Eduardo Levy Yeyati, [November 2026 paper](https://arxiv.org/abs/2611.38254v1), [38-page copy inspected](https://borowiecki.dev/pdf/2611.38254). §§2–3, §4.3 eqs. 31–33, §5.1, B.1–4, C.3 Table 8. The mirror is not a version-pinned archival URL.
* Robert G. Valletta [2014](https://doi.org/10.1186/2193-9004-3-18), Table 2 col. 1 and [p.17 Table 5](https://d-nb.info/1096006359/34#page=17) panel B, [2015 correction](https://doi.org/10.1186/s40173-015-0031-z) §1. [Federal Reserve WP 2014-13](https://www.frbsf.org/wp-content/uploads/sites/4/wp2014-13.pdf) PDF pp. 41 and 44, Tables 2 and 5, checked independently. Same research family.
* Mas and Pallais [2019, journal p. 123](https://scholar.harvard.edu/sites/scholar.harvard.edu/files/pallais/files/laborsupply.pdf#page=13), indexed page checked for the different earnings and cost concepts. No full independent table audit.
* Targeted searches 14 December 2026 for Valletta Table 2 rates, Table 5 PBD, 2015 erratum, Mas Pallais nonwork 0.58/0.72. No original data downloads. Run python3 -B check.py with assertions enabled and compare checks.txt. All source constants embedded, no network required.
