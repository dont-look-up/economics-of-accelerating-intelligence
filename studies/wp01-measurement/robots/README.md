# WP01-R · Where do firms put robots to work?

**Occupational exposure, reported use and hours in production**

Research draft 0.2 · 15 December 2026 UTC · A chapter of WP01, *Measuring the Pace of Automation*.

[Read the 16-page paper](paper.pdf) · [Deutsche Zusammenfassung](DE.md) · [Claim index](claims.csv) · [Source register](sources.md) · [New checks and sources](audit/sources.md) · [Internal critique and responses](review.md)

The same US company survey asks about production use of both AI and robotics. We compare the order of use rates with rankings computed on a common historical job mix. Later ratings make this a retrospective test. The four-digit list covers 15.54% of US firms in the survey frame. The second, overlapping list covers the published manufacturing breakdown.

| Kendall coefficient against reported use | AI | Robotics |
|---|---:|---:|
| 18 mixed four-digit industries, historical job weights | +.407 | +.525 |
| The seven manufacturing codes within that list | +.586 | −.143 |
| All 18 broad manufacturing groups, historical job weights | +.475 | −.131 |
| Same broad groups, one vote per matched occupation | +.436 | +.249 |

All rows give each distinct industry pair one vote. A different calculation weights pairs by firm counts. Between-sector comparisons supply 65 of the 80 net aligned pairs in the first robot comparison. Giving each matched occupation equal weight in broad manufacturing changes 34 inverted pairs to aligned and five aligned pairs to inverted. This makes the sign sensitive to what the occupational measure is intended to capture.

A common use fraction among unknown answers leaves the unweighted robot signs intact. With industry-specific fractions, reversals are possible above 22/61 of each row's unknown mass for the mixed comparison and above 13/202 for broad manufacturing. These are strict-rank sensitivity boundaries. They supply neither probabilities nor estimates of missing use.

The international analysis covers world stock accounting, productivity in seventeen economies, versions of the Japanese hours results, German local employment and Mexican exposure through trade. These are distinct margins. The [field chapter](../field/) examines rework and paid time. No estimate from another WP01 chapter enters the calculation.

## Reproduce

Use Python 3.10 or newer with assertions enabled and only the standard library. The complete paper needs the repository's shared [preamble](../../../publications/v02/preamble.tex) and pdfLaTeX with the packages it lists. Run from this folder.

~~~sh
shasum -a 256 -c SHA256SUMS
python3 -B replicate.py
sh build-paper.sh
~~~

The first line checks the exact release, including the supplied PDF. The offline Python run reproduces the original 14 tables and 13 new artifacts in temporary folders, byte-compares them to the release and executes all other offline tests. Twenty tests run and two checks requiring the original archive are marked skipped. The build script uses two LaTeX passes, checks missing references, glyphs and overfull boxes, and writes paper.pdf beside the source. The included PDF was built using TeX Live 2022. Other TeX editions, fonts and platform versions can give different PDF bytes.

For full raw-input verification, obtain the three exact original files linked under [R05](sources.md#occupation-inputs) in their archived versions. Save the two Stata-related files and the spreadsheet together, preserving the published base filenames. Leave the OES ZIP compressed. Set ROBOT_INPUTS to their directory.

~~~sh
ROBOT_INPUTS=/path/to/original/files python3 -B replicate.py
~~~

The input reader checks SHA-256 before parsing. The first program verifies all 18 original records byte for byte. A second parser checks all original fields, reconstructs the 18 manufacturing ranks, checks every manufacturing parent total, and tests the 306 robot comparisons for display rounding of ability scores. All 22 tests were run on the pinned inputs during preparation. No network access occurs in the programs.

## Audit trail and variables

| Question | Files and units |
|---|---|
| What was decided before the first set of comparisons? | [Design](design.md), [measurement amendment](amendment.md), [post-result rank extension](rank_extension.md) and [task benchmark](benchmark.md). Original locks and the six-input digest remain unchanged. |
| What was checked independently? | [Initial plan](audit/reconstruction.md), [second computation](audit/reconstruct.py), [reconciliation](audit/reconstruction.json). The earlier README had been seen. This was an internal check with shared inputs. |
| What was added after results were visible? | [Broader manufacturing and weighted orders](audit/extension.md), [measurement checks](audit/measurement.md), [attainability with ties](audit/ties.md). All exploratory. |
| Which reports count? | [Initial list](abs.csv), [manufacturing](manufacturing.csv). Per technology and industry, companies is the estimated count. Five rate columns are percentages of companies. Tests alone stay outside use. The RSE marker indexes those five columns starting at one. |
| What enters each technical score? | [Ability weights](robot_weights.csv), [initial job counts and ranks](exposure.csv), [manufacturing counts and ranks](audit/manufacturing_ranks.csv). Rank 1 is the lowest. OES jobs are all occupations, matched jobs are numerical direct-code cells, and forced-below lists contain industries necessarily lower even allowing the omitted jobs the full observed score range. |
| How were industries reconciled? | [BLS detail](bls_check.csv), [parent totals](manufacturing_totals.csv), [component keys](audit/hierarchy.csv), [ability rounding](audit/ability_rounding.csv). The original [constructor](construct.py) and [new parser](recover.py) require identical archived inputs. |
| How were margins separated? | [Survey, stock and first Japan estimates](marginals.csv), [task tiers](task_tiers.csv), [published coefficients and SEs](published.csv). See the [new ledger](audit/sources.md) for exact units of each study. |
| Where are alternative results? | [Initial tables](tables/) from [analysis.py](analysis.py) and [strict.py](strict.py). [comparisons.py](comparisons.py) writes [descriptive variants](audit/descriptive.csv), [label comparison](audit/labels.csv), [weak caps](audit/weak.csv), [common-share path](audit/common.csv), [strict boundaries](audit/boundary.csv), [extremes and witnesses](audit/bounds.csv) and [ties](audit/ties.csv). |
| How are witnesses encoded? | In bounds.csv, each order runs from lowest to highest rate, except occupation cases, which sort scores. The adjacent use column gives rates in the same order as exact fractions in percentage points. Unknown levels are fractions, round_plus_pp adds points, and arcs counts required comparisons. Ties use an equals sign in ties.csv. Numerator scores use the indicated weights. |
| How are graphics generated? | [report.py](report.py) reads the released inputs and calculated bounds, writes the detail table and both vector figures in LaTeX, and computes [coverage and weight changes](audit/coverage.csv) and [cross-equation checks](audit/revision.csv). |
| How can I inspect a disagreement? | [Original tests](test_robots.py), [added checks](test_study.py), [review](review.md), [initial searches](searches.csv), [additional searches](audit/searches.csv) and [their returned URLs](audit/search-results.csv). Hashes identify local records and do not establish third-party registration. |

To rebuild to a separate directory, run analysis.py and strict.py with --out pointing to one folder. Run audit/reconstruct.py, comparisons.py and report.py with --out pointing to a second folder. For the archival inputs, recover.py takes the original directory followed by an output directory. The later scripts use the released upstream files in this folder, which the tests verify against the recomputed files. Replacing inputs for a new study requires updating source definitions, the data-dependent assertions and the locks. This is a reproduction package for a specified vintage.

Rights, transformations and access limits are documented in the [initial ledger](sources.md#provenance-access-and-reuse) and [addendum](audit/sources.md#data-terms-and-limits). Source workbooks, raw occupation records, licensed robot tables and respondent-level data are excluded.
