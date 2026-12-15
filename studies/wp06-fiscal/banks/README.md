# When mortgages transmit a wage shock

WP06-B · Research draft 0.2 · 15 December 2026

[English working paper](paper.pdf) · [Deutsche Zusammenfassung](DE.md) · [LaTeX](paper.tex) · [Claims](claims.tsv) · [Sources](sources.md) · [Data guide](dictionary.md) · [Checks](checks.md) · [Response](response.md)

Two transitions can produce the same cumulative technological change yet differ in how many households lose their homes and when a government needs buyers for its bonds. This study follows mortgages, spending, loans to investment projects, bank capital and owner and treasury cash. It examines what can be learnt from realised US loan outcomes and three annual supervisory exercises, and what changes under different contracts and international definitions.

In one deliberately fragile case a one-year instead of five-year transition costs workers an extra 1.55 percent of initial annual wages in cumulative real spending. Fixing the coupon reverses the small ranking while leaving higher principal losses. A separate mathematical example shows that an initially amplifying shortfall can end in a bank with very few mortgages and positive capital indefinitely. A two-issuer comparison with [WP06-F](../balances/README.md) shows how rollover and the cash of replacement buyers can reverse the tighter calendar. None of these scenarios estimates job losses caused by AI or the probability of a financial crisis.

## Read by question

| Question | Pages | Supporting material |
|---|---:|---|
| Which transactions and counterparties carry the shock? | 4–10 | [Model design](model-design.md), [ledger](ledger.py) |
| Does a growing capital shortfall imply failure? | 11–16, 51 | [Derivations](derivations.md), [indefinite-horizon check](results/proof.csv) |
| What changes with price relief, fiscal limits, the mortgage contract or borrower sorting? | 17–29 | [Four cases](results/main.csv), [stopped comparisons](results/stops.csv), [bounds](results/censor.csv) |
| Can two public programmes find buyers on the same dates? | 30–33 | [Interface](crossover-design.md), [capacity switches](results/switch_points.csv) |
| How useful are arrears, labour and collateral data? | 34–39 | [Original test](benchmark-design.md), [added predictors](macro-design.md) |
| How much capital depletion can a loan-loss measure explain? | 40–45 | [Bank constraints](results/bank_fit.csv), [minimum errors](results/exact_fit.csv) |
| What survives translation to other financial systems? | 29, 46–50, 52 | [Country tests](external-design.md), [additional bounds](transport-design.md) |

## Reproduce offline

From `studies/wp06-fiscal/banks/` use Python 3.10 or newer with the standard library and assertions enabled. The replay reads the package manifest, checks input digests, recomputes the 92 CSV tables and 36 typesetting inputs, runs the 27 primary tests and a separate regression check, then replays both internal review passes, the source fingerprints and the comparisons. The default command leaves the archived files unchanged.

```sh
python3 -B replicate.py
sh build-paper.sh
```

The second command only rebuilds the manuscript, using two pdfLaTeX passes, the checked-in display inputs and [the series preamble](../../../publications/v02/preamble.tex). TeX Live 2022 with the series fonts was used for the archived PDF. Output goes to `build/paper.pdf`. No agency connection, spreadsheet software, original PDF downloads or access to another study is needed for the numerical replay.

Optional narrower checks take the following forms.

```sh
python3 -B replicate.py --main-only
python3 -B review/verify.py --without-results
python3 -B review/verify.py
shasum -a 256 -c SHA256SUMS
```

The standalone [review](review/review.md) and [model review](review/dynamics/review.md) are internal AI checks. They preserve their own initial implementations and subsequent comparisons. They do not establish independent human review or validate the calibration of any scenario. The [chronology](checks.md) records additions after disclosure and a failed long-horizon accounting attempt.

The nine compact inputs live in [data](data/), dated analytical outputs in [results](results/), and generated tables and graph data in [tables](tables/). [Inventory](inventory.tsv) lists every input and calculated header. To regenerate snapshots in an experimental copy use `python3 -B replicate.py --write --main-only`. This replaces outputs in that copy and does not update any seals. The ordinary verifier will flag changes to the archived package. Assignment choices, support conventions and numbers of repeated rows must be retained when interpreting results.

