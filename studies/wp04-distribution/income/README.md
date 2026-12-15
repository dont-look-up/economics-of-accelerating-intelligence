# Who captures the gains?

**WP04 · F2 · Research draft 0.2, 15 December 2026.** [English manuscript](paper.tex) · [Deutsche Zusammenfassung](summary_de.md) · [Claim register](claims.csv) · [Sources and access](evidence/sources.md) · [Revision report](review/response.md)

Four of five households can lose current purchasing power while the median rises by 13.68%. This is a constructive example. The paper asks what remains identifiable when one observes distributions of labour and portfolio shares separately. It gives sharp bounds, counterexamples, two ways to model the goods market and welfare comparisons. A distinct survey exercise measures what published participation and holding amounts could imply for payments restricted to owners. It supplies no calibration for the synthetic model.

## Reproduce

From this directory, run the following commands with Python 3.11 or newer, a C++17 compiler on PATH, and a TeX installation with pdfLaTeX and PGFPlots.

```sh
python3 -B replicate.py
sh build-paper.sh
```

The first command checks [SHA256SUMS](SHA256SUMS), the two archived snapshots and the dated revision note. In a temporary directory it regenerates the numerical baseline, executes 18 baseline tests, checks the original arithmetic and the separate combinatorial sweep, generates the revision results, verifies them by other methods and compares 23 files byte for byte. No network or Python packages are used. The default sweep invokes `c++ -O3 -std=c++17` in temporary storage. `python3 -B replicate.py --python-only` verifies the saved sweep by checksum and reruns the other checks. Use the default command to verify the C++ result computationally.

The second command compiles twice in `build/print/` and writes `build/paper.pdf`. It uses the series file [publications/v02/preamble.tex](../../../publications/v02/preamble.tex). Outside the series tree, pass the directory containing that file as the first argument. The tested preamble SHA-256 was `5ff499d2e227245a240f3bdf8cf625b71f6f8377a371f36d1ce57414e50350b3`. The archive manifest covers the distributed chapter sources, transcriptions, numerical outputs and prior manifests. The external preamble, the manifest itself and build products are outside it. Byte comparisons of numerical files target the tested CPython 3.14.1 environment. Compiler and TeX versions may affect timing and PDF bytes.

## Read in order

1. [Initial design](baseline/design.md) fixes a 54-setting artificial grid and two survey sources. [Baseline archive](baseline/README.md) includes the earlier manuscript, input manifest, checks, initial critique and response. The archived manuscript assumes its former depth in the tree. Use the root manuscript and build command here for publication.
2. [Initial mathematical attempt](bounds/prereading.md), [review](bounds/review.md) and [verification](bounds/README.md) provide an alternative proof, exact threshold dual, all-rank enumeration and failures outside the theorem. These are AI-internal checks. The label “referee” in the preserved records denotes the assigned role. There has been no human peer review.
3. [Dated revision questions](extension.md) and [their checksum](EXTENSION.sha256) precede the three-way, basket and welfare extensions. The [response](review/response.md) records further exploratory choices. No seal constitutes external registration.
4. [Survey ledger](evidence/sources.md) separates original and revised vintages, observations, illustrative exposure rates, search limitations and rights.

## Numerical map

Percent changes are relative to the baseline for the identical assignment and demand rule. A five-digit order assigns portfolio indices 1 to 5 to increasing labour shares. The markup column uses hundredths in the root revision tables, with 125 meaning 1.25. The payout column in the three-way results uses tenths, with 4 meaning 40%. Monetary thresholds there are per-unit cash times one million. Read the local header for units in the earlier archive.

| Inputs or routine | Result | Interpretation |
| --- | --- | --- |
| [Original grid](baseline/income.py), [original checks](baseline/validation.py) | [Grid](baseline/synthetic_income.csv), [exact endpoints](baseline/exact_bounds.csv), [rank switches](baseline/rankings.csv), [demand](baseline/sensitivity.csv) | Paired claims and fixed slots. The [separate claims](baseline/review/unbundled.csv) allow direct and funded claims to move independently. |
| [Threshold check](bounds/check.py), [sweep](bounds/rank_hulls.cpp) | [Arithmetic](bounds/arithmetic.txt), [hulls](bounds/hulls.csv) | Rows at different ranks reuse the same multisets. Do not add them. |
| [Three-way transport](transport.py) | [Endpoints](results/three_way.csv), [certificates](results/three_way_dual.csv) | Each triple is one-based (wage, direct, pension). Marginal masses are one per type. Ratios precede common output and cost-of-living factors. |
| [Basket LP](baskets.py) | [Thresholds and witnesses](results/baskets.csv) | `attained=0` marks a sharp limiting value. The limiting weights alone then fail the strict second constraint. The listed pivot permits approximation. |
| [Profile](profiles.py) | [Rank changes](results/profile.csv), [front figure](figures/example.tex), [access curve](figures/access.dat) | Cross-sectional rank ratios and sorted individual ratios use different pairings. [Price curves](baseline/prices.csv) supply Figure 2. |
| [Counterexample and welfare](welfare.py) | [Two types](results/counterexample.csv), [levels by assignment](results/welfare.csv), [welfare summary](results/welfare_summary.csv) | θ values retained claims as a fraction of today's cash. Curvature is an explicit normative choice. |
| [Transfer test](transfers.py) | [Compensation](results/transfers.csv) | Each row reports break-even demand elasticities and slack at 1.5, under fixed total sales, frozen post-adoption output or balanced foreign demand. |
| [Exposure and payment tests](reach.py) | [Bin constraints](results/exposure.csv), [national cases](results/geography.csv), [US amounts](results/payments.csv) | `pp` is percentage points of the named base. `of_exposed_pct` divides by the stipulated exposure rate. A blank zero-radius means aggregate ownership cannot cover all the exposed. |
| [Cross-checks](verify.py) | Terminal diagnostics | Direct primal and dual checks, support enumeration, household recomputation, bounded-power comparisons and independent segment filling. |

Numerical files support the proofs and examples. They neither validate a forecast nor establish that affected workers have the stock, pension rights or exposure assumed in any scenario.
