# WP03-L · separate static reconstruction

## Findings

A single nondecreasing relation between lagged vacancy tightness and the measured unemployment-to-employment transition cannot fit the paired US observations exactly. In the full 308 months, even the best such relation misses some monthly conditional transition rate by at least **9.609 percentage points**. Removing the pandemic calendar years reduces the conflict with fixed one- and two-point bands, but substantial incompatibilities remain. This is a finite-sample result about measured rates. It is silent on a stable conditional mean with stochastic deviations, and does not by itself identify a shock to labor demand or search technology.

The [source check](sources.md) found agreement with all 622 printed observations in the two newly extracted public JOLTS series. The [static proof](proof.md) derives matching lower certificates and attainable fits. All central calculations use rational numbers. The table shows the smallest possible maximum absolute error, in percentage points of the measured probability.

| Target months | n | Nondecreasing | Also declining f/x | Anchored concavity | Hard saturation |
|---|---:|---:|---:|---:|---:|
| All eligible | 308 | 9.609 | 9.609 | 9.679 | 10.219 |
| 2001-01 to 2007-12 | 84 | 2.471 | 2.471 | 2.924 | 3.707 |
| 2008-01 to 2019-12 | 144 | 2.608 | 2.741 | 3.285 | 5.924 |
| 2020-01 to 2021-12 | 24 | 9.331 | 9.331 | 9.331 | 9.331 |
| 2022-01 to 2025-09 | 45 | 3.001 | 3.208 | 3.246 | 3.651 |
| 2025-12 to 2026-11 | 11 | 2.716 | 2.716 | 2.716 | 2.716 |

The ratio condition means nonincreasing, allowing flat portions. The 311 nominal target months exclude October and November 2025 for missing transitions, plus December for a missing lagged denominator. The last window therefore starts contributing in January 2026. Every window here is refitted separately. Their lengths and tightness ranges differ, affecting the number and severity of possible extreme conflicts.

### Witnesses and sensitivity

- June 2020 has a tightness value near .26834 and a conditional employment transition near .36833. August 2012 has higher tightness near .29537 and a lower transition near .17615. The order restriction requires at least half that probability difference in uniform error. The lower envelope attains it. Requiring f/x to decline adds no further error on this sample.
- The stricter concavity witness uses May and June 2020 around the August 2011 tightness value. The hard cap faces an April 2011 upper constraint together with cap and slope constraints from June and May 2020. Its full-sample optimum pins a near .26614 and allows slopes from approximately 1.17828 to 1.28001. The slope has no finite upper bound at the optimum in the last and pandemic windows. A unique numerical radius need not pin down a unique law.
- A common cap on the matches per vacancy stock is an additional assumption. For instance, f(x)≤x would force an error at least .33741−.19963≈.13778 from May 2020 alone. Vacancies measured once at the end of a month need not count every opening created and filled between survey weeks. A slope exceeding one therefore has no direct interpretation as an impossible probability per opening.
- Removing June 2020 alone reduces the full-sample minimum to 8.885 points in all four classes. This is the best single paired-date deletion. Under hypothetical half-thousand display errors the full-sample order radius remains between 9.605 and 9.613 points, rounded to three decimals. The analogous bounds for the other classes are in `first/radii.csv`. These deterministic bounds exclude survey sampling, adjustment and vintage differences.
- The current core origin count of previously unemployed persons and the preceding core destination count differ in 305 of 308 months, by an average absolute 17.104 thousand persons. Substituting the origin in the tightness denominator on the same 308 dates leaves the order and hard-cap radii unchanged, while changing the concavity radius from 9.67852 to 9.67696 points. This check does not remove the other differences between household and establishment data.

## How pervasive are the violations?

With more than one deletion, retaining the largest possible number of dates and retaining a common minimum fraction in each phase are different objectives. The [coverage proof](coverage/proof.md) gives two independent certificates for the first two classes and an exhaustive grid construction for the hard cap. The first two numeric columns below count the **minimum deletions** under each uniform tolerance. The last column is the **largest simultaneously attainable minimum share** across the four phases outside 2020–21, using one law. Set aside 2020–21 without recomputing earlier lags or reclassifying any other dates.

| Tolerance | Law | Delete from 308 | Delete from 284 | Common minimum share |
|---|---|---:|---:|---:|
| 1 pp | Order | 138 | 119 | 5/11 |
| 1 pp | Order and ratio | 148 | 129 | 5/11 |
| 1 pp | Hard cap | 205 | 183 | 2/7 |
| 2 pp | Order | 69 | 55 | 8/11 |
| 2 pp | Order and ratio | 73 | 59 | 8/11 |
| 2 pp | Hard cap | 131 | 115 | 19/36 |

With a one-point band the order fit maximizing overall non-pandemic coverage retains 165 months in the supplied witness, including only two of the last eleven. A different single order relation attains a 5/11 floor with 40, 82, 29 and five covered dates. The latter covers 156 dates overall. The aggregate-optimal witness need not be unique. The floor is a separate optimization, without an aggregate-optimality requirement. Class ties in the floor do not imply equal overall capacity.

This exercise allows a favorable choice of dates and function after observing the outcomes. The thresholds are sensitivity parameters. They are not confidence bands or estimates of sampling noise. The discarded observations are statistical incompatibilities under a chosen deterministic approximation, without any presumption of bad data or particular structural causes.

## Interpretation under challenge

The outcome compares two survey classifications of people and allows returns from temporary layoff. Establishment hires cover payroll additions by people from several prior labor-force states. Jobs can disappear or be filled without appearing in either endpoint stock. Search outside unemployment, hiring intensity, composition, matching across places and occupations, recalls and latent firm demand can change the empirical relation at a fixed measured x. The early-pandemic witnesses are consistent with an unusual recall environment. Without person-level recall information the witness alone cannot assign a share to that mechanism.

The lagged JOLTS opening stock is observed near month-end, whereas household statuses refer to survey reference weeks. Lagging aligns calendar labels while leaving a mixed interval. The stock is also jointly determined with labor-market conditions. Neither the common lag nor a deterministic optimum makes the numerator exogenous. The static reconstruction has no technology measure, treatment-control assignment, latent efficiency model or independent validation period. It cannot attribute any residual to accelerating intelligence or estimate an effect of automation on reemployment. Smoothness without a derivative bound also does little to constrain the attainable approximation on a finite support, as the proof shows.

## Chronology and replay

The first dated calculation was based solely on the two US input extracts, the household metadata and the input digest, with independent source retrievals. No other matching implementation or results were available to this reviewer. The first-pass seal at 04:54:49 UTC on 15 December 2026 is `FIRST.sha256` with digest `5c2dd324f35d5223cc6c31fc118f43bdd399e82d253bf4b00f4a9a59f138836c`. Before running study data one synthetic test expected the wrong upper cap. The final third synthetic observation bounds it at 19/30. I corrected that expectation without changing the optimizer. All 13 tests then passed. The first pass includes seven tables with 1,117 rows.

The coverage extension was commissioned after these static results, still without another implementation's outputs. Its `coverage/FIRST.sha256` digest is `d9dc79ff20a9a01257bb06c8b122995c789884fcbb8592a2fd4566bb11a3fca2` at 05:08:42 UTC. `coverage/challenge-plan.md` records the subsequent independent certificate using just the first and last phases. The timestamps and digests preserve project chronology. This is an internal calculation under the same study brief, without external peer review or institutional validation.

From the matching chapter directory, with Python 3.10 or later and assertions enabled, run

```sh
python3 -B observations/review/verify.py
python3 -B observations/review/verify.py --frontier
```

The default offline command checks the complete review archive, recomputes the primary static fits and verifies all aggregate and phase optima from explicit witnesses, conflict chain covers, 1,034 last-phase subsets and full cap enumeration. The second command additionally repeats the longer Pareto-frontier calculation. To rerun the original unoptimized coverage computation separately use `python3 -B observations/review/coverage/replay.py`. The first-pass component programs `record.py` and `reconstruct.py` take `--chapter PATH` when invoked directly. The wrapper supplies their paths automatically and accepts the same override. No study programs are imported or executed.
