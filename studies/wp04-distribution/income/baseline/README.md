# WP04 F2 · Who captures the gains?

**Research draft 0.2 · 14 December 2026.** [English manuscript](paper.tex) · [German summary](summary_de.md) · [Design](design.md) · [Claims](claims.csv) · [Source ledger](sources.md) · [Internal review and response](review/response.md)

Holding output and the marginal ownership lists fixed, can the median rise while most households lose purchasing power? In the synthetic reference setting the change in the median ranges from −2.58% to +14.88%. A fixed assignment raises it by 13.68% even though four of the five households lose. Proposition 1 shows why allowing wage groups to split over an ordered list of paired portfolios leaves the endpoints intact. Giving foreign buyers independent demand changes ten of the 54 sign classifications. Published survey summaries address only the possible reach of hypothetical equity-based payments.

This extends an earlier one-way export-chain example. F2 has its own production, prices, ownership and external accounts and imports no numbers from other studies. It does not estimate the adoption speed, displacement, prices or portfolio returns of any economy. The two public survey extracts are never used as synthetic parameters. A related calibrated study by Briglia, Luetticke and Rachel predates this exercise. The contribution here is the assignment argument and stress tests, with no claim of priority. Human proof review and empirical validation are open.

## Run and verify

From this directory use Python 3.10 or newer with no external packages. Local checks used CPython 3.14.1 and TeX Live 2022. There is no random seed or network step. The first two commands verify the archived values without rewriting them. The third checks input and output file integrity.

    python3 -B -m unittest -v test_income test_supplement
    python3 -B review/check.py
    shasum -a 256 -c SHA256SUMS

For a smoke check, run only the six original tests with `python3 -B -m unittest -v test_income`. For an optional complete regeneration run these commands in order. They replace only deterministic derived files in this study. To verify the supplement without replacing files, omit `--write`.

    python3 -B income.py
    python3 -B validation.py
    python3 -B review/pairing.py
    python3 -B supplement.py --write
    python3 -B -m unittest -v test_income test_supplement
    shasum -a 256 -c SHA256SUMS

For the manuscript use the series layout with the common [preamble](../../../publications/v02/preamble.tex). The analytical and empirical calculations above do not require TeX. The PDF uses a manually typeset excerpt from the checked data, and Figure 2 reads its curves from the generated CSV. Use both passes to resolve references.

    mkdir -p build
    pdflatex -halt-on-error -interaction=nonstopmode -output-directory=build paper.tex
    pdflatex -halt-on-error -interaction=nonstopmode -output-directory=build paper.tex

The common preamble at the local build had SHA-256 `5ff499d2e227245a240f3bdf8cf625b71f6f8377a371f36d1ce57414e50350b3`. SHA256SUMS covers the study source, extracts, results and review files. It excludes the generated PDF, typesetting intermediates and itself. Minor floating-point differences across platforms may change file hashes. The original replay test compares unrounded values to nine decimal places. The separate decimal check tolerates an absolute 5.01 × 10⁻¹⁰ in the reported units. The supplementary CSVs store ten decimal places on floating fields for repeatable checks. Display precision is not statistical precision.

## Reproduction map

|File|Meaning and units|
|---|---|
|[Design](design.md), [income.py](income.py)|Original internal planning note and standard-library paired grid. No external preregistration or trusted timestamp. Markups are gross cost multiples, elasticity is positive and payout and budget are fractions.|
|[synthetic_income.csv](synthetic_income.csv)|54 settings. Output is constant-price domestic value added. GNI is nominal resident income. Cash and wages use the exact consumption deflator. Percentage changes always use each assignment's own baseline. Median and bottom are changes of level statistics. Initial low follows a slot. Losses count households. Min and max span the paired assignments. Sorted means 12345, reverse 54321. Equal changes the ownership distribution. Witness digits are one-based portfolio numbers in wage order. Multiple witnesses may attain an endpoint.|
|[rankings.csv](rankings.csv)|All 120 fixed assignments at markup 1.25, elasticity 1.5, payout .4 and budget .15. Monetary levels use baseline consumption units. Ranked_pct concerns the median level. Individual_pct is the median of longitudinal percentage changes. A plus sign between slot IDs marks a tie. A switch requires disjoint sets of occupants.|
|[decomposition.csv](decomposition.csv)|Five slots in each of four selected assignments, including the bottom switch 41235 at different parameters. Pre, hours, direct, pension, price and real use the initial unit of account, with the price interaction assigned to price. Hours is the wage contribution of changed hours. Tax and rebate are nominal increments in a separate full-levy calculation. Gap is signed required nominal compensation before policy.|
|[sensitivity.csv](sensitivity.csv)|Paired and separately assigned endpoints, sign classes, witness statistics, break-even reference price of the imported service and independent foreign orders. Free means separate direct and retirement lists. Foreign_q0 and foreign_q1 use foreign quantity at price one normalised to one. Rho multiplies growth factors. Switch and opposite-sign fields count assignments and carry no probabilities.|
|[exact_bounds.csv](exact_bounds.csv), [split.py](split.py)|Exact ratios of unscaled medians in six rank problems. Multiply by the common price factor before converting to growth. Free witnesses list direct and pension percentages by slot. Fractional assignments use one paired list with stable uniform margins.|
|[prices.csv](prices.csv)|101 budget shares from 0 to 50 percent at the other reference parameters. Endpoints and co-ranked median changes are percentages. The figure marks the two analytically derived thresholds.|
|[supplement.py](supplement.py), [theorem_check.py](theorem_check.py), [integer checks](theorem_checks.txt)|Sensitivity generator, general rotation check up to order six, all 63,504 five-by-five monotone threshold pairs, and a counterexample without common order. No external optimiser.|
|[manifest.csv](manifest.csv), [observed.csv](observed.csv), [observed_direct.csv](observed_direct.csv)|Hand-transcribed public observations and analyst bin widths. The manifest gives provenance IDs and checksums. Consult [sources.md](sources.md) before using.|
|[validation.py](validation.py), [derived.txt](derived.txt), [source_checks.txt](source_checks.txt)|Published-input reconstructions and conditional bounds, plus the illustrative gain thresholds. The all-population row in derived.txt assumes 10% exposure only overall. The stratified case in source_checks.txt assumes 10% separately in each bin.|
|[Searches](search.tsv), [returned links](hits.tsv), [claims](claims.csv)|Actual displayed search strings, ranked URL records and traceability from key results to checks. Direct source retrieval is recorded separately in sources.md.|

## Scope and acceptance

The original design is retained unchanged. Unbundling, the alternative foreign-order closure, the proof for divisible assignments, rank and budget-share illustrations, direct-only stock cross-check, display and survey stress calculations, compensating transfers and leisure valuations were added after the initial paired grid. They are exploratory. There is no sampling model for the grid, no statistical power calculation for causal effects, no country calibration and no holdout performance claim.

|Requirement|Status and evidence|
|---|---|
|Baseline and external identities|Locally passed. Six original checks and twelve supplementary tests cover arithmetic, source transcription literals, archive replay, conditional bound logic, rank ties and signed counterexamples.|
|Independent arithmetic|Internal AI reviewer checks 54 rows with decimal arithmetic and separate assignment bounds. [Response](review/response.md) reconciles the path changes and scope. The later proof was not independently refereed.|
|Primary-table check|SCF and HFCS published entries checked directly. Reproduction of source microdata, any omitted joint distributions and new human extraction remain open.|
|Manuscript|Two local pdfLaTeX passes, 15 pages and visual layout review. External peer review, independent priority search and review of the proof remain open.|
|Claims and limits|Explicit synthetic and survey separation. The result concerns current purchasing power in one period. It does not establish lifetime welfare, a country ranking, a social optimum or a speed threshold.|
