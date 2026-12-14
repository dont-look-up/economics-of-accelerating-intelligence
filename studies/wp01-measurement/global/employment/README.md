# WP01-G · Missing employment weights

[English appendix](appendix.md) · [Deutsch](DE.md) · [Source IDs, terms and search log](sources.md) · [Parent analysis](../README.md)

**Research draft, 14 December 2026.** Under additive ILO regional totals, the employment-weighted high-minus-low gap in the displayed Microsoft AI User Share widens by 1.2784–1.2788 percentage points. The proportional comparison can reverse under plausible display rounding. The exercise measures sensitivity to missing weights, without identifying national behavior, use by workers or displaced hours. Internal AI checks only. Human review is outstanding.

The [local design](design.md) followed the parent analysis. The [amendment](amendment.md) followed inspection of regional residuals. [Additional checks](checks.md) followed the results. These are internal decisions with no external registration.

## Offline reproduction

Run in this directory with Python 3.10 or later, standard library, assertions enabled. The first command checks the published tables without writing them. The second regenerates them in place.

```sh
python3 -B -m unittest discover -s . -p 'test_*.py' -v
python3 -B weights.py
```

Keep [the frame](../data/frame.csv), [bins](../results/members.csv), [coverage](../results/coverage.csv) and [parent contrasts](../results/contrasts.csv) in their original relative locations. Input digests and all generated CSV rows are tested. The tests independently reselect both GDP tails, compare coverage and direct estimates, reconcile all selected margins under rounding and enumerate all 16 endpoint sign combinations per weight allocation.

## Original-source audit

Optional. Obtain the [pinned files](sources.md) and use their actual paths. The employment command scans the raw ILO gzip independently of the DataHub transformation. The Microsoft command uses Ghostscript's `gs` text device (tested with 9.55.0) to read pages 13–16 of the verified report. The last command rebuilds `levels.csv` from the transformed CSV and regenerates all outputs. No script downloads or executes upstream code.

```sh
python3 -B verify_sources.py --ilo /path/to/EMP_2EMP_SEX_ECO_NB_A.csv.gz --mirror /path/to/employment-by-sector.csv
python3 -B verify_sources.py --microsoft /path/to/AI_Diffusion_Q22026_Update.csv /path/to/Microsoft-AI-Diffusion-Report-2026-Q2.pdf
python3 -B weights.py --extract /path/to/employment-by-sector.csv
```

## Reading the tables

| Files | Definitions |
|---|---|
| [levels](levels.csv), [roster](roster.csv) | E1 employment in persons by area code, with a detail name only for the 20 selected geographies. E3 included member codes separated by spaces. |
| [audit](audit.csv) | Each aggregate, number and sum of available area rows, residual, absent area codes and nearest-person rounding radius. Never sum overlapping aggregates. |
| [bounds](bounds.csv) | Minima and maxima conditional on displayed centers. `labels` covers vendor labels eligible for each calculation, `matched` the GDP frame, `low` and `high` the fixed tails. Coverage divides by X01. Changes in percentages use `_pct`, point differences use `_pp`. |
| [missing](missing.csv), [allocations](allocations.csv) | Missing vendor weights and endpoint witnesses. Blank means unavailable. The direct column is empty by design. Zero is a possible weight under a restriction. An allocation lists positive residuals only. Unlisted residual members receive zero at that vertex. Direct rows are retained separately. |
| [grouping differences](grouping_differences.csv), [grouping test](grouping_test.csv) | E3 versus E4 income classifications in the three selected blocks and diagnostic residuals under the live ILO income column. A pass is only a necessary condition. Four failures rule out that alternative. |
| [report differences](report_differences.csv), [sensitivity](sensitivity.csv) | E5 versus E6 discrepancies and joint bounds over weights and rate errors. `equal1` denotes unit weights with no missing-weight allocation. Other witness IDs index the allocations file. Signs for the error box are given in the appendix. |

Cases are `direct` (separate area rows), `world` (one residual), `geography` (nine regional residuals) and `crossed` (added income totals). A direct row may itself be modeled. An inferred allocation is never a reported national observation.

**Credit.** International Labour Organization, ILOSTAT, ILO Modelled Estimates. World Bank, World Development Indicators. Both used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Microsoft AI Economy Institute, [MIT notice](../../../../shared/data/MS-LICENSE.md). Custom calculations and changes are described in the [attribution record](sources.md). No provider endorsement.
