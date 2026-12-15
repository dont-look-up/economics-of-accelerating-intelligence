# WP06-B · Design chronology and executed checks

15 December 2026 UTC. All freezes are local working records. They allow comparison with retained choices and files. They supply neither an external timestamp nor public preregistration. The first tests knew the source structures, selected headline values and relevant economic history. The reviewer was internal to this AI-assisted project. The source of any quantitative assertion and the distinction between evidence, arithmetic and modelling are indexed in [claims.tsv](claims.tsv).

## Decisions in sequence

The project began with a design message specifying separate observed and supervisory benchmarks, a domestic and foreign balance sheet, local theory, policy regimes and explicit international challenges. The records below preserve the actual specifications. Uppercase files ending in `.sha256` cover these statements and frozen inputs, independently of the final package manifest. The 19 files are checked by `core.validate` during every run.

| Phase | Retained record | What was already known |
|---|---|---|
| Primary US | [Benchmark](benchmark-design.md), BENCHMARK, US | Headlines, example disclosures, source shapes and revision notices. First common lagged target turned out to be 1991Q2. No interpolation of the missing opening quarter. |
| Independent request | [Input guide](review-inputs.md), REVIEW | Raw US extracts and source locators were sent without main results. A correction to a single repeated name was disclosed before the first run. Its earlier hash is reproducible. |
| Post-US and reference | [Diagnostics](post-benchmark.md), POST, KING | Original US discrepancies and the published King result. Additional earnings, exposure, denominator and panel calculations are exploratory. |
| Dynamic exercise | [Model](model-design.md), MODEL and [algebra](derivations.md), DERIVATIONS | Main US and static checks. Shock sizes are synthetic. Initial derivatives and the no-pressure benchmark guided the parameter choices. |
| Cross-country | [International](external-design.md), EXTERNAL, [Brazil and Korea](transport-design.md), TRANSPORT, OVERSEAS | Source levels were read first. Numerical translations test the limits of interpretation, without a new holdout claim. |
| Main extensions | [Additional checks](extensions-design.md), EXTENSIONS | Named scenarios, 512-corner results, foreign calculations and reviewer challenges including a 1.35 price example. Covers all 29 stops, additional group and financing rules and the long response. |
| Infinite-time test | [Certificate](certificate-design.md), CERTIFICATE | The long floating iteration, a failed accounting tolerance, divergent clocks and the proposed analytical tail bound. |
| Cross-issuer test | [Crossover](crossover-design.md), CROSSOVER, COMPANION | Both earlier papers' results. A limited comparison of the definitions was commissioned after the main bank exercise. |
| Rollover | [Placement](placement-note.md), PLACEMENT | The opposing rankings at zero and full renewal in the example were known. The subsequent examination enumerates interior crossings and retains infeasible schedules. |
| Loan supply | [Underwriting](lending-design.md), LENDING | Mortgage results, pass-through objections and the published payment-cut contrast. Added a refusal channel and a distinct hazard challenge. |
| Later empirical test | [Labour and prices](macro-design.md), MACRO, AGENCIES | Original US outcomes and models, source availability and some market history. Predetermined comparisons for the additional rolling regressions only. |
| Denomination | [FX](currency-design.md), CURRENCY | Main common-currency accounting and Hungarian conversion figures. The one-step calculation is additional. |

The analytical principal and replacement checks on p. 51 take up an explicit question from the extension design after the other results were known. They were added at the final design audit. The first proposed scheduled repayment of .005 per step left negative consumption at baseline. Under the fixed-interest inputs it gives −.05 in annual worker spending at zero sales. The test preserves this as an infeasible case and checks the exact identities at .001 and .004 instead. The associated resource ceiling is now stated in the text.

## Independent first passes

1. The second US implementation saw the benchmark, input guide, hashes and the four input tables. Its [first note](review/first-note.md) and [manifest](review/FIRST.sha256) precede access to the main outputs. It sealed 4,845 rows in 16 tables and ten tests at 04:26:42 UTC. A separate source retrieval after this calculation compared 5,424 numerical or absent positions with the four original Board inputs. All agreed, including 41 blanks. The original files were visible for this source check.
2. The second model implementation started from the dynamic specification after the US work. Its [plan](review/dynamics/plan.md) is dated 04:32:39 UTC and [manifest](review/dynamics/MODEL-FIRST.sha256) 04:36:29 UTC. It retained 1,652 rows and nine tests before seeing the main dynamic outputs. The calculation includes the 1.35 survival counterexample. The initial independent [derivation](review/dynamics/derivation.md) gives square-root order at equality. The leading constant and horizon bound in [the later review](review/dynamics/review.md) are explicitly post-disclosure.
3. The original bank error calculation gave a conservative denominator bound. The other implementation preserved the same opening denominator and reported tighter values. We then added the exact piecewise programme in `diagnostics.sharp`. The weaker bounds remain. Strict individual incompatibilities were unchanged. Further post-disclosure checks include the common four-lag support, omitted banks, monthly stock and cumulative comparisons, isolated contract variants, pulse cutoff and alternative calendars.
4. Reconciliation spans 35,333 US and 41,201 dynamic checks, mixing identities, exact entries, bounds and numerical values. The largest corresponding discrepancies in the [US](review/comparison.csv) and [model](review/dynamics/comparison.csv) tables are about 5.01 × 10⁻¹¹ and 9.50 × 10⁻¹¹. The latter includes the sum of two separately rounded durable stocks. These totals should not be read as independent observations. The full [US report](review/review.md) and [model report](review/dynamics/review.md) define the coverage and differences in convention. No reviewer verification of the King, foreign, agency-macro, integer-certificate, later financing, project-credit, currency or p. 51 analyses is claimed.

## Numerical and data controls

* The primary implementation compares reported decimals as fractions and solves the minimum maximum errors through exact bound intersections. A separate check examines 160 deterministic random line sets at all pairwise intersections and endpoints. The bank programme considers numerator sign changes before selecting the favourable opening denominator. No sampling uncertainty follows from display bounds.
* Original dynamic regressions use column scaling, pivot checks and score equations. The historical reviewer used rational normal equations. For the added macro comparison, a separate modified Gram–Schmidt implementation re-merges the sources and checks 234 paired expanding predictions and the pooled MAE change. A second direct read of BLS and FHFA covered all 588 positions, with no difference. The two versions share the same underlying observations.
* The bank ledger checks goods demand, each side of the mortgage sale, capital before and after payouts, deposit stocks and flows, sovereign financing, valuation, total wealth and foreign cash and claims each step. The default tolerance is 10⁻¹⁰. Central differences for the derivative use coupon perturbations of 10⁻⁶ and tolerance 5 × 10⁻⁹. A signed ratio derivative before payouts has a different meaning from the clipped gap after payouts.
* An attempt to run the full owner accounts for 500 years accumulated a residual just over 10⁻¹⁰ at month 3,170.5. It was rejected. The closed local gap and survival recurrence uses no growing imbalance in owner deposits. A full ledger check runs to 120 years or failure. For failed trajectories it requires the same event and date and a 10⁻⁷ share tolerance. Since a successful finite path alone cannot guarantee survival, a separate integer enclosure proves all six outcomes through failure or a contracting tail. It uses 72 fractional decimal places and a positive-series remainder. These results are separate from the approximate equality runs, whose truncation criterion is 10⁻⁵ of the leading term.
* All 512 paired corner decisions at each of two clocks remain in the files. Status is part of the result. For differences of quantities our sign threshold is 10⁻¹⁰. The placement envelope uses 10⁻¹³ for nearly parallel lines or tiny pieces and 10⁻¹² for duplicate boundaries. The clock, holder and funding calculations preserve cash failures separately from formal issue demands.
* The cross-study input matches the earlier project's frozen values to a maximum of 4.98 × 10⁻¹² over 3,520 positions. Both reported F maturity/price combinations are recovered. At an initially binding project floor, no initial project loan is possible. Exact control cases cover self-financing, identical groups, zero foreign claims, unchanged coupons, unchanged currency and stationary books. UK, French, Korean and Brazilian checks include corner, support and constructive bounds.

## Publication checks

The main suite in [checks.py](checks.py) contains 27 tests and the secondary macro prediction check. Default replay compares recomputed UTF-8 outputs with all 92 result tables and 36 display files before invoking the preserved review scripts. It also checks the package inventory hashes before and after computation. Run without Python optimisation. The original environment used Python 3.14.1 and pdfTeX 1.40.24 from TeX Live 2022. The main calculations, tests and generated files also matched under Python 3.10.8 and 3.11.14.

Two LaTeX passes use the shared series preamble. The 56 pages have no reported overfull boxes, unresolved references, missing glyphs or package warnings. Every generated display file is used. The 46 distinct external PDF links were compared with the source strings, including percent escapes and the tilde. This checks their encoding, not future site availability. Visual review covered all pages in contact sheets and individual plots and text pages at larger scale. Spacing in the three-panel plot was widened and the unsupported quarter in the credit chart is an explicit line break.


## Identification and chapter-level acceptance

The causal ordering below identifies mechanisms a study would have to distinguish. Arrows through time allow feedback without making a future state an explanatory input for an earlier observation. Credit conditions and adoption can respond to a common initial demand shock. Sample selection and the question under study are separate.

```mermaid
flowchart TD
  A[Prior demand and financing conditions] --> B[Adoption at the firm]
  A --> C[Borrower income and hours]
  D[Earlier contract and household liquidity] --> E[Payment strain]
  B --> C
  C --> E
  D --> F[Refinance or remain observed]
  E --> F
  E --> G[Exit and creditor loss]
  H[Local collateral and other borrowers] --> G
  G --> I[Closing capital and next credit terms]
  I --> J[Later spending and investment]
  J --> K[Later wages and collateral]
  K --> L[Next period payment strain]
```

Conditioning on households who retain their original loan selects on outcomes. Controlling for realised payments, investment or a local price after adoption can remove the proposed mechanism. Anticipation can shift employment or refinancing before the adoption date. Matched resets could help estimate a payment response under cohort comparability and nonmanipulation. Estimating the effect of AI would additionally require independent variation in adoption, an account of neighbouring job and credit spillovers and dated earnings linked to borrower outcomes.

| Requirement | State | Evidence or unresolved item |
|---|---|---|
| Standalone English text, German interpretation, numerical and analytical supplements | Passed | [Manuscript](paper.pdf), [German](DE.md), [inventory](inventory.tsv), first design and derivations, generated tables, original and reviewer implementations |
| Empirical benchmarks and holdback | Passed | Historical 2020 onward separation and 2025–26 publication transfer with original and alternative supports. The benchmark and later macro exercise are retrospective and distinct. |
| Sampling precision or power for an AI treatment | Blocked | No individual treatment, linked panel or design-based assignment. We make no significance claim. Rounding feasibility and exhaustive conditional corners need no sample-size calculation. The .10 and .25 point flags are visibility scales, with no multiplicity-controlled test. |
| Conversion of one arrears stock to losses and of loan losses to capital | Failed | The exact implications fail even under favourable reporting uncertainty. Rejections are retained rather than used to tune the transition model. |
| Cash-flow consistency, off-by-one lag and counterexamples | Passed | Every substep, 27 main tests, 19 separate tests, bound witnesses and second calculation on common cases |
| Sustained long-run stability for the entire economy | Open | Local results concern a specific mortgage pool. The foreign claim can violate domestic liquidity. No general stationary extension is presumed. |
| International transport | Open | Direct holder and currency postings plus country-specific diagnostics. Global population, GDP and credit weights, several countries, informal loans and cross-border lender data remain absent. No world mean reported. |
| Literature completeness, external replication and publication | Open | [Register](sources.md) records search limits, versions and source interests. Checks are internal and share model definitions. Named human authorship, journal review and independent external clearance remain unestablished. |

