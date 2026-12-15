# Who can be paid after a job disappears?

WP06 / WP08 · Internal research draft 0.2 · 14 December 2026 UTC

This is one seven-page manuscript with an offline reproduction package. See [paper.tex](paper.tex), [German summary](DE.md), [review and response](review.md), [source register](sources.md) and [claim ledger](claims.csv). The rendered manuscript may be filed separately in a publication build. A conditional bound on an unemployment stock, a constructed timing counterexample and a synthetic support programme do not estimate AI job losses, actual payment speed or a welfare optimum.

## Run from the study directory

Python 3.10 or newer, standard library only. All commands are offline. Use normal Python with assertions enabled. The default commands compare outputs without rewriting them.

```sh
python3 -B independent.py
python3 -B calculate.py
python3 -B test_model.py
shasum -a 256 -c SHA256SUMS
```

On systems with GNU coreutils, the last command can be replaced with `sha256sum -c SHA256SUMS`. To reproduce the calculated tables and quantitative figure from the frozen inputs, run `python3 -B calculate.py --write` and repeat the checks. The command refuses to emit any legacy result that differs from its preserved comparison copy. The independent benchmark need not be rewritten. The original lock files and the copies beginning with `inherited-` are evidence, not scratch outputs. Maintain original line endings. Four predecessor result files and the generated numeric CSVs use CRLF. Other files can use LF. Byte conversion during a checkout can break verification.

The manuscript uses the series preamble `../../../publications/v02/preamble.tex`. Put this study's source directory exactly three levels below the project root. Keep the generated `figure.tex` and `paper.tex` together. In this layout:

```sh
pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode paper.tex
pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode paper.tex
```

To build elsewhere without changing the manuscript, stage a private temporary directory containing `publications/v02/preamble.tex` and place the two TeX files in `studies/wp06/coverage/` beneath that directory. The numerical reproduction works without TeX. The preamble, its SHA-256, the run environment and the PDF digest are documented in run.json. The source checksum manifest excludes itself, TeX build products and the rendered PDF. The PDF digest can depend on TeX versions and fonts. No network access or access to earlier work directories is needed to run the Python checks.

## Provenance and scope

- `inherited-design.md` and `inherited-sources.md` preserve the exploratory plan and earlier notes verbatim. Their relative filenames and the unsupported model vintage in the second file are historical. Consult [sources.md](sources.md) for the revised interpretation. `legacy-files.csv` maps old names, SHA-256 values and actual byte copies, including the three files whose prior code or text was not copied.
- `review-protocol.md` defines the reconstruction criteria. `REVIEW.sha256` fixes the initial copies and criteria. `first-pass.md`, `independent.py`, `independent.json` and `BENCHMARK.sha256` record the independent reconstruction before the earlier solution was inspected. These local checksums provide an integrity check only. There was no external preregistration.
- `calculate.py` restates the analytical formulas with rational arithmetic and adds the release, denominator, funding and feasibility checks. `test_model.py` compares both solvers and retained outputs. All results are deterministic. Exact fractions determine comparisons and pass/fail signs. Output numbers use eight decimal places for CSV compatibility and ten for the benchmark JSON. Nominal INR comparisons in the preliminary check use an absolute tolerance of 0.00000001.
- `searches.csv` and `search-hits.csv` preserve the review screen. `sources.md` records direct source checks, denominators, rights, access failures and version families. `claims.csv` maps every central conclusion to the manuscript, evidence and output. This focused audit does not claim a comprehensive literature search. See [review.md](review.md) for failures, responses and checks added after results were seen.

## Data manifest

|File|Rows|Meaning and units|
|---|---:|---|
|inherited-inputs.csv|6|U and I. Despite the legacy name, unemployment_2023_pct is unemployment cash benefit recipients per 100 unemployed people. informal_2024_pct is informal employment per 100 employed. The World row overlaps the rest.|
|availability.csv|6|UA. Fraction of the unemployed denominator in countries with at least one reported observation over 2009–23.|
|vintage.csv|10|V. Five broad regions and five selected broad subregions, rates in percent and employment in millions. Printed and PDF pages are one-based.|
|inherited-india.csv|3|IN. Fiscal label, ministry count and total nominal rupees.|
|india-comparators.csv|3|IN23 and IN24. Admitted claims and spending in crore INR. Earlier-year figures can repeat.|
|stock.csv and inherited-stock.csv|72 each|Main and predecessor stock bounds for aligned and exact20, with original labels.|
|shock.csv and inherited-shock.csv|144 each|Original employment selection bounds, full-cost levels and funded residual gaps.|
|crossings.csv and inherited-crossings.csv|6 each|Baseline formal shares, central risk ratios and equal-risk outcomes. The word independent means equal risk by status.|
|payments.csv and inherited-payments.csv|3 each|Ministry rupees divided by counts. The heading preserves the source's beneficiary label.|
|stock-stress.csv|216|All six numerator conventions, including conditional support and a half-missed guarantee flag.|
|selection.csv|264|Original grid plus later publication for five subregions. Three crossing ratios and direction of reach, full cost and funded relief.|
|weights.csv|1|Later global diagnostic with independent display bounds and employment share represented by the selected areas.|
|budget.csv|8|Two channels under four budgets or delivery prices at the baseline Latin American and Caribbean formal share.|
|india-check.csv|3|Difference in counts and rupees and consistency with rounding to 0.01 crore.|
|independent.json|72 main cases|Zero-rounding benchmark for each area, size and risk restriction. Also includes history and integer checks and the Indian means.|
|figure.tex|5 paired cases|Generated intervals and endpoint labels in percent with the portable benchmark at 50. Five comparisons chosen after review.|

## Interpretation of generated columns

1. Unless an input or figure is marked percent, group sizes, rates, reach, relief and gaps are fractions. Rounding is a half-width in fraction units. A value of .0005 means 0.05 percentage points. The two populations in the design are independent conceptual exercises. The stock size and displaced share are varied separately.
2. In stock-stress.csv, multiply the lower and upper displayed bounds on the reported fraction by the following scales to obtain admissible aligned counts. The lower missed endpoint uses the largest count. The upper endpoint uses the smallest. Any substitution requires comparable count units.

|Mode|Low scale|High scale|Meaning|
|---|---:|---:|---|
|aligned|1|1|All reported recipients are in the stock and reporting is complete.|
|exact20|.8|.8|Exactly 20% of recorded numerator lies outside the stock.|
|up_to20|.8|1|Anywhere from zero to 20% outside.|
|true_120_reported|1.2|1.2|True value is 120% of the record.|
|reported_80_true|1.25|1.25|Reported value is 80% of truth.|
|reported_120_true|5/6|5/6|Reported value is 120% of truth.|

3. In selection.csv, f is the displayed formal employment share. x is the formal fraction among displaced workers. A risk cap of K restricts the formal-to-informal risk ratio to [1/K,K]. Free drops only the risk constraint. Cost columns give full awards plus administration per displaced worker, before applying the budget. The minimum residual uses maximum reach. The portable gap is two thirds. The R columns are algebraic thresholds at central f, independent of rounding or capacity. The final three columns compare F with P over the feasible interval at the stated display width. Values above and below mean strict ordering throughout. Both means strict orderings of either sign and equality are feasible. Tie means equality only. Above_or_tie and below_or_tie allow equality at one end. For cost, above means more expensive. For relief it means smaller residual loss.
4. In budget.csv, potential reach is actual positive-payment reach under proportional scaling at the stated positive caps. The cap and relief are per displaced worker. award_if_paid is per person reached. Levy, transfers, administration and refund are per person originally employed, at displacement .10. Multiply those four flows by 100 for Table 4. Prices include administration. Equal prices, the budget tie and a larger budget are alternatives, with other parameters fixed.
5. weights.csv uses only the five broad regional totals for its aggregate and only selected subregions in the coverage numerator. Holding rates at an extreme, an employment-weighted mean varies monotonically or is constant in each mass conditional on the others. A corner check thus suffices. The script evaluates all 32 mass corners at each common rate extreme. Tests separately examine all 1,024 mass and rate corners. This exercise ignores any constraints from unrounded totals.

## Reuse decision

Use the two conditional limits and the requirement for dated linked observations. Never substitute a reported benefit ratio for first-month delivery. Do not add regional rows to the world, infer coverage by GDP or population from an employment share, or merge the two exercises into a joint prediction. Rebuilding with a new publication requires a separately named vintage, a new comparison and an updated evidence record. The original baseline and review locks remain part of the history.
