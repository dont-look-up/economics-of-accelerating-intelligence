# Who buys India’s software services and who receives the income?

**WP05 / WP04 · T3 · Exploratory companion · Revised 15 December 2026**

[English manuscript](paper.tex) · [Deutsche Zusammenfassung](summary_de.md) · [Evidence and input manifest](sources.md) · [Claim map](claims.csv) · [Review](review/review.md) · [Responses and correction](response.md) · [Validation](validation.md)

The RBI's final estimates permit US business process outsourcing (BPO) sales to have risen or fallen. A tighter result holds for cross-border software services of all types sold to the US and UK together. If the annual margins cover the same transactions within each year, they imply a nominal increase of at least **83 billion rupees**. The current-dollar bounds include both signs. The calculation cannot establish an increase in volume.

In the other direction, at least 94.78% of the decline in UK-based Indian affiliates' sales to India falls in the broad *Other Services* category. Even a precise lower bound on this label cannot tell us what technology changed hands.

A separate hypothetical example asks whether an Indian exporter could continue serving some markets manually. Under one decision it adopts AI for all buyers and Indian resident income falls. If it can preserve US contracts and choose separately elsewhere, income rises. Both results assume a common market mix and hold at every passive Indian ownership share of the upstream provider. Neither the contracts nor this market mix are observed.

**Correction to Table 2.** The earlier UK-only Mode 1 dollar interval was copied from the off-site line. The correct interval is **−16.5 to +21.5 billion dollars**. The underlying numerical output was already correct. See the [calculation and review record](response.md).

## Reproduce offline

Use Python 3.10 or later with assertions enabled and the standard library. No installation, credentials, network access or random seed is needed for the calculations. From this directory run

~~~sh
python3 -B verify.py
~~~

This checks the active SHA-256 list, the original file manifest and reviewer fingerprints, reruns four review programs, and runs 32 tests. The tests regenerate all **20 computed CSVs** in clean temporary folders and compare every byte. They enumerate contracts, compare both languages' table bodies and verify the plotted zero crossings. Verification leaves the distributed files intact. Local temporary files use the operating system's temporary directory.

To include a PDF build, install TeX Live 2022 or a compatible setup with the shared series packages and run

~~~sh
python3 -B verify.py --paper
~~~

Alternatively, `sh build-paper.sh` alone builds `build/paper.pdf` with two pdfLaTeX passes. The script rejects overflow and unresolved references. The series preamble is `../../../publications/v02/preamble.tex`. A standalone copy can use `T3_PREAMBLE_DIR` pointing to the directory containing the same preamble. Figure 1 reads [frontier.csv](frontier.csv) directly. No image download is needed. [Validation](validation.md) identifies the preamble and inspected PDF by hash. The local build directory is excluded from [SHA256SUMS](SHA256SUMS).

To regenerate numerical outputs **in place**, run

~~~sh
python3 -B network.py
python3 -B audit.py
python3 -B integration.py
python3 -B verify.py
~~~

The four initial RBI extracts, the reviewer's [reverse-flow input](review/reverse.csv) and [comparator entries](comparators.csv) are fixed transcriptions. [Review bounds](review/reverse_bounds.csv) are an additional checked dependency of the integration script. New vintages require checking scope, units, variable order and classification before use. No command refreshes sources or rewrites checksums.

## Trace the results

1. In [witnesses.csv](witnesses.csv), take the earlier upper and later lower combined Mode 1 amounts. The difference, 1,193,178 − 1,184,878, is 8,300 crore. Compare the [bounds](bounds.csv), [currency checks](currency_check.csv) and [coverage experiments](coverage_stress.csv) before interpreting this result.
2. Compare the UK host total with the value outside *Other Services* in [review/reverse.csv](review/reverse.csv). The [review verifier](review/reverse.py) constructs full host-by-activity tables. The [integrated check](integration.py) also computes the endpoints directly.
3. In [sensitivity.csv](sensitivity.csv), the common mix under expansion at fee 20, full domestic exporter ownership and provider margin 0.60 yields an ownership threshold of 77.26%. The offer fails the [participation test](adoption.csv) if the entire prior manual business can be retained. At fee 8 and the lowest expansion factor of 1.15, exporter profit rises to 40.25 while the resident change ranges from −1.45 to +4.07.
4. In [decisions.csv](decisions.csv), filter for pattern B, fee 8 and probe `base`. The permitted decisions differ. Check the resulting three market indicators and the position of zero between the two resident intervals. Then compare `benchmark`, `retire2` and `control`. Read the hypothetical bundled offer separately from the realized allocation.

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
|[classification.csv](classification.csv) and [oecd_scope.csv](oecd_scope.csv)|US share of the RBI computer-services activity by year and unit. The OECD calculation instead uses shares of all calendar-year gross exports. It checks the scope of T2.|
|[coverage_stress.csv](coverage_stress.csv)|Final and reporting-only ranges, adverse omissions and destination switches needed to erase the floor, scale of a related-party increment and the annual-rate envelope.|
|[strata.csv](strata.csv)|Two feasible reporting and residual tables per year attaining the two bounds on the reported component. The axes are combined US + UK versus other destinations and Mode 1 versus all other modes.|
|[affiliate_check.csv](affiliate_check.csv)|Minimum UK *Other Services* decline and maximum UK BPO decline divided by the UK net decline in sales to India.|
|[decisions.csv](decisions.csv)|56 common-mix portfolios covering two order vectors, two fees, seven cost or ownership cases and two decision rules. All include an intact manual alternative and full resident ownership of exporter profit.|

### Reading the 56 decisions

The scenarios `base`, `retire2`, `retire_max` and `control` use the factor 60/42 for productivity. The next three alternatives, `lower`, `benchmark` and `upper`, use factors 1.14, 1.15 and 1.16. Retirement is zero except where specified as 2 or the lower of the fee and 10. The exporter has an existing stake of 30% of the provider's profit on these transactions in `control` and zero otherwise. The word *control* in this code identifies the decision maker's objective. It does not assert corporate control.

The three country indicators equal one for adoption. `separate=1` allows distinct decisions. `initial_adopting_share` is the baseline share switched and `adopted_output` is actual post-change automated volume relative to total initial volume. `Q_if_all` assumes every market adopts. Fields beginning `bundle_` give hypothetical all-market cutoffs or offer outcomes even if the offer is rejected. A negative retirement threshold means no replacement is needed. Equality retains manual production. Profit fields are levels. `private_gain` measures the change in the exporter's objective including its existing claim. `delta_Y_stake` and `delta_Y_full` refer to the chosen portfolio at the minimum feasible and full upstream resident ownership shares. A stake held by the exporter is already included in those shares.

## Design, review and history

Read the [initial design and addenda](design.md), [later extension plan](extension-design.md), [review exposure record](review/preread.md), [review programs](review/README.md) and [public responses](response.md). The first [search record](searches.csv) and [review searches](review/queries.csv) include repeated sources. The review has its own [evidence log](review/sources.md). The integration agent had already conducted the separate review. Human re-extraction, review by an external specialist and validation of contract assumptions remain open.

The directory `reviewed/` preserves the six superseded files under their initial names with `.txt` appended. Other files in the [old manifest](reviewed/SHA256SUMS.txt) remain byte-identical in this directory. The verifier checks that reconstruction against the reviewer's [target hashes](review/target-fingerprints.txt). The archived manuscript retains the earlier UK transcription error. The current manuscript is [paper.tex](paper.tex).
