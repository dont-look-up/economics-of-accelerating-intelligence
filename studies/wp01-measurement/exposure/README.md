# WP01-X · How closely do AI exposure and use rankings agree?

Research draft 0.2, 15 December 2026 UTC. AI-assisted research and computational checks. Human verification of country transcriptions, methods and source rights remains pending.

[Manuscript source](paper.tex) · [Deutsch](DE.md) · [Main design](design.md) · [Additional work-use design](work-design.md) · [Analysis decisions](amendments.md) · [Sources, rights and retrieval](sources.md) · [Dictionary](dictionary.csv) · [Claims](claims.csv) · [Audit and response](review.md)

## Finding

The 107 matched national labels have a Spearman correlation of 0.805. They share 21 of their 26 highest positions as sets. For 1,045 of the 5,585 pairs strictly ordered on both measures, exposure gives the reverse order to Microsoft's Q2 2026 AI User Share. That is 18.71%. The fraction reaches 34.92% within income groups and 39.05% in Latin America and the Caribbean. At displayed values, a common weak order can contain 33 of 107 labels. The broad stress with those historically imputed allowed to move freely can retain 91. The bounds apply to a specified recorded index. With unrestricted allocation inside two-digit occupations, the corresponding latent ranking need not contradict use at all if the historical markers are free.

The comparison revisits a documented relationship. Murugan et al. already reported the association in the earlier Microsoft vintage. We independently recover their Spearman statistic to numerical precision. The new checks concern the reliability of specific pair and subset comparisons, alternative outcomes, occupational aggregation and uncertain labels. No forecast or effect of AI on labor demand is estimated.

## Where the choice of countries matters

When only five destinations can be selected, the two lists have just Singapore in common. With ten they share five. The highest and lowest exposure quarters have 676 cross-comparisons without a reversal, yet 146 of 295 strict comparisons within the lowest quarter reverse. On the 106 economies also reporting GDP, exposure and GDP per resident disagree on 667 strict comparisons. The Q2 use order agrees with exposure on 292 and with GDP per resident on 375. These are descriptive comparisons after seeing the results. They provide no estimate of performance on new markets.

The largest uncertainty in a high-use list comes from what one is prepared to assume about missing observations and historical pooling. At fixed exposure the 26-place lists can share 1–21 labels when the 24 earlier regional imputation candidates can take any rate. Preserving their groups’ published means gives 17–21 with equal weights or 12–21 with observed working-age weights. The first result would let a reported regional average change. The second and third require hypothetical aggregate constraints. No current Microsoft pooling rule has been inferred.

## Offline reproduction

Run from this directory adjacent to [WP01-G](../global/README.md) with Python 3.10 or later. Numerical reproduction needs only the standard library. Building the paper requires pdfLaTeX, the fonts and PGFPlots in the [series preamble](../../../publications/v02/preamble.tex).

```sh
python3 -B replicate.py
sh build-paper.sh
```

The first command checks digests including the frozen [blind calculations](audit/BLIND.sha256), stages just the input files and scripts in a fresh temporary directory, reconstructs 32 CSV tables plus the independent audit log, compares bytes, and runs the tests. The second builds `build/paper.pdf` in two passes. Both figures use numerical plot inputs. The text and typeset tables are linked to exact rows by the [claim register](claims.csv). For a different WP01-G location supply `--global-dir /path/to/global` to the replay. [inputs.py](inputs.py) checks versions. Only its `data/frame.csv`, `data/europe.csv` and `imputation/flags.csv` are needed. Source attribution and licence files in the series must accompany redistribution.

## Chronology

The 14 December [design](design.md), [additional survey design](work-design.md), [amendments](amendments.md), original six CSV inputs and original 21 result tables are preserved. On 15 December the [blind plan](audit/plan.md) preceded an independent code path, followed by an [additional tail check](audit/notes.md) before the first analysis was opened. Subsequent protocols cover [selection and survey order](revision.md), [missing coverage](coverage.md), [block means](pooling.md) and [common-pair benchmarks](benchmarks.md). Dates and digests are internal records. None supplies an external preregistration.

## New output tables

All eleven supplementary tables are in [extension](extension/). The [field dictionary](dictionary.csv) includes the new variables. Empty fields mean unavailable or undefined, never a measured zero.

| Program | Files and purpose |
|---|---|
| [followup.py](followup.py) | `tail.csv` contains every k and the range due to exact cutoff ties. `bands.csv` partitions strict comparisons. `selectors.csv` puts the GDP and occupation benchmarks on common labels. |
| [followup.py](followup.py) | `selection.csv` and `attaining.csv` give exact overlap limits and witness sets. Thresholds are in millionths of X and hundredths of a percentage point of Y. Check each selected upper end reaches the threshold and each excluded lower end falls at or below it. |
| [followup.py](followup.py) | `triangles.csv` resolves all three-way comparisons on a common denominator. `order_bounds.csv` gives extreme completions of the survey orders under agreement across one, two or three text renditions. |
| [pooling.py](pooling.py) | `pooled.csv` gives the exact feasible overlaps with fixed X. `affordable.csv` lists the cutoff and capacities at every number of unmarked selections. `allocations.csv` contains synthetic rates as exact numerator and denominator pairs. Check the weighted totals separately for each constrained group. |
| [benchmarks.py](benchmarks.py) | `head_to_head.csv` compares the directions on strict pairs shared by both selectors and the usage label. |

## Source rebuild

The compact occupation, exposure and weight tables can be rebuilt from the nine marked GitHub files in [retrieval.csv](retrieval.csv). Obtain the exact revisions and place each file at its basename in a separate folder. [prepare.py](prepare.py) checks the original hashes and the authors' manifest, all 147 prior Microsoft values, the reported prior correlation, the occupation means and the coverage of all published contribution rows. It parses the fixed workbook XML without executing formulas. The two regional tables and the OECD label transcriptions are separate inputs described in the [ledger](sources.md). They cannot be recovered from the GitHub releases.

```sh
python3 -B prepare.py --raw build/input --out build/rebuild
for f in occupation.csv exposure.csv weights.csv
do
    cmp "data/$f" "build/rebuild/$f"
done
```

An optional `--download` switch can request missing files from public raw GitHub locations. The original build and the later independent retrieval used the public files obtained through a read-only GitHub connection and ran the local-file path above. The optional network client was not used for that build. No restricted microdata, API keys or model calls enter reproduction. No complete source archive is mirrored here.

## Reading the output

| Location in the manuscript | Reproduction files |
| --- | --- |
| Figure 1, coverage and source arithmetic | [Plot inputs](results/plot.csv), [join audit](results/join.csv), [task sums and means](results/task_audit.csv), [two-digit scores](results/groups.csv), [national reconstruction](results/rebuild.csv) |
| Periods, strata, ranks and top sets | [Statistics](results/comparisons.csv), [exact membership](results/members.csv), [ranks](results/ranks.csv), [all primary pairs](results/pairs.csv), [single exclusions](results/leave_one.csv) |
| Income and regional composition | [Within and between counts](results/partition.csv), [partial rank correlations](results/partial.csv) |
| Compatibility proposition | [Intervals](results/intervals.csv), [full certificates](results/certificates.csv), [single exclusions](results/omit_intervals.csv), [algorithm](ranking.py) |
| Sensitivity to weights and aggregation | [Economic pair weights](results/weights.csv), [wage columns](results/wages.csv), [within-cell alternatives](results/composition.csv) |
| OECD, Eurostat and regional categories | [Work-use positions](results/work_members.csv), [within-block comparisons](results/work.csv), [regional stress](results/regional_intervals.csv), cases starting with `eu_` and `lac_` in [statistics](results/comparisons.csv) |

### Verifying an exact bound

In `certificates.csv`, exposure is multiplied by 1,000,000 and use in percentage points by 100 to represent displayed endpoints as integers. A nonblank `chain_successor` is a directed edge to a strictly higher exposure interval and a strictly lower use interval. No label has two predecessors or two successors. A chain can keep at most one label, so the number of edges is a lower bound on deletions. Sort retained labels by `order`. Both selected coordinates must be within the corresponding closed intervals and nondecreasing. The retained length plus the number of edges equals 107 in every main case. This directly proves minimality. These chosen coordinates are mathematical witnesses with no observational status.

The tests independently enumerate feasible permutations for all 8,436 multisets of three boxes whose endpoints are integers in 0–2, plus 100 seeded six-box instances. They verify the correction radius on 100 smaller grids, the point optimum by a longest nondecreasing subsequence, all certificate files, the original benchmark and exact rebuilds of the 21 result tables. The composition extension rounds interval limits outward to a grid of 10⁻¹⁰. At zero redistribution it retains the unrounded reconstructed index.

### Scope

The original pooling sensitivity allows unrestricted marked values. The additional block analysis explores mean-preserving restrictions. A displayed rank in the OECD survey may resolve a tie invisible in rounded rates. OCR conflicts there and the disagreement between the regional publications warrant human checks before external use. No protected microdata were requested, no provider reviewed this comparison, and no endorsement is implied.
