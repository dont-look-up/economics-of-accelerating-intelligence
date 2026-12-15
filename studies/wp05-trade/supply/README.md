# WP05 T5 · A stake in a sole supplier

**Exploratory working draft 0.2 · 15 December 2026**

[English manuscript](paper.tex) · [Deutsche Zusammenfassung](summary_de.md) · [Claim map](claims.csv) · [Criticism and responses](response.md) · [Validation](validation.md)

The Dutch equipment group ASML has an indirect 24.9% interest in the partnership above its German supplier of optical columns. For that component the sourcing relationship runs both ways. Between 2024 and 2025 ASML's proportionate share of reported investee income rose by EUR 91.5m. Recognized income rose by EUR 6.9m and cash receipts by EUR 95.1m. Recognized income per EUR 100 purchased fell. These three measures overlap. The stake cannot be applied to invoices to find national income.

The supplier's account of financing also matters. At the published amounts, no more than EUR 70.129m of two 2025 draws totaling EUR 613m fit its named ASML loan column under the stated gross repayment and timing restrictions. A separate prepayment attribution is suggestive but leaves the transaction match unresolved. A hypothetical decision explains why a financial interest can discourage a voluntary switch while leaving the choice to restore failed production unaffected.

At the downstream chipmaker TSMC, a 20% ceiling on accelerator sales and nonnegative net costs by activity cap the category at 39.35% of 2025 operating income. Even over a wide sales range, explaining the full 2024–25 increase takes a margin shift of at least 48.94 percentage points. These are conditional accounting results. AI-specific orders, incremental profits, upper-tier ownership, national incidence and the physical loss from a named bottleneck remain unmeasured.

## Evidence and files

* [Design](design.md) selected after inspecting published levels, before the panel run. Annual group reports, notes and contracts, 2023–25. [Sources and screening](sources.md), [field definitions](dictionary.md), [machine-readable columns](schema.csv), [panel extracts](data/).
* [Changes](results/changes.csv), [accounting tests](results/ledger.csv), [geography](results/geography.csv), [decision grid](results/substitution.csv), [accelerator frontiers](results/frontier.csv) and [thresholds](results/thresholds.csv). Retained comparisons include failures. The assignment is one international case, neither an industry sample nor a forecast.
* Later tests cover [cash and tax](cash-amendment.md), [losses and time windows](loss-amendment.md), [bilateral financing](financing-amendment.md) and [precision and geographical classification](precision-amendment.md). The [first run manifest](RUN.sha256) preserves the compared programs and tables.
* The [independent internal reconstruction](review/independent.md) was completed without access to the main outputs. It shares the design and transcriptions. The [later comparison](review/followup.md) uses analyst outputs. The financing and customer-location extensions came afterward. No outside human audit.

## Reproduction

From this directory in the series repository, run the offline checks with Python 3.11 or later and the standard library.

~~~sh
python3 -B verify.py
~~~

This checks [SHA256SUMS](SHA256SUMS), the design and review manifests, both review programs, and the tests. The tests recalculate all 20 CSV outputs and nine TeX inputs in memory and compare the saved bytes. The optional paper build also requires pdfLaTeX with the series packages and the preamble at `../../../publications/v02/preamble.tex`.

~~~sh
python3 -B verify.py --paper
~~~

The two-pass build writes `build/paper.pdf`. The script [build-paper.sh](build-paper.sh) also works directly. For a separate study directory set `T5_PREAMBLE_DIR` to the folder containing the same series preamble. The build folder and the aggregate manifest itself are excluded from that manifest. See [validation](validation.md) for the tested environment and output hash.

To **replace** the numerical and display files with a fresh derivation in a disposable copy, run

~~~sh
for step in supply cash loss financing precision exhibits
do
    python3 -B "$step.py" --write
done
python3 -B verify.py
~~~

Omit `--write` for comparison only. The [review](review/) can be checked separately with `python3 -B review/independent.py` against [first.txt](review/first.txt) and `python3 -B review/compare.py` against [compared.txt](review/compared.txt). All calculations are deterministic. No downloads or credentials are needed for arithmetic replication. Rechecking the original sources requires separate access.

## Place in the series

T5 checks an identification condition for the trade studies. An upstream profit share in a resident-income equation would require evidence on the profit base, legal and beneficial owners, investor taxes and onward distributions. The reported stake supplies one corporate link only. T5 neither changes earlier accounting identities nor estimates their national parameters. The equipment and foundry calculations cannot be added to services, labor estimates or the same underlying issuer reports as independent observations.
