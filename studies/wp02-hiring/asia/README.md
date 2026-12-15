# WP02-A · Before and after a first job

**Youth employment in South Korea and graduate hiring in Japan**
The Economics of Accelerating Intelligence · research draft 0.2 · 15 December 2026

[Study (PDF)](paper.pdf) · [Deutsche Zusammenfassung](DE.md) · [Claim register](claims.csv) · [Evidence](sources.md) · [Table dictionary](inputs.md) · [Review](review/review.md) · [Response](response.md)

A reported wait ends when someone starts a job. In South Korea, completed waits improved at five cutoffs between May 2025 and May 2026 among young leavers whose first job was wage work. Relative to all leavers, the same histories became less common at four cutoffs. From 2022 to 2026, the rise in the share with no post-school work more than accounted for the increase in the nonemployment share. Even permissive changes in broad age weights cannot explain it fully.

Japan observes insured starters through a common March cutoff. Information and communications grew faster than the other industries combined in both starts and continuing attachments over the 2022–24 cohorts. Extrapolating the 2015–19 relative trend would have predicted stronger growth still. We retain two official file versions and an unresolved timing difference between cumulative and annual departure tables.

These are separate population descriptions. Neither a first-job probability at a common duration nor a causal response to AI can be recovered. The [June Korean employment-insurance ledger](insurance.csv) and the Bank of Korea comparisons are contextual. The ledger flags two magnitudes available only in news reports. The study uses only their verified direction.

## Scientific order

- [Design](design.md) followed source screening, including sight of selected published summaries and cells, before calculating the stated main contrasts. It specifies populations, endpoint windows, adverse comparisons and stop rules.
- [Vintage](vintage.md) and [age](age.md) supplements specify responses to discovered source issues before their calculations. The unresolved Japanese comparison is confined to published tables and explicit conditional scenarios.
- [Initial review scope](review/scope.md) specifies a second implementation on the same inputs. The [age and timing challenge](review/challenge-scope.md), [revision test](review/decision-check.md) and [precision audit](precision.md) are additions after the main questions or results were visible. The initial calculations in [first](review/first/) remain distinct from [supplemental results](review/second/).
- Protocols and supporting notes are dated presentation copies. Their public checksums identify the files distributed here. They are neither an external registration nor proof of blindness. The separate calculation was blind to main code and calculated results in one direction only. Source selection and most extracted cells are shared. All review here is computational and AI-assisted. Human review remains pending.

## Offline replay

Run from this directory with Python 3.10 or newer. No network, package installation, credentials, stochastic seeds or private records are required.

```sh
python3 -B replicate.py
```

The command checks the packaged files and subordinate manifests, tests invalid inputs, verifies known publication conflicts and reconciliations, rebuilds every main result and exhibit in a temporary directory and compares bytes. It also runs `python3 -B review/verify.py`. That script rebuilds the 13 initial review tables and four exploratory ones and compares 5,284 numeric cells across all 994 rows of the 15 primary tables, with absolute tolerance 1e−8. A change to an input, expected output or method requires a documented revision. The package cannot verify a remotely replaced publisher file. Rebuilding an output is separate from re-extracting the source.

For the manuscript, the series repository supplies [the shared preamble](../../../publications/v02/preamble.tex). Use pdfLaTeX with TeX Live 2022 and the associated fonts and packages or a compatible installation. A standalone copy may set `PAPER_PREAMBLE_DIR` to the folder containing the same preamble. Run the data check first. Build in a copy when using a different TeX version, as different binaries, fonts or packages can change the PDF digest.

```sh
sh build-paper.sh
cmp paper.pdf build/paper.pdf
```

The manuscript includes data-driven figure panels and table rows from [checks](checks/). Headers, some summary cells and narrative numbers are editorial transcriptions. [Claims](claims.csv) maps them to original sources and reproducible calculations. The checksums cover the distributed PDF and files, with compiler auxiliaries excluded.

## Map of the calculations

| Program | Primary artifacts | Meaning |
|---|---|---|
| [tables.py](tables.py) | [Ten factual input tables](inputs/), [digests](INPUTS.sha256) | Local CSV handling, tolerances and product identity |
| [korea.py](korea.py) | [Levels](results/kr_levels.csv), [changes and rounding](results/kr_changes.csv), [margin checks](results/kr_margins.csv) | Repeated May stocks, including subtraction for ages 30–34 |
| [korea.py](korea.py) | [Employment](results/kr_employment.csv), [age profiles](results/kr_age_profile.csv), [mix](results/kr_composition.csv), [groups](results/kr_groups.csv) | Six-order replacement and midpoint standardization |
| [korea.py](korea.py) | [Waits](results/kr_waits.csv), [changes](results/kr_wait_changes.csv) | Conditional timing and prevalence across leavers |
| [japan.py](japan.py) | [Cohorts](results/jp_cohorts.csv), [changes](results/jp_changes.csv), [relative gaps](results/jp_gaps.csv), [trends](results/jp_trend.csv) | Industry-minus-rest contrasts, fixed cutoffs and alternative slopes |
| [japan.py](japan.py) | [Industry residual](results/jp_reconciliation.csv), [timing conflicts](results/jp_table_checks.csv) | Check 17 other sectors and compare annual with cumulative losses |
| [precision.py](precision.py), [exhibits.py](exhibits.py) | [Display ranges](checks/display.csv), [plot](checks/wait_plot.csv) and [cohort plot](checks/trend_plot.csv) | Joint rounding under selected identities and manuscript preparation |
| [review/independent.py](review/independent.py), [review/challenge.py](review/challenge.py) | [Source checks](review/sources.md) and [review tables](review/) | Rational reconstruction, age restrictions, duration witnesses and integer revision thresholds |

Input thousands refer to Korea. Japan uses counts of persons. Proportions labelled percent use a 0–100 scale. Differences in rates are percentage points, and log points are one hundred times a natural-log change. The interval calculations refer to rounding or logical feasibility. We lack design-based sampling errors for these changes.

For public-source terms and institutional interests see [rights and reuse](sources.md#rights-incentives-and-reuse). No source agency endorses these adaptations.
