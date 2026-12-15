# P2–P4 · Separate mathematical and numerical check

Read the [review and suggested response](review.md) and [proofs](proofs.md). I recorded [criteria](preread.md) before viewing target outputs or code. The [first snapshot](STAGE1.sha256) covers the preliminary P2 search, P3 verification and a conservative common-calendar bound derived independently before reading the bridge plan. The [second snapshot](STAGE2.sha256) covers the sharpened bound, P2 and P4A certificates after reading that plan and before reading the target solvers. These are internal hashes without external timestamps. [Target fingerprints](target-fingerprints.txt) identify the versions compared. The later δ interpolation was designed after seeing the target results.

## Offline replay

With Python 3.10 or newer and assertions enabled, run from this directory.

~~~sh
python3 -B verify.py
~~~

The verifier finds the posting study above this directory. Alternatively pass the absolute path of the posting study as its single argument. It requires the data, delays, cohorts and bridge subdirectories. No network, external packages or imports from the target solver. The reviewer reads the six country extracts and the category map with [input hashes](inputs.sha256). It then compares archived numerical outputs, including target rational witnesses, signs and bracket containment. Replay was tested with Python 3.14.1. The display layer uses elementary functions from the host library. A last-place display difference on another system may require comparing underlying rational columns. All solver decisions and equality tests that determine critical boundaries use rational numbers.

## Archive map

|Code|Record|Purpose|
|---|---|---|
|[monthly.py](monthly.py)|[Input fingerprints](inputs.sha256)|79 months from April 2020 to October 2026 for each of two occupations in six markets.|
|[trial.py](trial.py)|[Preliminary screen](trial.txt)|Pure lag candidates and diagnostic failures of a one-step tangent or derivative test. These provisional scores can miss interior solutions.|
|[timing.py](timing.py) and [bernstein.py](bernstein.py)|[Certified P2 results](timing.csv)|Directional elimination, coefficient ratio bounds and subdivision. Country order is AU CA DE FR GB US. Retained lags are shared / residual software / residual installation, with zero placeholders for inactive factors.|
|[cohort.py](cohort.py)|[P3 results](cohort.csv)|Conserved assignments and first feasible q. Shared upper log here is a preliminary eligible-cohort bound. The next file sharpens it.|
|[common.py](common.py)|[Uniform bounds](common.csv)|Outer bounds for all q using mandatory cohorts, optional prefixes and separate stationary extremes. Each row includes the exact upper product before taking a sixth root.|
|[water_pre.py](water_pre.py)|[First edge diagnostics](water_pre.txt)|Water filling and stationary lag elimination. Nonempty lists identify edges still requiring certification.|
|[bridge.py](bridge.py)|[P4A verification](bridge.csv)|Allocation reconstruction, active intervals and rational bounds on the monthly objective.|
|[variation.py](variation.py)|[New q-specific δ frontiers](variation.csv)|Finite-lag and prefix search over 110 conditions. [Optional manuscript insert](variation.tex) uses the series preamble.|
|[stress.py](stress.py)|[Additional witnesses](stress.txt)|Exhaustive small cases, δ endpoint assignments, open-limit examples and omission checks.|
|[compare.py](compare.py)|[Archive comparison](comparison.txt)|5,067 target rows in 17 files. Checks substantive numerical fields and policies. Node counts and text labels unrelated to identification are not independently reproduced.|

P2 and P4A report logs over 18 market-month combinations. Side +1 maximizes the original product. Side −1 maximizes its reciprocal, with signs restored in displayed logs. The final directed product columns retain the direction before that sign conversion. P3, P4B and the new extension aggregate windows first and report logs over six markets. Missing thresholds marked none or impossible do not admit equality. A zero bracket marked already admits equality at zero. An infimum_only record has no smallest admissible δ, since all positive values suffice while zero fails.

The preliminary numerical attempts are retained to distinguish failed shortcuts from final certificates. Some single tangents were loose and some derivative tests retained multiple lags. A vertex-only search would miss the full-separation, six-lag main lower endpoint, among others. In that case the search score moved from approximately −0.555374 to −0.555799 after allowing mixtures. The unresolved edges and triangles were certified by polynomial bounds without relaxing tolerances. No unresolved numerical endpoint was recoded as a substantive finding.

In preparing these files a single trailing blank line was removed from each of trial.py and water_pre.py. Stage hashes refer to the original bytes and are checked after reinstating that line in memory. SHA256SUMS checks the distributed copies directly.
