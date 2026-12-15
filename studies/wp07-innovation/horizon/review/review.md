# WP07-H · Independent calculation and objections

15 December 2026 UTC. Internal Codex review, GPT-6. The [scope](scope.md) records prior exposure. I used two design files, the fitted profiles and January aggregates, then froze the [first program](blind.py) and [output](blind.txt) before seeing the target programs or their results. [Hashes](FIRST.sha256) record that sequence internally. The checks on raw files, the later twelve-system roster and the shared slope came afterward. This was a separate computation using common inputs, with no independent human extraction or external timestamp.

## Findings

Calendar day counts, pairwise least squares and inversion at log odds zero and log four give March doubling times of **212.302 days at 50% and 212.070 at 80%**. The latter passes the one-day tolerance around 213 by only 0.070 day. Keeping the eleven systems in L0 gives 216.166 and 226.149. Adding o3 and using the older penalty gives 207.475 and 205.996. Only the first matches the respective revised targets within one day. Adding o3 to training would contaminate the original forecasts.

|Six later systems, mean absolute error in doublings|50%|80%|
|---|---:|---:|
|Historical least-squares line|0.8834|1.0985|
|Persistence|1.1707|0.9732|
|Published rate anchored to last observation|0.3428|0.2647|

**The first two forecasts can exchange places without learning anything about the size of later outcomes.** Write $t=\log[p/(1-p)]/\log 4$. Each fitted log horizon is affine in $t$. The historical line with an intercept, persistence and both signed errors inherit this property. On the six releases, every error for those two forecasts is positive at both endpoints, hence throughout 50%–80%. The observations therefore cancel when subtracting the two mean absolute errors. The advantage of the historical line over persistence equals their predicted log difference at the mean release date, 175.5 days after the last training observation. It interpolates from +0.28726 to −0.12534, reaching zero at **72.4154%**. This argument requires the observed inequalities.

With all 15 releases, take the endpoints and every zero of an individual error. These split the interval into pieces on which the loss difference is affine in $t$. There is one interior knot. The advantage ranges from −0.07771 to +0.08900 and changes sign at 71.0345%. Neither cohort reaches a half-doubling advantage anywhere in the interval. This reviewer extension concerns the historical line. The anchored rate uses a different intercept and has different errors. Its apparent advantage depends on the selected systems, penalty convention and developer weights.

## The January comparison

At the common later penalty, 32 aliases have unchanged success shares and horizons. The exception, Claude Opus 4.5, gains 0.33636 percentage points of weighted success. Its 50% horizon falls 3.86%, its 80% horizon rises 15.04% and the fitted curves cross at 161.845 minutes and 57.5432%. The taskwise check supports a measurement reversal. The 396 changed run identifiers indicate replacements. The five additional successes cannot be called corrections to identical runs. Fixing the slope would force a common percentage change by construction.

## Checks and remaining limits

The [comparison program](verify.py) reproduced the frozen text and passed 972 scalar comparisons with the distributed calculations, some repeated. The largest discrepancy was below 0.00000003. The [optional raw audit](raw.py) independently checked the four pinned JSONL blobs, 123,078 machine records counted across vintages, 33 weighted shares per vintage for January and March, and 100 archived coefficient pairs including January at the later penalty. A first wrapper used the wrong directory for the input manifest. Correcting that path allowed the raw audit to run.

At the serialized coefficients let $H$ be the Hessian and $g$ the gradient. Within distance $r=10^{-8}$ the Hessian dominates $e^{-rK}H$ with $K=\max_j(1+|x_j|)$, since the log derivative of logistic curvature has magnitude at most one. A lower curvature bound is thus $m=e^{-rK}\det(H)/\operatorname{tr}(H)$. When $\|g\|<mr$, the outward derivative is positive on the sphere, and convexity puts the optimum within $\|g\|/m$. The largest such bound was $8.424\times 10^{-10}$ using 36-digit decimal arithmetic. This numerical check uses no interval rounding. It does not assess the empirical validity of the chosen weights.

The first-stage audit covers the archive curves. It does not reconstruct the raw auxiliary fits, reassess every external paper or establish release independence. Economically, the missed-failure term can have either sign. The nonnegative feedback bound requires some positive observed use. Without it there is no finite upper bound. A design that follows validated outputs through reuse must retain projects producing no usable advance and account for spillovers.

## Replay

From the chapter directory run `python3 -B review/verify.py`. Add `--inputs DIR` for a local copy of the four pinned JSONL files listed in the chapter's input manifest. Both commands are read-only and require no network access. An optional first positional argument identifies a separate chapter directory.
