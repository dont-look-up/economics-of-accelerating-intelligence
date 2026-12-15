# WP02-E · Who gets a start when hiring slows?

**Research draft 0.2 · 15 December 2026**
[English manuscript](paper.tex) · [Deutsche Zusammenfassung](DE.md) · [Input dictionary](inputs.csv) · [Claims](claims.csv) · [Sources and terms](sources.md) · [Internal review and response](review/response.md)

A junior vacancy, a young employee with a month of tenure and a graduate who finds a first job are three different observations. This chapter asks how far the available evidence takes us from one to another. Its original empirical work concerns a published Canadian time series. The international comparison checks interpretations against payroll, vacancy, education and household evidence. It does not pool these sources into a world estimate.

## What changes the conclusion

In Canada, among employees aged 15–29 in coding-intensive occupations, the share reporting one month of tenure fell from 2.5% to 1.9%. Both rates are six-month averages ending in November 2022 and August 2026. The comparison below removes the change in low-exposure occupations for this age group, then subtracts the corresponding difference for an older group. It measures a change in a rate among employees, including those moving between employers.

| Display and reference ages | High exposure, low complementarity | Coding-intensive subset |
|---|---:|---:|
| Six months, 30–49 | +0.60 pp | +0.10 pp |
| Six months, 50–64 | +0.30 pp | +0.10 pp |
| Twelve months, 30–49 | +0.05 pp | −0.60 pp |
| Twelve months, 50–64 | −0.10 pp | −0.60 pp |

The original design prioritised the first cell. The adverse annual result for coding emerged in follow-up work. Most of the difference comes from bringing earlier baseline months back into view. For the full-year coding contrast, the range allowed by rounding is [−1.00, −0.20] points against either older group. A proportional comparison gives −45.0% against 30–49 and +9.1% against 50–64. Small denominators make the second comparison particularly fragile. The intervals exclude sampling uncertainty. Age, tenure and occupational exposure scores cannot identify a first-ever job, realised AI use or the effect of accelerating adoption.

## Reproduce from this directory

Use Python 3.10+ with assertions enabled. The numerical replay uses the standard library, a temporary directory and the files in this directory. It has no network, account, spreadsheet or proprietary software dependency.

```sh
python3 -B replicate.py
sh build-paper.sh
```

The first command verifies recorded digests, independently recomputes the original results, runs all extensions and tests in isolation and byte-compares 23 CSV outputs. It preserves the checked-in tables. A successful replay does not verify the original survey or refetch websites. The second command uses pdfLaTeX with the repository's [shared preamble](../../../publications/v02/preamble.tex), TikZ and PGFPlots. Two passes produce `build/paper.pdf`. The plot data come from CSVs. The typeset tables and in-text numerics are editorial transcriptions with [row locators](claims.csv). Different TeX installations can produce different PDF bytes.

For a fresh transcription check, expand the English [Chart 1 data table](https://www150.statcan.gc.ca/n1/pub/36-28-0001/2026010/article/00003-eng.htm). Prepare plain UTF-8 lines with a four-digit year on its own, followed by month rows containing the full English month and twelve displayed numbers separated by vertical bars. Include January 2006 through August 2026 and omit headings, labels and notes. Run `python3 -B review/check.py . path/to/chart-body.txt`. Without the extra argument, the script compares the preserved independent digest and recomputes 216 original result rows. A changed data vintage requires a new comparison.

## What was fixed and when

1. [Initial design](design.md), 14 December, followed the source authors' own discussion. It specified the main endpoint comparison, fixed-end and historical diagnostics and hypothetical composition changes. [Original digests](review/earlier-checksums.txt) identify the first snapshot. The three earlier editorial files in that list are historical identifiers. The replay compares all eight retained data, design, search and analysis files.
2. The [internal critique](review/referee.md) proposed a moving endpoint at a fixed 45-month gap after seeing the initial estimates. The [extension](extension.md) records what was known before the smoothing and scale calculations.
3. [History](postcheck.md), [calendar bridge](bridge.md), [published coefficients](comparisons.md) and [annual ratios](annual-scale.md) document later checks prompted by results or source reading. The SHA-256 files record contents. They provide no external timestamp or registration. All extensions are exploratory.

## File guide

The two input tables are [canada.csv](canada.csv) and [comparisons.csv](comparisons.csv). A few published scalars appear explicitly in [comparisons.py](comparisons.py). [Sources](sources.md) gives definitions, coverage and provenance. Within `canada.csv`, `y/m/o` mean 15–29, 30–49 and 50–64. `hehc/helc` mean high AI exposure with high/low complementarity. `le` means low exposure. `code` is nested within `helc`. All observations are percentages. Month labels are trailing endpoints.

| Program | Outputs and units |
|---|---|
| [analyze.py](analyze.py) | `contrasts.csv` contains 150 group–age–date comparisons, `summary.csv` six summaries, `composition.csv` 60 hypothetical share changes. Differences are percentage points (pp). Fractions in fields ending in `pct` are percentages. |
| [extend.py](extend.py) and [smoothing.py](smoothing.py) | In `results/`, `fixed45.csv` and `history45.csv` hold six-month moving-date results. `windows.csv` holds 1,056 bound calculations. `margins.csv` gives 192 single-series changes at the original dates. `witnesses.csv` holds 96 synthetic extremal paths in ticks of 0.05 pp. `failures.csv` has only headers when all systems are feasible. `entry_factors.csv` varies the hypothetical employee denominator. `trend.csv` and `timing.csv` feed the plots. |
| [history.py](history.py) | `results/cells.csv` and `halves.csv` decompose the change from six months to a year by cell and by contrast. `years.csv` compares prior and focal pairs. `runs.csv` enumerates blocks of eleven consecutive starts. `yearplot.csv` supplies annual plot points. |
| [bridge.py](bridge.py) | `results/chronology.csv` includes all intermediate starts, `chronoplot.csv` its coding series. `later.csv` fixes August 2026 and varies the gap in months between two disjoint full years. |
| [comparisons.py](comparisons.py) | `results/published_checks.csv` converts published magnitudes. `published_gaps.csv` gives four pairwise contrasts at two scale multipliers. Coefficient units differ across source tables. |
| [annual_scale.py](annual_scale.py) | `results/annual_scale.csv` has proportional contrasts and independent rounding envelopes in percent. |

See the [decomposition](results/halves.csv) for both reference age groups. An empty short-window centre means that the display does not identify a point. `leading` counts extra unknown months before January 2006. `floor_pct` is the assumed monthly lower bound. `upper_both` is the larger of the two conservative upper endpoints. A negative value therefore clears rounding against both age comparators. `jan` marks blocks beginning in January. Plot indices count months from January 2006 = 0 in the full series and from January 2022 = 1 in the eleven-start comparison.

**Attribution.** Adapted from Statistics Canada, *Hiring and job separation rates in the era of generative artificial intelligence: Early evidence*, 28 October 2026. This does not constitute an endorsement by Statistics Canada of this product. [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/terms-conditions/open-licence).

This is an AI-assisted draft. Independent internal calculation and editorial review used separate AI agents. Human review is pending.
