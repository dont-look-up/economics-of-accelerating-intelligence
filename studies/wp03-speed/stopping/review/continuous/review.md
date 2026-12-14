# Independent load-one numerical audit

14 December 2026. I used the WP03-R design and the November [Levy Yeyati paper](https://borowiecki.dev/pdf/2611.38254), arXiv:2611.38254v1, especially equations (1)–(23), §§4.1–4.4 and 5.1, Tables 3 and 8 and Appendix B. No other solver or simulation results were consulted. This is a new numerical calculation using reported parameters. No recalibration, microdata check, uncongested counterfactual or policy extension is included.

## Reproduction

Run the following in this folder with a standard C++17 compiler.

    c++ -std=c++17 -O2 -Wall -Wextra -pedantic audit.cpp -o check
    ./check

The reference output is in out.txt. Run ./check undamped to reproduce failure.txt (exit code 1 expected). The initial undamped mapping converged at speed 0.30 but failed at speed 1 after 300 sweeps on the first grid, with sup defect 0.081886. As recorded in plan.md, I then used relaxation 0.35 on both paths and required the full unrelaxed update to be at most 1e-11. This numerical failure says nothing by itself about existence or uniqueness.

I integrated the three stock ODEs forward by classical Runge–Kutta using the analytic displacement flow and the backward Bellman ODE by the same four-stage scheme. Its reverse-time right hand side is r(J/H−V)+χ log(1+exp(γ−λV))/λ−βV. At the terminal date I solved the stationary equation by bisection with zero queue and constant future wage. Half-step extrinsic inputs use linear interpolation, so a fourth-order global claim is unwarranted. The infinite discounted wage integral F(t) is a backwards recursion exact for linearly interpolated wages held flat after the terminal date. Each group's moving horizon is evaluated as F(t)−exp(−βT)F(t+T), using the exact remaining fraction of the interpolation cell. Simpson integration through year 100 gives stock-weighted slope, discounted costs and adoption benefit. For the latter I integrated the discounted adoption derivative divided by αL β (1−a0). The omitted tail is bounded by 9κ exp[−100(κ+β)] / [(κ+β) αL β (1−a0)], below 7e−13 at both speeds. The cost horizon is held fixed, not a proof of an infinite-horizon cost bound.

## Findings

The primary normalization uses the B.1 weighted products H=13.4446164564, B.2 weighted hazard 1.2646905089, χ=0.293 and printed (γ,λ)=(43.78,59.11) throughout. The installed capacity at both speeds is 0.02625, as implied by the peak flow at speed 0.30. Monetary costs are expressed in baseline annual earnings units per initial worker.

| Steps per year | Slow exit | Fast exit | Market hurdle | Welfare hurdle |
|---:|---:|---:|---:|---:|
|20|.07984288|.26033726|.11986530|.07258249|
|40|.07984359|.26033942|.11986245|.07258084|
|80|.07984377|.26033996|.11986173|.07258042|

At 80 steps, the two discounted benefit terms are 30.18751508 and 37.67975230. Exit costs are 0.17849248 and 0.78925591, and adjustment costs 0.22730510 and 0.51457421. Their differences divided by the gain in benefit give 0.08151950 and 0.03834223. Welfare credits 58% of forgone exit earnings, with no change to the adjustment component. The slow stock-weighted slope is 2.821815, within rounding distance of 2.82.

* The shares round to the §5.1 values of 8.0% and 26.0%. The slow share differs from the finer calibration target .07966 by +.000184, beyond half its last digit.
* The market and welfare hurdles differ from Table 8 by +.000362 and +.000210, both beyond half their last printed digit. Market rounds to .120 as in Table 3. Welfare rounds to .073 instead of .072, and the market exit component to .082 instead of .081. All four focal entries pass the design's materiality checks. Grid changes are too small to explain the remaining discrepancies.
* Holding the stopping rule fixed but using printed H=13.44 and ρ=1.265 or 1.26 gives hurdle pairs (.119839,.072604) and (.119743,.072534), respectively. Neither variant recovers Table 8 precision. Rounding in unobserved inputs, recalibration and implementation conventions remain possible explanations.

Largest share or hurdle change between 40 and 80 steps is 7.14e−7. On the primary finest grid over both paths the maximal mass error versus 0.35(a(t)−0.10) is below 4e−13. No stock failed the sign test. Through year 100 the largest centred interior derivative residual across the two speeds drops from 1.32e−5 to 8.24e−7 for Bellman and from 3.31e−5 to 2.32e−6 for stocks (20 to 80 steps, rounded up). The finest sweep residuals are below 8e−12 from the main start. Changing initial continuation from 0.8 to 0.4 or moving the boundary from 120 to 160 leaves the four focal outputs unchanged within 1e−10. These checks support numerical stability near these scenarios without certifying a unique global solution.
