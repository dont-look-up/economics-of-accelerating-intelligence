# WP07-D · Research acceleration under a verification energy budget

Research draft extending WP07 0.1. Primary finding V4 gives the exact double-log growth rate of validated work when both feedback powers exceed one, both lags are positive and efficiency is uncapped. V5 shows why any finite history alone can be uninformative about whether that regime will persist. All runs are synthetic.

- [Manuscript](paper.tex) and [German summary](DE.md)
- [Design and prior analytical argument](design.md)
- [Evidence and limitations](evidence.md) and [discovery queries](search.tsv)

## Reproduction

From this directory run the following. Only standard-library Python 3.10+ and local TeX are required. Verified using Python 3.14.1 and TeX Live 2022 on macOS. No network, external data or randomness.

    python3 vintage.py
    python3 figure.py
    mkdir -p build
    pdflatex -halt-on-error -interaction=nonstopmode -output-directory=build paper.tex
    pdflatex -halt-on-error -interaction=nonstopmode -output-directory=build paper.tex

Use the optional --write flag on both scripts, in order, to replace the CSVs. Table 1 rounds the sensitivity table to three decimals. The chart uses synthetic_figure.csv directly. Synthetic paths report elapsed years, x and K as indices, log_rate = log(x)/t, and diff columns as absolute changes in log x at successively finer grids. Asymptotes list slope or last-year log difference at 150 years. Sensitivity flags encode separate changes to frontier and production. Equivalence lists constructed F, maximum absolute x difference over the hard-cap history and terminal log difference under a smooth ceiling. Infinite F appears as inf.

## Design changes and review

The prior design was written after the first theory note but before evaluating the new code. This is an internal sequence, not a third-party time stamp. All prespecified checks passed. The design proof's finite-F sentence requires q>0 when F>1. At q=0 the effective ceiling is one. The manuscript explicitly handles this edge case. The four planned regimes, grids and tolerances were unchanged. After the run we added the illustration at monthly frequency sampled from the 48-step path, root derivatives, expanding-energy and bypass examples, and a smooth convergence argument. These are exploratory extensions. The smooth frontier uses [(1−F⁻⁴)y⁻⁴+F⁻⁴]⁻¹⁄⁴ to match both endpoints. Interpolation and Euler checks test arithmetic within the assumptions. No physical upper bound or feedback elasticity was estimated.

|Review item|Response and outstanding issue|
|---|---|
|Pre-existing mathematics|AMR Theorem 10 already treats scalar power-like feedback. The two-channel argument is given directly. A thorough priority review remains pending.|
|Implementation and proof share an authoring process|Six checks include a second integration scheme. Independent code replication and human proof review are open.|
|Transportability|No cross-site or cross-border empirical panel. The mathematical counterexamples preclude direct extrapolation from the site to the world.|
|Hardware capacity could be bypassed|The manuscript derives how even a small independent recurrent bypass can overturn the cap conclusion. Whether that channel is feasible remains unmeasured.|
|Absolute energy per unit depends on index choice|The normalization fixes a mapping to verified work. Without an invariant quality measure, q and F cannot be read from benchmark trends.|

No public release or external submission performed for this scratch extension. The parent series handles versioning and publication.
