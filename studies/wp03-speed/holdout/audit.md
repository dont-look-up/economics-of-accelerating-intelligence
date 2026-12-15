# H1 · Freeze, data and audit record

## Chronology and scope

14 December 2026 UTC. A separate AI evaluator within the series was asked to design and implement this check. Before fixing methods, the evaluator read the schema, source manifest, the calendar protocol's methods and training-only rows. The start of 2008, the 2020 disruption and a known 2025 data break informed the choice of windows. The parent project already had analyses spanning these dates. Their outcomes were not reviewed by this evaluator before the protocol lock. This process cannot establish independence from general knowledge of US economic history or turn a previously used sample into virgin data. There was no external registration or human review.

1. Training data were read only through December 2007. A hand-entered fixture failed on the January 1995 baseline row. A second read corrected three test constants documented in the protocol. The loader itself was unchanged. A complete dry run used 213 synthetic future rows obtained by cycling the training set.
2. The SHA-256 values below were sent for freezing before actual scoring. The coordinating process confirmed local commit `94ae773a3cd7625d81f8ad781c4d7a13ea917f0d`, tree `a039ec5944f960c479e34cd31619b044c5072cde`, and then authorized opening the holdout. The [public mirror of the protocol and code](https://github.com/dont-look-up/economics-of-accelerating-intelligence/tree/62600a7fa39bc781ecced4d8d5961cfa84957d0d/studies/wp03-speed/holdout) was confirmed separately. The timing guarantee pertains to the internal lock. No public timestamp is presented as independent registration.
3. Before actual scoring, a second implementation was written with alternative numerical methods. The lock-only test matched both frozen files. First scoring began at 22:45:41 UTC and completed at 22:45:46 UTC on CPython 3.14.1, using 4.59 seconds elapsed, 4.51 user and 0.07 system on the host. The secondary check completed by 22:45:50 UTC in 4.17 seconds. Both succeeded. No optimization flag, remote execution, Monte Carlo draws or paid data. The exact runtime depends on the host.
4. Prior calendar source notes and BLS pages were consulted after scoring to cross-check provenance. No forecast, criterion or window was changed. A first PDF pass failed at a LaTeX table boundary. A subsequent page break stranded a paragraph. Both were typesetting issues and were repaired outside the frozen pair. Tables and the figure are formatted from the score files by render.py. The failure example in the text was chosen from the prespecified worst-error diagnostics.

|Object|SHA-256|
|---|---|
|[protocol.md](protocol.md)|`e3a80f0579ab6e599817511dca1fd43e7a524d0657afdbee754249864777e28a`|
|[holdout.py](holdout.py)|`4a970a91bc6d0c714092bcb5f26896d15f519d51489e490699af448361a30c79`|
|[Joined source](../calendar/data/flows.csv)|`4c62726f9d2b7f00060176e8d7dae3206a16d196fbc2ac8c3da4d050b12830b2`|
|[Series manifest](../calendar/data/manifest.csv)|`43cd524fb39f145fd74ba3eb791d9e3855d50c4e3d9e6819a039402df73c5eec`|
|[Calendar protocol](../calendar/design.md)|`181309e78603bfffd11eba02f4b899718bcc0f3dc2b1bc329c6636d0a4b8dd43`|

## Source register

Source of all nine observed flow series is the **US Bureau of Labor Statistics**, Current Population Survey, via FRED, Federal Reserve Bank of St. Louis, retrieved 14 December 2026. Monthly, seasonally adjusted, thousands of persons, civilian noninstitutional population age 16 and over. The [upstream manifest](../calendar/data/manifest.csv) supplies titles, series URLs and update dates. In E, U, N destination order the series IDs are LNS17000000, LNS17400000, LNS17800000 from E, LNS17100000, LNS17500000, LNS17900000 from U, and LNS17200000, LNS17600000, LNS18000000 from N. The input's column order differs. Both programs read by name. Duplicate and missing in-scope months trigger failure. Counts outside the three states, later gap months and years before 1995 never enter a forecast. The parent data file is reused without a second extraction or redistribution here.

* [BLS research flows](https://www.bls.gov/cps/cps_flows.htm), introduction, data, historical discussion and footnote 1. Month-to-month household overlap is about three quarters. Estimates reconcile flows with stocks and undergo seasonal adjustment and revisions. The BLS describes a 2008 update affecting earlier data. Treating the full history as it appears in 2026 is a source of possible look-ahead relative to actual release vintages. The code avoids later dated rows when fitting, but it cannot remove this issue. A genuine real-time replication would require vintage-specific inputs and release lags.
* [BLS shutdown documentation](https://www.bls.gov/cps/methods/2025-federal-government-shutdown-impact-cps.htm), question 2, and [recent flow table](https://www.bls.gov/web/empsit/cps_flows_recent.htm), final note. Collection ceased for October 2025. Both October and November flow estimates are absent because they need adjacent observations. No bridge or interpolation across this gap was used.
* [BLS copyright guidance](https://www.bls.gov/opub/copyright-information.htm) designates government material as public domain with an exception for pre-existing copyrighted imagery. BLS attribution is retained. No imagery, external full texts or restricted microdata are included. No endorsement is implied.

### Source checks after the lock

Five targeted web searches on 14 December 2026 each returned ten entries before deduplication. Filters were the domain restrictions in the queries alone. This checked primary documentation, without attempting a systematic review.

|Actual query|Disposition|
|---|---|
|site:bls.gov cps labor force status flows research series matched households gross flows seasonal adjustment E U N current population survey|Opened BLS research page, checked definitions, history and revisions.|
|site:bls.gov labor force status flows data October 2025 missing November 2025 CPS flows government shutdown|Opened BLS shutdown page and followed the parent source note separately to the flow table.|
|site:bls.gov CPS 1994 redesign labor force status flows 1990 monthly adjustments seasonal revisions research series|Same main page, counted once. The design already fixed January 1995.|
|site:bls.gov public domain reproduction usage acknowledgement data government BLS copyright|Opened the BLS copyright page. No third-party content reused.|
|site:bls.gov CPS seasonally adjusted historical data updated January 5 years revisions annual household|Screened [January 2025 methodology](https://www.bls.gov/cps/seasonal-adjustment-methodology-2025.pdf). A general revision window was not imposed as an exact guarantee about these nine flow series.|

## Cross-checks and open risks

The alternate implementation uses a different log-odds feature ordering, ordinary means, a separate intercept and a pivoted Gauss–Jordan solver. The primary program uses centered responses and Cholesky factorization. Backward recursion checks forward survival accumulation. All nine predicted and realized one-step probabilities were compared at 1,704 model-origin pairs, together with duration, final survival and signed row contributions' sum at all 6,064 model-window pairs. Full-period MAE, RMSE and the eight decision cells were independently recomputed from exported scores. Absolute tolerance is 2e−8 for this cross-check of rounded output. Both implementations share the source data and the same evaluator. Numerical agreement cannot validate assumptions about worker selection or the behavior of displaced cohorts.

There is no prediction interval or causal identification. Mechanically related rates, repeated households, serial correlation, reused training data, multiple horizons and overlapping targets rule out an independent-trial interpretation. Deleting evaluation windows leaves prior training intact. A decline in forecast error can reflect business-cycle persistence, structural composition shifts, survey noise, or revisions. This exercise does not isolate the cause.
