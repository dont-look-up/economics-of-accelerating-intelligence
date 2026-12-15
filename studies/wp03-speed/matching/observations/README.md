# WP03-L · Evidence on the shape of hiring

Part of [the matching study](../design.md). The [design](design.md), [sources](sources.md) and [post-result checks](extension.md) distinguish ex post shape tests from historical predictions. Read the paired dates before interpreting a change in the vacancy ratio. The core reconstruction uses published US Bureau of Labor Statistics estimates. The results do not identify the effect of a change in AI adoption.

## First reconstruction

From this directory, with assertions enabled, run

~~~sh
shasum -a 256 -c INPUTS.sha256
shasum -a 256 -c FIRST.sha256
python3 -B pressure.py ../build/observations
~~~

Compare the generated files with [the frozen tables](results/). The reconstruction does not use data from after a given training cutoff to select a structural parameter. The research team knew the underlying transition series and its history when posing the question. Missing months are excluded explicitly. These are revised vintages. No real-time forecasting exercise or independent human review is implied.

On the 308 paired months the [uniform distance](results/shape.csv) to the best nondecreasing law is 9.609 percentage points. The [contacts](results/certificates.csv) identify observations giving lower bounds. On the 222 common score dates after 2007 a hard limit misses by 3.194 points on average in absolute terms and a trailing pool by 1.242. A different loss function or information set need not give the same ranking. The [comparison](results/score.csv) and [unscored dates](results/unscored.csv) retain all failures. Pressure here is an employer stock divided by a household survey total. A closing stock omits opportunities opening and filling within the same month.

## Why the largest discrepancy matters

The [post-result checks](extension.md) test the two leading objections, dependence on a few months and unequal updating of the competing rules. At a two-point tolerance, the strongest possible increasing fit still requires setting aside [55 of the 284 non-pandemic dates](robustness/pruning.csv). A hard cap requires setting aside 115. No date is declared unreliable on this basis. A [balanced check](robustness/balanced.csv) asks how much of every period can be retained under a single law. The [annual deletions](robustness/whole_years.csv) keep whole calendar years together.

In [the adaptive test](robustness/updates.csv) each shape can update its level from the same recent history. One extra month, March 2026, is lost because the three transition histories used for this test also need the associated vacancy ratios. Scoring 221 months after 2007 gives absolute errors of 1.247 points for the trailing mean, 1.394 for the updated harmonic shape and 1.665 for an updated hard cap. The harmonic competitor does better than the trailing pool in January 2022 through September 2025. The vacancy ratio alone cannot determine which job seekers obtained the matches.

~~~sh
python3 -B tests.py
python3 -B removal.py ../build/checks
python3 -B adaptive.py ../build/checks
python3 -B seal.py ../build/checks
shasum -a 256 -c ROBUST.sha256
~~~

The [smooth certificates](robustness/smooth_proof.csv) use exact rational inequalities and two or three supporting dates. At q=64 the first contact-only certificate search for the two-month lag, 2001–07, failed. The two approximate optimizer contacts by themselves were insufficient. Adding December 2003 to May 2001 and September 2005 verifies the lower bound. The original estimates and files were left unchanged. Treat contact_dates as a numerical trace. Use ruling_dates for proof.
