# WP03-C · H1 — How stable are US job-finding rates?

[English supplement](paper.tex) · [German capsule](summary_de.md) · [Frozen protocol](protocol.md) · [Audit and source register](audit.md) · [Claim map](claims.csv)

**Retrospective forecast comparison, 14 December 2026.** Holding US unemployment-to-employment rates at their 1995–2007 pooled value yields 4.656 percentage points of one-month mean absolute error over 213 origins. The trailing three-month model yields 1.242. For the restricted 12-month wait implied by aggregate transition rates, errors are 0.600 and 0.152 months over 203 origins. The rich ridge model clears none of the four pre-specified improvement hurdles against the two rolling pools. The fixed model is sometimes more accurate, especially for duration windows wholly inside 2020–21.

The protocol and primary scoring program were frozen internally before this evaluator read evaluation outcomes. The [public mirror](https://github.com/dont-look-up/economics-of-accelerating-intelligence/tree/62600a7fa39bc781ecced4d8d5961cfa84957d0d/studies/wp03-speed/holdout) is separate from the recorded local freeze. The parent study had already used this time series. We compare historical projections on the December 2026 vintage including revisions. No worker panel, real-time release archive or causal AI effect is claimed.

## Offline reproduction

From this directory run with CPython 3.14.1 and the standard library. Both source files are reused from the sibling [calendar data folder](../calendar/data/manifest.csv). The reproduction command checks the two input hashes and two frozen hashes, runs in a temporary directory, independently verifies each forecast, and compares all eight machine outputs and three manuscript inputs byte for byte. It does not change the archived data. No internet, random seed or paid service is used.

    shasum -a 256 -c SHA256SUMS
    python3 -B replicate.py

Linux users can use `sha256sum -c SHA256SUMS`. To point to an existing local copy supply `--data /absolute/path/to/flows.csv` to replicate.py, holdout.py or verify.py. The matching manifest.csv must be in the same folder. To run the individual steps below, note that scoring and rendering intentionally regenerate the archived results and manuscript inputs. The check action reads only through December 2007, then uses synthetic future rows for its tests.

    python3 -B verify.py --lock-only
    python3 -B holdout.py check
    python3 -B holdout.py score
    python3 -B verify.py
    python3 -B render.py
    sh build-paper.sh

The final step requires TeX Live 2022 or newer with the series packages and preamble in `../../../publications/v02/preamble.tex`. Set `H1_PREAMBLE_DIR` to a different local directory containing the same preamble for a standalone copy. The script reformats the numerical tables and plot, then runs pdfLaTeX twice to produce `build/paper.pdf`. Only the source and numerical files are covered by the local SHA256SUMS. The PDF is build output.

## Numerical archive

The two largest tables use lossless XZ compression in this edition. Python's standard library reads them directly in the verification and replay commands. To view plain CSVs run the frozen script with a separate output directory, for example `python3 -B holdout.py score --out build/plain`. The replay compares the decompressed bytes. Packaging has no effect on the frozen model or scores.

The [protocol](protocol.md) specifies candidate models, windows and definitions. E, U, N indicate employment, unemployment and nonparticipation. Two-letter pairs show prior status first. Transition and survival rates use percent, their errors use percentage points, and durations use months per initial arrival. Error is forecast minus target. The duration target is derived from observed population transition matrices under a first-order Markov assumption. The annual window counts entry plus eleven subsequent observations.

|Output|Interpretation|
|---|---|
|[monthly.csv.xz](results/monthly.csv.xz)|One-step predictions for all nine cells, 213 dates and eight forecasts. The scalar target is U to E. Clips are bounded log-odds coordinates, inherited from ridge for the blend.|
|[durations.csv.xz](results/durations.csv.xz)|6,064 forecasts across 6, 12, 24 and 60 status observations. Duration adds U and N time before the first job. Final survival conditions on no first job through the last observation. Signed row contributions average the two orders of row replacement.|
|[scores.csv](results/scores.csv)|Window summaries including complete span, common dates, starting period, full containment and exclusion of two crisis periods. Blank statistics when n is zero or the statistic is inapplicable.|
|[contrasts.csv](results/contrasts.csv)|Paired reductions in absolute loss. Positive favors the candidate. Win shares and correlations are descriptive. One-month advantages are in percentage points.|
|[robustness.csv](results/robustness.csv)|Every phase and every calendar-block deletion. Target intersections define exclusions. Each later origin retains its actual training history.|
|[decision.csv](results/decision.csv)|Four stability comparisons and four ridge comparisons. Both rolling pools meet both thresholds against the fixed model. Ridge meets neither threshold against either pool.|
|[co_movement.csv](results/co_movement.csv)|Correlations with U to E, in levels and changes computed within periods. Shared denominators constrain some correlations.|
|[examples.csv](results/examples.csv)|Pre-specified dates and final feasible origin. Rows with complete equal to zero require follow-up beyond the score cutoff.|

Scores are serialized to ten decimal places. The phase rows partition forecast origins by residue in chronological order. For D12, origins eleven months apart share no future transition, although they still share training observations. Counts vary by horizon and overlapping forecasts are dependent. No confidence interval is inferred from the phase or deletion ranges.

This supplement tests out-of-time transport of the aggregate-rate assumption. Its data and descriptive comparisons overlap earlier WP03-C analyses. Count it once when discussing US transition evidence.

To rebuild the PDF after numerical verification run `sh build-paper.sh`. On 15 December 2026 a clean compilation revealed that the first rendering script expected an uncompressed duration table. It now reads the archived XZ data directly, and still accepts plain CSV outputs from a full isolated recomputation. No scores, chart data, protocol or manuscript bytes were changed by this packaging correction.
