# WP05 / WP04 · T3 — India's software exports, buyer exposure and income

**Exploratory companion · 14 December 2026**  
[English manuscript](paper.tex) · [German summary](summary_de.md) · [Design and amendments](design.md) · [Evidence and rights](sources.md) · [Search log](searches.csv) · [Claim map](claims.csv)

The final RBI margins imply combined US and UK Mode 1 growth of at least INR 8,300 crore. The displayed USD range spans both signs. Even the sign of US BPO growth remains unknown. Hypothetical contracts show why location and ownership matter separately. With a preserved manual business, the high-fee examples fail the exporter's participation test. A low-fee example still allows both signs of resident income at identical sales and wages. No causal or forecast claim is made.

## Offline replication

Run from this directory with unoptimized Python 3.10 or later. The checked interpreter was CPython 3.14.1. No installation, network, seed, paid data or external credentials are required. The first two commands are read-only checks of the archived files. The tests regenerate all 14 numerical CSVs in a fresh temporary directory and compare every byte. The next three commands update the local output files and check them again.

    shasum -a 256 -c SHA256SUMS
    python3 -B -m unittest -v tests test_audit
    python3 -B network.py
    python3 -B audit.py
    shasum -a 256 -c SHA256SUMS

On Linux, `sha256sum -c SHA256SUMS` is equivalent. Do not pass Python's optimization flag since the programs include assertions. Raw margins are fixed local transcriptions. New vintages require a separate verification of scope, order, units and tests. No script silently refreshes data or checksums.

For the PDF, use TeX Live 2022 or newer with the packages in the shared series preamble. The script runs pdfLaTeX twice and rejects overflow and unresolved references. The computed figure reads [frontier.csv](frontier.csv). The text and manuscript tables are typeset from checked results by hand. Inspect those numbers again if inputs change. The PDF and transient build files are excluded from SHA256SUMS.

    sh build-paper.sh

The expected output is `build/paper.pdf`. Inside the series the preamble is `../../../publications/v02/preamble.tex`. When copying this directory elsewhere, set `T3_PREAMBLE_DIR` to the local directory containing that same preamble before running the build.

## What to check

1. Review [sources.md](sources.md) for the four input files, release-level attribution, access limits, units and the absence of a matched firm panel. Source files remain RBI material. Only calculated quantities are attributed to this study.
2. For [T3.2](claims.csv), compare the two INR Mode 1 tables for `change=lower` in [witnesses.csv](witnesses.csv). The upper 2024–25 cell is 1,184,878 and the lower 2025–26 cell is 1,193,178. Their difference is 8,300. The `combined,mode1` rows in [bounds.csv](bounds.csv) also give the upper change and the separate USD calculation.
3. For T3.6, select `diffusion,20,1,0.6,1,common` in [sensitivity.csv](sensitivity.csv). The ownership threshold is 0.77260043. [adoption.csv](adoption.csv) shows why it cannot pay the old exporter profit at that fee. Select the low-volume expansion case with fee 8 instead. At Q = 1.15 the exporter earns 40.25, while the change for all residents ranges from −1.45 to +4.07.
4. For T3.7, [frontier.csv](frontier.csv) has two exact zero crossings. Figure 1 interpolates only between the active-set changes, so the plotted boundaries are piecewise linear. [us_share.csv](us_share.csv) gives the separate decision boundaries when the US fraction of national BPO alone becomes observable.

## Output dictionary

The generators use fractions for economic calculations and serialize fractional values to eight decimal places. Extra digits serve numerical comparisons only. All conditional changes are per 100 of baseline BPO sales, without national scaling. Percent fields end in `_pct`. The original scenario codes `diffusion` and `dominance` denote order patterns A and B only. Neither describes measured market power. The two fees are crossed with both patterns.

|Output|Meaning|
|---|---|
|[growth.csv](growth.csv)|Annual levels, changes, percentage growth and change divided by national change. Only disjoint subsets can be added. Fields beginning `imputed_` are final less reported, with no reconstructed imputation.|
|[bounds.csv](bounds.csv)|Displayed marginal bounds in each unit. `combined` means US plus UK. `computer+offsite` means the intersection of the two categories and destination.|
|[witnesses.csv](witnesses.csv)|INR examples attaining lower and upper changes. Group denotes US plus UK. Yes denotes the specified classification.|
|[coverage.csv](coverage.csv)|Reporting companies as a fraction of contacted companies, reported shares of final exports and BPO, residual activity share within BPO, and reconciliation gaps in crore.|
|[diagnostics.csv](diagnostics.csv)|Rounding envelopes around lower bounds, break-even and implied growth in INR per USD, conversion at total-implied rates, and hypothetical geographic reassignments.|
|[currency_check.csv](currency_check.csv)|Intersection of common exchange-rate intervals assuming exact INR displays and USD rounding to nearest 0.1 billion. A lower endpoint above the upper indicates incompatibility of this assumption.|
|[affiliate_derived.csv](affiliate_derived.csv) and [affiliate_comparison.csv](affiliate_comparison.csv)|Host share within local or reverse sales. The comparison adds earlier year and remaining hosts. Amounts in INR crore.|
|[sensitivity.csv](sensitivity.csv)|288 deterministic combinations of two demand vectors, two fees, four market caps, three upstream margins, two exporter ownership shares and three assignments. `lo` and `hi` minimize and maximize volume. `common` fixes BPO intensity. Its repetition at different caps is intentional. `resident_theta0/1` are changes. Break-even fractions are unclipped.|
|[ledger.csv](ledger.csv)|36 gross flow accounts for the unrestricted cap, 60% AI margin and full resident exporter ownership. The three BPO fields are shares of national BPO. Stage is initial or one of the ownership endpoints. `india_resident` is a level. `net_` subtracts market spending from resident factor receipts. Fee equals upstream labor plus upstream profit. Avoid double counting.|
|[frontier.csv](frontier.csv)|Income bounds at cap changes and roots for A with fee 8 and zero upstream ownership and B with fee 20 and full ownership.|
|[fee_limits.csv](fee_limits.csv)|Common-mix fee cutoffs and sign of income response at endpoint ownership. Apply only within the nonnegative-profit domain 0 to 43. A threshold outside that range excludes a switch in the domain.|
|[us_share.csv](us_share.csv)|B with fee 20, both ownership stakes at one, upstream margin 60%, unrestricted cap. UK maximum is a fraction of national BPO.|
|[adoption.csv](adoption.csv)|Participation check. Manual unit profit stays at 30. Adoption requires manual volume strictly below the break-even manual volume. Ties retain manual supply.|

## Validation and limits

Thirteen tests cover subset enumeration on five unit atoms, historical cells, exact accounting, invalid caps, assignment vertices, independently reconstructed grid values, roots, figure interpolation, participation and isolated replay. Equality is exact before export. The second test module uses explicit tolerances of 6e−9 to 2e−7 for calculations from rounded cells. The scripts are deterministic. No simulation uncertainty, confidence interval or forecast validation is implied. This is an internal AI-assisted reimplementation using the same source material. Independent human extraction, a verified microdata cross-tabulation and external review remain outstanding.
