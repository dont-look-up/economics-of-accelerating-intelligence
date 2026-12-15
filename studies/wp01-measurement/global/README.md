# WP01-G · When a country row represents a region

[English manuscript](paper.pdf) · [LaTeX](paper.tex) · [Numerical and source index](records.md)

Research draft 0.2. The unit of observation changes what can be learned about uneven diffusion of generative AI. [Deutsch](DE.md) · [original analysis plan](design.md) · [critical checks and responses](review/response.md) · [input terms](../../../shared/data/README.md).

The displayed gap in AI User Share between upper and lower GDP-per-resident quarters of 141 matched economies grows by 1.0114 percentage points from the Q1 to Q2 2026 columns. Its proportional change is fragile. Most lower-quarter labels share their entire displayed trajectory with at least one other label. Under conditional pooling models it is possible to reverse even the sign of the absolute change for latent national rates. Identifying a population-weighted contrast may require information about members **outside** the target population. These are measurements of use and algebraic sensitivity results. They provide no estimate of displaced hours.

The 2025 technical paper marks all 36 repeated labels as regionally imputed. Those labels cover 69.13% of lower-tail residents aged 15–64 and 0.07% of the upper group. [The marker audit and joint analysis](imputation/README.md) document a subsequent check. Neither these flags nor path equality establishes the 2026 weights.

## Audit trail

|Decision|Public record|
|---|---|
|Original descriptive contrast, before computation|[16b475a](https://github.com/dont-look-up/economics-of-accelerating-intelligence/commit/16b475adc5bf8ffdd36631dc122f430510e5891a)|
|Replicated paths and sensitivity after inspection|[26bd1e6](https://github.com/dont-look-up/economics-of-accelerating-intelligence/commit/26bd1e6f539e683636d3ec705ff5594298a99631)|
|Exploratory value of releasing separate data|[7ae2f99](https://github.com/dont-look-up/economics-of-accelerating-intelligence/commit/7ae2f9937197b16f275bbfd14d8b9da98b0ba374)|
|Exploratory ordering across three measurement systems|[3d35505](https://github.com/dont-look-up/economics-of-accelerating-intelligence/commit/3d35505712eea1c77d4a331935e4971657ffe954)|
|Uncertain aggregation rules and noisy answers|[86ab62f](https://github.com/dont-look-up/economics-of-accelerating-intelligence/commit/86ab62fccbfbf1b80ca4ca49fc0417715fd08e0b)|

All are internal records. The extensions were motivated by earlier findings. No random assignment, testing of a sharp null, stochastic survey error model or external registration is implied.

## Running the study

Python 3.10+ standard library, no optimized mode. Run inside this directory.

```sh
python3 -m unittest -v
python3 review/dual/independent.py
python3 review/dual/compare.py
python3 review/dual/witnesses.py
python3 -B review/reconcile.py
(cd review/hidden && python3 -B check.py && shasum -a 256 -c SHA256SUMS)
(cd employment && python3 -B -m unittest -v && shasum -a 256 -c SHA256SUMS)
```

The parent test suite independently rechecks the 11 printed tables against their numeric inputs and regenerates each parent numerical table in a temporary directory, including the three survey comparisons and release design. To inspect a separate run use all three commands below. Published results are under [results](results).

```sh
python3 analyze.py --out build/check
python3 information.py --out build/check
python3 survey.py --out build/check
diff -r results build/check
python3 -B figure_data.py --out build/display
diff -r display build/display
python3 -B uncertainty.py --out build/check-disclosure
diff -r disclosure build/check-disclosure
```

Recreate [the 2024 weights and usage panel](data/frame.csv) from original pinned releases and the included [2024 age projection](data/age2024.csv) using the [acquisition instructions](../../../shared/data/README.md). Replace `/path/to/upstream` with that directory. The first pair works without any live URLs. The remainder requires the exact age archive and workbooks.

```sh
python3 prepare.py /path/to/upstream build/panel
diff data/frame.csv build/panel/frame.csv
python3 prepare.py /path/to/upstream build/panel --live-age
python3 survey.py --extract /path/to/upstream --out build/panel
diff -r data build/panel
python3 review/audit.py /path/to/upstream
```

## Reading the files

* [data/frame.csv](data/frame.csv) maps all WDI economies, both extra Microsoft labels and WLD. Empty means unavailable. The 20 explicit name mappings are in [prepare.py](prepare.py). WDI region and income metadata come from the age archive. GDP, total population, age 15–64 and employment are fixed to 2024. The four usage columns are percentages of a working-age population. Prior columns are the earlier Q1 publication. Candidate groups C1–C6 are exact duplicate histories sorted by numeric trajectory. C2 is the published example in Misra et al. (2025) §2.4. No inference of actual national values from these labels.
* [members](results/members.csv), [coverage](results/coverage.csv) and [regions](results/regions.csv) distinguish eligible units, tails and common-weight sample. The region denominator is the sum over observed WDI member economies for that series. The world denominator is the source world series. Missing values are excluded from both regional sums. World share is a coverage approximation, especially for sparse employment and ambiguous territories.
* [contrasts](results/contrasts.csv) includes endpoints, gaps in points, ratios and natural log changes. `n_low` and `n_high` count labels even under unique-trajectory weights. [Deletions](results/deletions.csv) hold cutoffs fixed. [Errors](results/errors.csv) uses independent endpoint errors in points. Thresholds include equality. [Checks](results/checks.json) includes a vintage audit, country change checks and alternative fixed-age aggregations.
* [Pool cases](results/pools.csv) use [sharp conditional bounds](bounds.py). [Witnesses](results/witnesses.csv) are hypothetical extrema, never data. `example` varies C2. `all` varies six groups. `except_missing` holds C4 fixed. C4 includes GUF with no age weight. Under age conservation in the all case we drop that pool's two equality constraints while retaining the change and support bounds. Dropping GUY removes its target coefficient. [Information](results/information.csv) uses a common cap on change heterogeneity, no monotonicity and identical costs. Missing age is last in the population-first heuristic.
* [EU rates](data/europe.csv) include row locators. In the persons workbook use column B of “Figure 1 - map” for people and C–F of “Table 1” for the second tabulation of all firms and small, medium and large firms. In the firms workbook use D of “Figure 2” for primary all-firm rates. [Age inputs](data/eu_age.csv) include cell coordinates in “Figure 2 - population groups” and “Figure 3 - purposes” of the persons workbook. [Survey diagnostics](results/survey.csv) use ascending midranks, pairwise denominators for tau-b, top quarter floored and residual correlations after linear rank projection on 2024 GDP per resident rank. [Ranks](results/ranks.csv), [pair signs](results/pairs.csv), [edition checks](results/survey_checks.csv) and [work-use products](results/work.csv) expose the intermediate calculations. Nested samples use restrictions of the published pair matrix.

## Attribution

Misra et al. (2025), [Measuring AI Diffusion](https://doi.org/10.48550/arXiv.2511.02781) and [Microsoft Q2 data](https://github.com/microsoft/ai-diffusion-report/blob/507c31611c2af77abf44de43036f3ea1d599c248/data/AI_Diffusion_Q22026_Update.csv). [Microsoft notice](../../../shared/data/MS-LICENSE.md). World Bank WDI, International Labour Organization ILOSTAT, and European Commission, Eurostat [isoc_ai_iaiu](https://ec.europa.eu/eurostat/databrowser/view/isoc_ai_iaiu/default/table) and [isoc_eb_ai](https://ec.europa.eu/eurostat/databrowser/view/isoc_eb_ai/default/table), accessed 14 December 2026. Custom extractions and calculations. Full attribution, units, terms and revision limits in the [source notes](../../../shared/data/README.md).

## What would an additional release resolve?

With all six candidate blocks held fixed and errors confined to deviations of two points from the displayed changes, the most informative seven measurements depend sharply on what else will be released. [All 888 plans](disclosure/robust.csv) and [exact attaining pairs at budget seven](disclosure/certificates.csv) implement the [uncertain-rule design](unknown-design.md). Diameter is the largest difference consistent with one possible set of reported answers. It is measured in percentage points. The age-weighted result with exact data has diameter 0 under the known age rule, 0.5749 when each rule is disclosed after choosing observations and 0.6432 when it remains hidden. Transferring the first list of countries to the last setting would leave 1.7028. Aggregation rules may differ by block. The six blocks are fixed throughout this decision experiment.

See [independent derivation and computations](review/hidden/review.md), [study-wide checks](review/response.md) and the [employment-weight appendix](employment/README.md). In the disclosure table, error is an absolute bound on the newly measured member change. The prior plan is the lexicographic first exact, age-conserving optimum for that target and budget. The competing size rule takes the largest working-age populations with missing mass last. See the original [known-rule experiment](release-design.md) for scope. No one is assumed to release personal records.

## Manuscript

The [article](paper.pdf) includes three charts from [derived data](display) and 11 tables. All table result rows are checked by [test_typeset.py](test_typeset.py). Run with pdfLaTeX and the packages in the [shared style](../../../publications/v02/preamble.tex) in the original directory structure. The content was checked with TeX Live 2022.

    mkdir -p build
    pdflatex -halt-on-error -interaction=nonstopmode -output-directory=build paper.tex
    pdflatex -halt-on-error -interaction=nonstopmode -output-directory=build paper.tex
