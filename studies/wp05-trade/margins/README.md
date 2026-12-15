# What stays at home when an exporter buys AI abroad?

**WP05 / WP04 · T2 · Research draft 0.2 · 15 December 2026 UTC**

[15-page paper](paper.pdf) · [Deutsche Zusammenfassung](DE.md) · [Claim index](claims.csv) · [Evidence](review/sources.md) · [Critique](review/T2.md) · [Response](response.md) · [Manuscript](paper.tex)

Consider a service exporter charging 10% less, selling 17.12% more and paying a wholly foreign fee of 5% of the old unit revenue. India's computer and information case needs the **smallest replacement relative to that fee** among the four selected cases, 25.26%. It needs the **largest relative to previous foreign content**, 20.94%. The other three need 18.49–19.36% of their old foreign content.

If at most one fifth of the old block can disappear, the Indian case loses domestic value even at that limit. The others can gain. All four can gain at the limit with just 0.1% extra orders, and all four lose with 0.3% fewer. A firm with sufficient domestic cost savings can choose the purchase even when domestic value falls. Every such comparison is conditional on the stated technology, behavior and eligible obligations. Trade data alone identify no contract the firm could cancel.

The November 2026 OECD notes provide provisional 2024 industry inputs for India, Israel and Costa Rica. The February 2026 industry figures for 2022 are search-index observations retained only for sensitivity. The earlier assertion of archived February PDFs is **withdrawn**. No unrounded bilateral industry cells were recovered. The bounds describe what the cited margins alone permit.

Indian computer and information exports could all go to US buyers under the two OECD margins alone. In the separate RBI software survey that allocation is impossible for its computer-services category. [T3](../network/) investigates the latter market and contract choices. The matched UK change in Mode 1 is **−16.5 to +21.5 billion current US dollars**. The off-site classification instead gives −16.2 to +21.2 billion. The surveys cannot be merged from these margins. [T4](../migration/) examines a different channel of cross-border income.

## Reproduce offline

From this chapter directory, use Python 3.11 or newer with assertions enabled. Only the standard library is needed. The calculations make no downloads, require no credentials and use no randomness.

~~~sh
python3 -B replicate.py
~~~

The command verifies the active manifest, rebuilds eight earlier outputs in memory, runs 691 numerical checks in a second implementation, compares the first reviewer's ten T2 transcript lines, and runs 25 tests. These include both historical manifests, all eleven new CSV and TeX outputs in a temporary directory, the 38 data rows in ten numbered tables, the German table and its RBI intervals, the plotted data, 192 participation examples, a grid across the allocation boundary and a check on RBI classifications. It verifies the manifest again after the run.

To build with pdfLaTeX, use a checkout containing the [shared preamble](../../../publications/v02/preamble.tex) and the series TeX packages. The script runs twice, tests the log and writes **paper.pdf** beside paper.tex. The build here used TeX Live 2022. Exact PDF bytes can differ with another engine or package version. Run the digest check before substituting a local PDF.

~~~sh
sh build-paper.sh
~~~

Optional, with the corresponding [T3](../network/) files present, compare the two implementations and the T3 bundled contract examples. The [five T3 hashes](review/t3.csv) identify the matching snapshot. The command compares 104 quantities including 12 offers and stops if a source file changed.

~~~sh
python3 -B compare_t3.py ../network
~~~

## Contents and interpretation

|Material|Purpose|
|---|---|
|[First design](design.md), [amendment](amendment.md), [integration decisions](extension.md), [post-result additions](response.md)|Record decisions made after viewing data and earlier results. No external registration.|
|[Original source register](sources.md), [manifest](extract_manifest.csv), [new checks and reuse terms](review/sources.md)|Define the inputs and their units. The cash flow exercise uses the OECD inputs. The separate RBI and Israeli payroll checks have their own populations.|
|[Earlier queries](searches.csv), [follow-up queries](review/searches.csv), [returned URLs](review/results.csv), [unverified requests](review/unverified_requests.csv)|Trace the targeted source checks and access limits.|
|[Earlier code](reproduce.py), [Decimal check](audit.py), [review replay](review/check_trade.py)|Keep the first 16 scenarios and reproduce the earlier review and revised calculations. The isolated replay removes the separate F2 analysis and adjusts the data path.|
|[New accounting](extension.py), [figure and tables](typeset.py), [derived outputs](extension/)|Calculate the substitution and participation cases, destination uncertainty and RBI scope comparison.|
|[Version record](archive/README.md), [prior review script](review/check.py.txt), [prior transcript](review/checks.txt)|Preserve earlier documents, withdrawn claims and file digests separately from the active findings.|

**Units.** A domestic change in Tables 2–5 is measured per 100 initial national gross exports. The replacement amounts, bill and variable costs in the code are fractions of initial unit revenue. The share called old in the capacity file is the required replacement divided by the old foreign content. The share called u divides it by the new foreign content. In the decision file, profit_change compares the purchased technology with the manual alternative. The field d_delta compares domestic value after purchase with historical value. The field d_if_voluntary uses historical value as the reference even when the manual option contracts. The setup ceiling is scaled by initial industry sales. Roots are reported outside feasible intervals as diagnostics.

**Verification limits.** The integration and review are internal AI-assisted checks. They establish reproducibility at the recorded inputs. No original-document bytes, linked businesses, observed AI shock, probabilistic error bands, human validation or causal identification are claimed. Preserve source acknowledgment and downstream requirements in the [reuse record](review/sources.md).
