# WP01-B · Independent numerical review

Read [the findings](review.md) and [the source checks](sources.md). The unit records, survey weights and estimation software used by the original survey authors are unavailable here. This package replays the review of published aggregate statistics.

## Run offline

From the chapter directory, run `python3 -B review/verify.py` with Python 3.11 or later. The standard library suffices. The command reads adjacent inputs, frozen protocol documents and the named output files under `tables/`. It performs no writes. For staging elsewhere, pass the chapter directory as its sole argument. To check only the files inside this folder, run `shasum -a 256 -c SHA256SUMS` from here.

The expected run reproduces 24 primary review tables, 5 calendar tables, 1 cycle table and 3 India tables byte for byte. It then compares 35 named chapter tables containing 4,842 rows and 26,594 checked entries, with exact category keys and numerical tolerances of 1.1e−9 absolute or 2e−12 relative for printed values. Tables added after the comparisons are outside the check. The review uses its own code throughout. No chapter analysis module is imported.

| Stage on 15 Dec 2026 UTC | Review scope | Sealed output | SHA-256 prefix of manifest |
|---|---|---|---|
| 04:28:55 | [Original protocol](scope.md) | [FIRST.sha256](FIRST.sha256) | 2916441461c62328 |
| 04:32:12 | [Canadian calendar](extensions.md) | [CALENDAR.sha256](CALENDAR.sha256) | d18387f5a2b623ca |
| 04:33:14 | [Earlier cycle](cycle-scope.md) | [CYCLE.sha256](CYCLE.sha256) | 3c7b41cb69f320b4 |
| 04:39:43 | [India routes](india-scope.md) | [INDIA.sha256](INDIA.sha256) | b2aef570097ce5bb |

The timestamp files are local clock records. The hashes record content integrity. Neither provides an independent timestamp service. Each stage preceded inspection of the corresponding primary output. The later exercises follow the earlier results. [The assignment](assignment.md) and dated scope records explain the limits of independence.

Run any of `independent.py`, `months_review.py`, `cycle_review.py` or `india_review.py` directly from this directory with `python3 -B` to recompute only its own tables in memory. The first optional argument gives a chapter root and a second argument writes the regenerated tables to a new, empty directory. The three comparison modules and `verify.py` were added after comparison. The extra source digests and [search log](search.csv) are supporting evidence collected across the review.

## Reading the review files

- `primary/` contains selected public numerical margins. [Source notes](sources.md) explain where full verification remains unavailable.
- `first/` stores independent computations, including both Brazilian route conventions and all repeated reversed-order Canadian specifications. In the forecast scores, `all` is the sixteen-industry sample. In the labour estimates, `release` uses the previous July as revised within the current release. `first` uses two initial vintages. A `_jobs` suffix means fixed payroll weights.
- `calendar/` separates annual changes by month. The `extra` window excludes July. `pair` retains the available annual endpoints, `drop_E` also removes cautious endpoints and `complete` requires an unsuppressed full history. Payroll changes use their own releases.
- `cycle/` uses Q3 means and exact training-only projections. Controls 0 and 1 mean absent and present.
- `india/` contains unweighted public-file checks. A discrepancy of zero imposes complete routing. `free` imposes no union routing. Columns ending in `nested` count admissible overlap configurations with no finite tie. They are counts of logical cases, with no probability attached.
- The manifests `BASE.sha256`, `FOLLOWUP.sha256`, `MONTHLY.sha256`, `CYCLE_INPUT.sha256` and `INDIA_INPUT.sha256` use paths relative to the chapter root. The other review manifests use paths relative to this folder. The top-level verification command handles both conventions.
