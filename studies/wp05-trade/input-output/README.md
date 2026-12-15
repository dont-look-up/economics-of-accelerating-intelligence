# WP05-I · Who works on the cheaper order?

**Trade family, exploratory research draft 0.2 · 15 December 2026**

[English paper](paper.pdf) · [LaTeX](paper.tex) · [Deutsche Zusammenfassung](summary_de.md) · [Mathematical supplement](methods.md) · [Claim index](claims.csv) · [Review](review/review.md) · [Response](response.md)

What happens to the labor supporting a US electronics investment order if one producer can use one fifth less labor per unit? The answer can change twice as we count first the producer, then its domestic suppliers, then suppliers abroad. In a second experiment even observing every seller's price and the final order leaves the sign of the employment response uncertain. One must also know how the producer spends the direct cost saving.

The analysis traces a representative initial USD 1 million of US gross fixed capital formation in computers, electronic and optical products. It uses the 2019 and 2022 bilateral OECD production tables. The 2022 order composition is based on USD 321.37 billion, 57.07% from US producers. Employment is observed in 68 economies and compensation in 80. Each production matrix covers all 81 accounting areas including the rest of the world. The main approximation uses 243 activity groups. The detailed calculations retain 4,050 production activities per year.

|Condition in the 2022 accounts|Change in US person requirements|Change across 68 measured economies|
|---|---:|---:|
|Full pass-through, spending fixed, substitution elasticity 4|+0.054|−1.459|
|Same case with US E sales for the order capped at 110% of their old level|−0.108|−0.906|
|Prices unchanged and unit saving retained|−0.273|−0.273|
|Same prices, unit saving spent on extra foreign inputs in the old foreign proportions|−0.260|+1.146|

These are conditional production requirements. No AI treatment, realized job loss, firm-level technology choice, buyer elasticity or ultimate ownership is identified. The paper derives the sign thresholds, diagnoses a questionable national series and tests whether the claims survive missing labor, within-group reallocations, alternative contracts, capacity and ownership. A post-result calculation shows how far the **new** purchases would have to tilt abroad for the additional-input guarantee to survive the adverse allocation test. With finer labor totals, the required foreign share is at least 75.95% in 2022. The foreign share of the **old** input bill was just 24.87%.

## Sources and decisions

* [Source register, access and rights](sources.md) with the original archive and API links, pinned public copies, [web search](queries.csv), [hits](hits.csv), [screen](screen.csv) and [repository discovery](discovery.csv). The supplied public files were verified against repository objects. The official binary release could not be checked byte for byte.
* [Coverage decisions](coverage-design.md) preceded data aggregation. The [main design](design.md) followed the source checks and preceded structural outcomes. [Data hashes](DATA.sha256) cover both sets of [aggregate inputs](data/). Internal freezes were not public preregistration.
* [Further tests](extensions.md), [external calibration](external-design.md), [paired technologies](input-design.md), [omission diagnostic](diagnostics.md), [continuous saving shares](retention-design.md), [error bounds](witness-design.md) and [combined purchase limit](mix-design.md) identify the later decisions. The [initial detailed extracts](INITIALDETAIL.sha256) predate the additional-bundle solves.
* [Dictionary](dictionary.md) and [field catalog](schema.csv) cover the [detailed industry exposures](detailed/), [25 numerical tables](results/) and [display files](tables/). The main results are [scenarios](results/scenarios.csv), [continuous signs](results/certificate.csv), [adverse allocations](results/allocation.csv), [paired technologies](results/inputs.csv), [bundle proof](results/bundle_bounds.csv) and [input cap](results/mix.csv).
* A separate internal AI implementation agreed on all 20 primary sign tests and 14 finite crossing brackets. The [blind work](review/BLIND.sha256) used the shared data. A [subsequent audit](review/audit.txt) returned to the raw sources. The later economic tests have internal checks. External human review is open.

## Reproduction

Run in this directory with standard-library Python and assertions enabled. See [validation](validation.md) for versions, costs, hashes and the limits of each check.

~~~sh
python3 -B experiment.py --quick
python3 -B tests.py
python3 -B verify.py
~~~

The quick run prints the six 2022 elasticities, the composite price, US and covered compensation changes in USD millions and US and covered person changes. Verification checks [SHA256SUMS](SHA256SUMS), earlier design and review seals, reproduces all 25 results files and ten display inputs, runs the tests, replays the blinded calculations and compares the independent retention diagnostic to its transcript. The default path is offline. Its detailed calculations use the supplied 4,050-node exposures and integer residual totals.

For the two-pass paper build, use either command below. It writes `build/paper.pdf` and checks the TeX log. The first command also performs the offline checks. Use pdfLaTeX with the series packages and `../../../publications/v02/preamble.tex`. A detached copy can set `IO_PREAMBLE_DIR` to the folder containing that preamble.

~~~sh
python3 -B verify.py --paper
sh build-paper.sh
~~~

To recheck the raw matrices, first read the [source terms](sources.md). These are the commands for an external machine with public HTTPS access, approximately 181 MB for the five files plus temporary space, and a C++17 compiler named `c++` or selected by `CXX`.

~~~sh
python3 -B fetch.py --urls
python3 -B fetch.py --download
python3 -B verify.py --source build/source --paper
~~~

Only the explicit download command requests files. It installs absent files only after digest verification. Existing snapshots can instead be placed under a separate directory and passed to `--source`. [RAW.sha256](RAW.sha256) names and hashes the five files relative to that directory. Exact bytes including line endings matter. The full check rebuilds the grouped extracts, recompiles the sparse solver, compares detailed scenarios and bundle exposures, recomputes the integer rounding and residual proof from original flows, and replays the reviewer's independent source audit. No credentials or publisher archives are distributed.

### Regeneration in a disposable copy

Most producers default to comparing rather than replacing. To regenerate from the **distributed** inputs and detailed exposures, run

~~~sh
for step in experiment allocation rivals retained witness mix exhibits catalog
do
    python3 -B "$step.py" --write
done
python3 -B verify.py
~~~

For a **raw** regeneration, first use the commands below with the exact cached files. Then run the preceding loop in order. A different compiler, math library or TeX package set may change last-place digits or PDF bytes. Investigate a mismatch before creating a new release manifest. Do not edit the fixed source hashes to accept revised upstream records.

~~~sh
python3 -B fetch.py
python3 -B extract.py --write
python3 -B detailed.py --write
python3 -B witness.py --source build/source --write
~~~

## Relationship to the series

This companion adds actual bilateral intermediate flows to WP05. The ownership analysis reallocates gross residual income under explicit scenario shares. It does not estimate the contractual pass-through, national ownership or service-export parameters in the other WP05 studies. The same production can appear in a supplier invoice, an export measure and a downstream investment. Adding those gross values would double count. The study shares a TeX preamble with the series, with no numerical dependency on the other papers.

OECD. (2025) OECD Inter-Country Input-Output Tables, https://oe.cd/icio (accessed 15 December 2026). OECD (2025), Trade in Employment and Trade in Value Added, OECD Data Explorer, accessed 15 December 2026. Retain these acknowledgments and the requirements in [sources.md](sources.md) when redistributing or sublicensing. Interpretations are the project's own.
