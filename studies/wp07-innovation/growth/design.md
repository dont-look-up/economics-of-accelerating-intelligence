# WP07-D · Before numerical evaluation · 2026-12-14

Scratch extension to WP07 v0.1. Internal protocol, no external registration. The v0.1 Jones check and multiplier-cap examples are already known. No trial of this vintage system preceded this document. The parent received the planned equations and classifications before implementation. Theory and parameter choices are exploratory. Numerical checks concern integration and accounting, without inference about empirical parameters.

## Model and claims to check

Keep human proposal effort fixed. Effective stock x=A^b (b>0, normalized at one). Histories of x and installed efficiency K equal one for t≤0. For k,h,μ>0 and fixed positive τ,L, p>1, q≥0, F≥1 possibly infinite, use

    x' = min{k x(t−τ)^p, h K(t)}
    K' = μ[min{x(t−L)^q,F} − K(t)].

Time in years. h equals economic validation energy per year times initial throughput per energy unit, normalized by starting stock. K is the installed throughput per joule index. F is a capacity per joule ceiling, with no numerical claim about feasibility. A fixed energy flow differs from a fixed cap on research productivity per worker in the historical pilot.

### Proof before computation

Method of steps with the smaller delay gives positive bounded solutions on each finite interval. The installed index is a trailing exponential average of a nondecreasing frontier, so 1≤K≤min{x(t−L)^q,F}. Consequently x grows at least linearly. Finite F forces K→F and x/t→hF by eventual proposal slack. When F=∞ and q≤1, x'/x≤h and x(t−τ)≥exp(−hτ)x(t), so eventually proposals are slack. For q<1 the relative derivative tends to zero, every fixed-lag ratio tends to one, and dominated convergence of the moving average gives K/x^q→1. Integrate the derivative of x^(1−q) to obtain the equivalent [(1−q)ht]^(1/(1−q)). At q=1 sandwich the eventual linear system between multiples of (1,r/h)exp(rt), where r(r+μ)=μh exp(−rL). Positive comparison follows interval by interval using the explicit moving average for K. The positive root exists uniquely by monotonicity.

For F=∞, q>1, take z=log x. For each (m,d)=(p,τ),(q,L), monotonicity implies z(t)≤m z(t−d)+O(log t) by integrating through t. Iterating along steps d bounds limsup log(z(t))/t by log(m)/d. For any ε>0 the final ε of integration and the preceding ε of vintage replacement give x(t)≥ε min{k x(t−τ−ε)^p,h(1−exp(−με))x(t−L−2ε)^q}. Thus z(t)≥min{p z(t−τ−ε),q z(t−L−2ε)}−C. For any positive γ below both enlarged-lag log rates, z(t) dominates D exp(γ(t−T)) from a sufficiently late T onward. Choose D larger than C divided by the smaller strict expansion margin, T large enough for the initial history, then induct by the shorter enlarged lag. Take ε to zero. This proves an exact double-log rate governed by the smaller ratio. No empirical claim of q>1, no finite-time divergence and no implication for GDP.

On every finite horizon a sufficiently high F gives exactly the same history as F=∞. A constant positive lower bound on joules per validated stock increment can therefore be invisible throughout a sample. Equality is a hard-floor result. Smooth floors should yield proximity, not exact equality. Compare a harmonically smoothed frontier x^q/[1+(x^q/F)^4]^(1/4) normalized to initial efficiency one (adjust the factor so its limiting ceiling is exactly F), and smooth complementarity (a^−4+b^−4)^−1/4. The hard bottleneck can fail if some research bypasses verification.

## Deterministic stress design

Use x units (b=1), k=.4,h=.2, p=1.5. Cross q={.75,1,1.25}, F={8,∞}, (τ,L)={(1,2),(4,1)}, μ={.25,1}. Each design is synthetic, intended to span regimes. Evaluate x, K, and log x/t after 0.5, 1, 2, 5, 10 and 25 years. Compare monthly, twice monthly and four times monthly time steps. Require maximum absolute change in log x at year 25 below 0.001 from 24 to 48 steps/year, else refine and report failure. Use RK4 with linear interpolation on aligned grids. Cross-check the 25-year values with independent first-order integration at 2048 steps/year on a subset (q=1,1.25, τ=1,L=2, μ=1, both F levels), max log discrepancy 0.01. No asymptotic inference from the short run.

Diagnostics: exact linear x for F=1, exact pre-lag solution through min(τ,L), numerical root versus last-year log growth after 150 years at q=1 (both lags/turnovers, tolerance 1e−5), x' near hF after 150 years at F=8 (all designs, relative tolerance 1e−4), and fixed horizon equality at a constructed cap twice the maximum sampled frontier (same grid). For q=1.25, τ=1,L=2, μ=1 repeat F=8 and infinity with separate and combined smooth substitutions. Test nonpositive delays. Distinguish proven asymptotics from finite-grid checks. Archive failures. External feedback, policy and country calibration deferred.
