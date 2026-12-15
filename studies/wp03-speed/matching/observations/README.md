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
