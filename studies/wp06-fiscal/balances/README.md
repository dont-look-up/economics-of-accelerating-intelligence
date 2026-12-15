# When job losses bunch together

WP06-F · Research draft 0.2 · 15 December 2026

[English paper](paper.pdf) · [LaTeX](paper.tex) · [Deutsche Zusammenfassung](summary_de.md) · [Claim map](claims.csv) · [Data guide](data-guide.md) · [Internal review](review/revision.md)

A short burst of job loss can leave the treasury with less debt over time but larger sales of new bonds in its busiest quarter. The chapter derives when collection rules, household overlap and public advances matter. It then reconciles two published financing plans and uses Brazilian debt statistics to show why maturity and repricing cannot be read from a single percentage. All simulated shocks are conditional. No AI employment effect, probability of crisis or national debt path is estimated.

## Reproduce the calculations

From `studies/wp06-fiscal/balances/`, run the following in a clean checkout. Python 3.10 or later with the standard library, including `lzma`, is sufficient. The process needs write access only to the system temporary directory. Use normal assertions.

    python3 -B replicate.py

The verifier checks [SHA256SUMS](SHA256SUMS), four design digests and the preserved portions of both historical manifests. It creates a new directory with the programs and inputs, runs the six calculation scripts and both versions of the historical internal check, compares 20 generated tables by bytes after decompressing the one XZ file and runs 37 tests on the regenerated data. It makes no external requests and does not write to the source tree. A mismatch is an error. Check the environment and numerical differences before changing a checksum.

For a quick check of the shipped tables use `python3 -B -m unittest -v`. To inspect the compressed history, use `python3 -B -c "import arrears as a; print(a.read(a.ROOT/'arrears/histories.csv.xz')[0])"`. The historical model scripts overwrite their local tables if run individually. The isolated verifier avoids this.

## Typeset the paper

    sh build-paper.sh

The two-pass pdfLaTeX build expects TeX Live 2022 or newer with the series fonts and PGFPlots. It reads the shared `../../../publications/v02/preamble.tex`, alternatively `FISCAL_PREAMBLE_DIR` pointing to a directory containing that file. Figures read the local CSV tables. The output is `build/paper.pdf`. The build rejects undefined references, overfull boxes and oversize output. Typesetting is separate from the numerical replay. PDF bytes can depend on the installed TeX distribution. The manifest excludes itself and generated build files.

## Sequence of research decisions

1. [Original comparison](design.md) and [household extension](design_pairs.md). The first design, model, tests and 480-path table are unchanged from the earlier calculation. The calendar alternatives, household extension and source checks followed its internal review. [Review record](review/referee.md) and [earlier response](review_response.md).
2. [Arrears and debt maturities](arrears-design.md) were specified after learning the earlier results. [ARREARS.sha256](ARREARS.sha256) records the text fixed before the 2,592 paths were calculated.
3. [Official financing checks](financing-design.md) followed inspection of selected tables. [FINANCING.sha256](FINANCING.sha256) identifies the plan before the arithmetic. Five nonzero residuals motivated the [joint rounding check](rounding-design.md), fixed in [ROUNDING.sha256](ROUNDING.sha256).
4. [Levy-base sensitivity](levy-design.md) and [LEVY.sha256](LEVY.sha256) record the additional signed exercise motivated by the first arrears run. Eight of 40 histories require rebates and remain outside the earlier grid.

All design times and hashes are internal records. There is no claim of external registration, independent time certification, human peer review or external data validation. The opening counterexample was chosen after reading the financing results. It illustrates a possible disagreement between two measures. The grid counts have no probability interpretation.

## Sources and limits

The inherited [source register](evidence.csv), [transcribed observations](inputs.csv), [search decisions](search.md) and [query log](queries.csv) remain unchanged. The additional [institutional and rights register](institutions.md), [financing inputs](financing/inputs.csv) and [searches](search_financing.csv) specify the newer checks. Historical portal values and publication estimates were transcribed manually. The scripts reproduce calculations from those transcriptions. They do not retrieve private microdata or guarantee the continued availability of earlier releases. See [data-guide.md](data-guide.md) for definitions and cash-flow timing.

The empirical interfaces to WP02, WP04, WP05, the WP06 coverage paper and WP08 are described in Section 21. None is used as a numerical input. The model contains no estimated causal link from adoption to separation, tax bases or borrower losses. Claims on household arrears are carried at face value. Output is fixed and domestic owners absorb each bond sale. Extending the exercise to market prices or an actual programme requires new data and a different financing model.
