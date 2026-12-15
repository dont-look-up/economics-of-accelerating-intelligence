# WP04-P · Who can spend a supplier gain?

**Retirement assets in Chile and Japan when earnings fall** · Research draft 0.2 · 15 December 2026

[English paper](paper.pdf) · [Deutsch](DE.md) · [Claim register](claims.csv) · [Source guide](sources.md) · [Challenges and responses](response.md)

A worker loses a job while a foreign supplier's share price rises. How much can the worker's household spend from its pension in the next six months? The answer requires both an investment position and a rule turning it into money the household can use. This chapter traces the position, tests the rules and identifies which links remain missing.

## Findings and limits

- **Chile.** At seven quarter ends from December 2024 to June 2026, NVIDIA common stock inside three US funds accounted for an estimated USD 580–971 million at net asset value. That single [indirect component](results/exposure.csv) was 6.24–21.56 times the entire direct foreign shares and depositary receipts line. Even so, an isolated 10% rise or fall in its price changes total pension assets by only 2.90–4.37 basis points at those dates, holding other prices, exchange rates and units fixed.
- **Which portfolios?** Six managers reported programmed retirement accruals in all five fund types. We retain the seventh manager's portfolio capacity and leave its missing accruals unknown. Some September 2025 notes identify dividend claims one day before the balance sheet date. If all the inferred shares at four managers remained in the portfolios, the [share of measured exposure in types C to E](results/entitlement_overlap.csv) is 18.16–75.29% under the benchmark assumptions. Without a retention floor the same margins admit 0–100%. Weighting portfolios by reported withdrawals permits exposure above or below the system average even with full retention. No recipient records are observed.
- **Japan.** The reserve's reported NVIDIA share count fell while the yen mark rose by ¥1.45 trillion between March 2025 and March 2026. The [pension accounts](results/pension_accounts.csv) contradict a simple same-year transfer rule. In FY2024 the National account remitted more to the treasury than its current profit. In FY2025 the Employees account remitted nothing despite a ¥39.39 trillion profit. The public benefit formula has its own adjustment calendar.
- **Cash can arrive late, or move in the opposite direction.** Losing a job alone creates no additional ordinary right to draw the Chilean mandatory old-age balance. For a person already taking programmed payments, the next conversion date matters. Under the distinct, historical first emergency withdrawal, increasing a 350 UF balance by 1% raised the maximum eventual draw from 35 to 35.35 UF and reduced first cash to 17.675 UF if the second payment was outstanding. The [sensitivity calculation](results/finite.csv) tests a maximum schedule. Reported requests cannot all be treated as maxima under the specified valuation and coverage assumptions.

The two arrangements were selected for contrast. No return is attributed to AI. The exercise cannot tell who among the affected workers held the claims, how much they lost or whether their families spent more. A decline in the same underlying security can deepen a household loss or reduce collective reserves.

## How to audit a result

Start with the [38 claims](claims.csv). Each links a page, scope restriction, input, calculation or table to the source IDs in the [99-entry locator](evidence/locators.csv). The [source guide](sources.md) explains the units, row-level links, reporting conflicts, search record, partial access, attribution and rights. The raw reports remain with their publishers. The package stores selected public facts and the study's own calculations. Recomputing the tables does not verify each transcription against the original document.

The [selection record](selection.md) precedes targeted search. The [design](design.md) identifies information visible during access screening. [Original inputs](INPUTS.sha256) and [instructions for reimplementation](blind.md) separate the first calculations from later work. The [dated chronology](response.md) covers the subsequent manager, entitlement, conversion and denominator tests. Those additions pursued specific anomalies after seeing some results. We retain conflicts, unsuccessful restrictions and changes in interpretation.

| Question | Main calculation |
|---|---|
| How much of a common stock do the funds carry? | [Exposure and matching](exposure.py), [feasible allocation](placement.py) |
| Can holdings be assigned to the same portfolios in which withdrawals accrue? | [Joint allocation](joint.py), [smallest occupied share](fragility.py), [dividend restrictions](entitlements.py) |
| Can a security gain be read as a public transfer or household payment? | [Reserve accounts](reserve.py), [timing and conversion](calendar_checks.py) |
| Which cash bounds survive mismatched disclosures? | [Emergency withdrawal and currency tests](requests_uf.py), [denominator tests](denominators.py) |
| How were the results challenged? | [First review](review/review.md), [manager review](review-debits/review.md), [responses](response.md) |

The two reviews used separate programs written by the **same second AI process**. It received shared input tables with initial primary results withheld. Later comparisons and extensions followed disclosure. These are internal checks. Human review of source selection, legal interpretation, class and currency mapping and missing denominators remains open.

## Reproduce offline

Run in this directory with Python 3.10 or newer, assertions enabled. No Python packages, solver, network access or credentials are required.

```sh
python3 -B replicate.py
python3 -B review/compare.py
python3 -B review-debits/compare.py
```

The [primary program](replicate.py) checks the 20 top-level stage manifests, runs small synthetic tests and regenerates 70 tables with 2,734 rows in memory. It compares the CSV bytes and checks [222 printed cells or interval endpoints](editorial.py), source and output coverage, search counts and [file hashes](SHA256SUMS). To recreate the result files in a disposable copy, run `python3 -B replicate.py --write`. This replaces the contents of the study's `results/*.csv` files and checks the saved manifests afterward.

The other two commands rebuild the review tables in temporary space and test 3,328 and 3,171 shared fields respectively. These counts include mechanically related entries. See the review reports for the distinction between pre-comparison calculations and follow-ups. [Primary inputs](data/), [supplementary inputs](extra/) and all numerical outputs are included. The hashes establish file integrity, not an external timestamp.

For the [manuscript source](paper.tex) use pdfLaTeX, TeX Live 2022 or later with the fonts and packages listed in the [series preamble](../../../publications/v02/preamble.tex).

```sh
sh build-paper.sh
```

The script stages a local copy, generates figure data via [plot.py](plot.py), runs three passes and checks the log. The output is `build/paper.pdf`. A standalone chapter copy can use `sh build-paper.sh /path/to/publications/v02`. Font and TeX versions can affect PDF bytes.

Related parts of the series examine [household incomes and ownership](../income/README.md), [supplier claims across borders](../../wp05-trade/supply/README.md) and [settlement and access to relief](../../wp08-policy/institutions/README.md). Each measures a different population and accounting unit.
