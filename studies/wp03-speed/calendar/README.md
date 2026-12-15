# A higher peak and a shorter wait

WP03-C · Working draft 0.2 · 15 December 2026 UTC

[English article](paper.pdf) · [LaTeX](paper.tex) · [German research summary](DE.md) · [Claim ledger](claims.csv) · [Data and literature](sources.md) · [Criticism and response](response.md)

In every one of 251 historical US comparisons, concentrating the same hypothetical job losses in the middle year raises the maximum share waiting and raises the cumulative wait visible by date 60. Following every entrant for the same time changes the answer. In 145 starts the faster release then **shortens** mean waiting. This example holds opportunities fixed. It supplies a baseline for studying actual congestion and a test of how far one can use monthly flow data to infer job histories.

## What the full paper adds

- **A test of the explanation.** At a common midpoint the timing contrast removes levels and linear trends across entry months. An [exact curvature and rate decomposition](attribution/README.md) attributes the larger whole-row term to transitions out of unemployment in 191 starts. The leading individual rate depends on how the same rows are factored.
- **When transport fails.** A [separate 1998 selection](earlier/README.md) and the [2026 interruption](interruption/README.md) challenge the admissible timing. In the latter, even two completely free missing matrices cannot reconcile the normalized target with a diffuse loss calendar under immediate unemployment entry. This is a demand of the model, not a reconstruction of actual losses.
- **Who receives the jobs?** [Different histories with the same rows](persistence/README.md) reverse 86 waiting signs at once under a fixed allocation rule. Even the smallest peak gap in that family exceeds 4.58 points of the hypothetical cohort. Allowing an allocation rule to vary over time gives a [precisely defined counterexample](adverse/README.md) including the smallest budget at which some peak can reverse.
- [Quarterly evidence](../quarterly/README.md) and the [H1 retrospective forecasts](../holdout/README.md) are linked analyses with separate protocols. US results share the same monthly inputs. The [training capacity model](../stopping/README.md) allows a different mechanism.

## Reproduce the complete chapter

From this directory in a series checkout with Python 3.11 or later, assertions enabled, and pdfLaTeX with the packages in the shared preamble, run

    python3 -B replay.py
    sh build-paper.sh
    cmp paper.pdf build/paper.pdf

The first command uses the standard library and runs the numerical exercises, the internal reconstruction tests and exhibit checks. The second compiles the paper twice. The final comparison is specific to the reference TeX environment. The program needs the sibling traces for WP03-C-H1 and WP03-Q. No external survey microdata or network access is needed. See [the program](replay.py) for independent subcommands.

## The original calendar results

The five numbered observations below belong to the initial record. Later technical folder IDs, such as C4 on memory and C6 on mechanism attribution, refer to the sequence of extensions. Use the distinct C.01–C.19 identifiers in the claim ledger to map the article.

What changes when the same number of displaced workers enter the same sequence of labor markets over twelve months or five years? This is a **conditional transport exercise**. It uses actual US gross flows and artificial displacements. It estimates no effect of AI. Read the [design](design.md), [selection amendment](selection-design.md), [independent backward recursion](review/review.md), [external target failure](validation/paper.md) and [German summary](DE.md).

**C1.** Over 251 overlapping windows the twelve-month ramp centered in the five-year ramp raises peak waiting stock by 0.270 to 0.364 of the displaced cohort. In each calendar month this stock counts people from the artificial release who have yet to be observed back in employment, for at most 60 observations per entrant. It includes nonparticipants. An arrival counts during its entry month. The peak comparison subtracts two maxima attained on potentially different dates.

**C2.** The same comparison raises mean waiting time through 60 observations in 106 starts and lowers it in 145. Extremes are −0.625 and +0.708 month per entrant. At the end of calendar month 60, measured from the first slow arrival, the fast waiting stock is lower in every window. Cumulative waiting through that common date is higher in every window. Those outcomes answer different questions. Holding the transition matrix fixed erases every completed equal-age mean gap. The ramp itself puts no sign restriction on wait differences under arbitrary calendar changes.

**C3.** Scoring nonparticipation as a successful match changes the sign of 25 comparisons. Counting all nonemployment spells relative to starting in E changes 23. The N row of the transition matrix poses an additional problem. If small departures from that row can vary by arrival month and age, a total variation radius of approximately 0.102 percentage point per transition is enough for the interval to touch zero in half of starts. A full point admits zero in all 251. Under a shared interpolation between the N and U rows, by contrast, just 13–18 signs change across the four nonzero grid choices. A pointwise worst case can actively select against the timing comparison. The common rule cannot.

**C4.** In a retrospective test, pooling three months yields U-to-E mean absolute error of 1.736 percentage points, versus 1.779 for the previous month, 2.052 for twelve months and 3.718 for the fixed training matrix. The best rule varies across subperiods. This checks predictability of aggregate rows. A separate [joint restriction](validation/paper.md) fails on the 2024 displaced-worker composition, with a 15.54 point gap in total variation even allowing any distribution of job-loss dates. Initial status matters. Do not transport the model to displaced workers without this qualification.

**C5.** The [historical check](historical/README.md) applies that same joint restriction to twelve earlier biennial waves. Under immediate U entry, all twelve miss by 11.31 to 16.14 percentage points of total variation. Initial E or U admits an exact fit to the normalized composition in each January wave. February 2000 still misses by 0.74 point. The survey dates matter. See the [source ledger](historical/ledger.md) for revisions and the unrecovered original three-year 1998 target.

## Reproduce just the initial calculations

Use Python 3.11+ standard library in this directory. The checked environment used 3.14. Run

    python3 -B -m unittest -v
    python3 -B historical/test_history.py
    cd validation
    python3 -B validate.py ../data/flows.csv
    python3 -B certificate.py ../data/flows.csv
    python3 -B -m unittest -v
    shasum -a 256 -c SHA256SUMS

The first command recomputes all tables and executes a separate implementation in a temporary directory. To replace the focal outputs intentionally run `python3 run.py --write` and `python3 selection.py --write`. To inspect every paired difference use `python3 run.py --full`, which also writes results/expanded/contrasts.csv. Figures and tables round for readability. Signs in source code use absolute tolerance 1e−10. The shared forecasts and raw cells are deterministic. No Monte Carlo seeds, asymptotic confidence intervals or sampling probabilities apply to a grid of clocks.

## Data and reproduction boundary

U.S. Bureau of Labor Statistics, [research CPS status flows](https://www.bls.gov/cps/cps_flows.htm), seasonally adjusted, thousands of persons age 16 and up, monthly. Retrieved via FRED, Federal Reserve Bank of St. Louis, on 14 December 2026 UTC. [Manifest with all series links](data/manifest.csv). The [public domain guidance](https://www.bls.gov/opub/copyright-information.htm) and FRED series tags request attribution. No agency endorsement. Only numerical BLS facts and our own metadata are redistributed. No private records.

Each of the nine FRED data tables was read in overlapping segments. Exact duplicate dates had to agree. The first letter is last month's origin and the second is this month's destination. Join by destination month, preserving missing cells as dots. The 442 months from February 1990 through November 2026 contain 3,960 reported cells and 18 missing. The [December 4 BLS release](https://www.bls.gov/web/empsit/cps_flows_recent.htm) independently agrees with all nine November 2026 values. It explains the absent October and November 2025 flows after the October collection interruption. The join is pinned by a SHA-256 assertion in test_flows.py. Optional `python3 fetch.py` compares the same dates to live FRED graph CSV downloads where permitted. That network route is a convenience, unverified in the build environment. Seasonal revisions will change previous values.

Use January 1995 to September 2025 to avoid the 1994 redesign and retain a contiguous history. No imputation. The sample excludes population-universe entries and exits from each row denominator. Conditional on the three measured destinations, apply observed fractions as common laws. This choice discards spell history, age structure and selection. Marginal flows from a rotating survey do not identify a longitudinal path. Joining successive months compounds misclassification. The primary schedules start January 1995 through November 2015. The final hypothetical entrant arrives October 2020. No primary entry postdates the public release of ChatGPT. Calendar-shock labels are descriptive.

## Table keys

All files are CSV with one header. A gap means fast minus slow. One unit of arrivals represents the complete displaced cohort. The age horizon includes the arrival month. The clock index starts at one.

|File in results|Rows and units|
|---|---|
|primary|251 starts. Levels and gaps for centered 12 versus 60 with 60 observations. Additional scenarios give waiting only.|
|summary|5 transition or scoring rules × 4 ages × 3 fast durations × 3 alignments × 8 metrics. First date shown for each extremum unless the range is numerically zero.|
|paths|119 stocks by calendar date for first, middle, last and both extreme primary starts.|
|forecast / loss|Monthly U-to-E levels and errors (actual minus prediction), latest input month and two-row MAE. Losses by test period. All in percentage points, not percent changes.|
|bounds / radii / threshold|Pointwise lower and upper month gaps under independent N-row uncertainty. Counts and median widths by radius. Last infeasible and first feasible bracketing radius for the 126th ordered cutoff.|
|common|Shared mixture of N and U transition rows across cohorts and months using one parameter a.|

The eight metrics are wait (first-job waiting months per entrant), unemployed and inactive (U and N components until the first job), net (unrestricted nonemployment months in excess of an E-initialized comparison), last (share still waiting at the last observed cohort age), peak (maximum calendar share waiting), at60 (share waiting on the 60th calendar date) and through60 (total waiting through that date). All stocks use the selected age restriction. Half and one_half multiply both N-to-E and U-to-E probabilities and preserve relative odds among the other destinations. Exit_as_job terminates the first-spell counter at departure from U. The net metric always uses the unrestricted chain.

## Internal critique and response

The [backward audit](review/review.md) predates the comparison to our forward output. All 2,259 level and contrast cells, 16 loss rows and dates agree to 1e−10 with allowance for decimal printing. Both calculations share the same vintage. We added the selection experiment in response to the concern about heterogeneous nonparticipants, and the separate displacement survey test in response to the gap between forecasting marginals and transporting histories. These checks leave selection unresolved. A linked panel on individual starts, confirmed re-employment, hours and wages, with the same people followed through labor force exits, could both reject and refine this specification. Internal AI review only.
