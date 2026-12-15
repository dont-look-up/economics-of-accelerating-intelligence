# WP03 calendar · Independent history and missing-month review

15 December 2026 UTC. Internal Codex review, GPT-6. [Scope and prior exposure](scope.md) identify the seven shared inputs. The [first-pass hashes](FIRST.sha256) precede access to the target results. This review checks the numerical implications of those inputs. It cannot validate the underlying survey extraction, identify a causal effect or establish that the chosen history parameter represents displaced workers.

## C4

I propagated five states, separating U and N by whether the previous status was E. The conditional rows recover the original monthly rows and the synthetic population law. For first-job waits, continuing in U or N after entry always enters the stratum without recent employment. Backward recursion counts the entry month once. For each survey I instead retained later employment and all subsequent exits, then checked minimum total variation by a convex hull, supporting direction and attaining mixture of loss dates.

* The 12-month centered ramp produces longer waits in 106 of 251 starts and shorter waits in 145 at zero. The negative endpoint reverses 24 signs and the positive endpoint 73. Six starts reverse at both, giving **91 distinct reversals**. At the positive endpoint 23 other comparisons tie because every entrant in their 60-month schedules returns to employment at the first transition.
* Across the continuous range, **106 starts** reverse somewhere. **86 reverse simultaneously** at parameter +0.98. These quantities answer different questions. The positive endpoint itself misses reversals that disappear before or at the boundary.
* The nine-point grid gives 117 survey distances. For January 2024, lag-zero entry after E misses by 18.725, 15.545 and 27.372 percentage points at −1, 0 and +1. At +0.5 it misses by only 0.188. Selecting a parameter from these same waves would reuse the outcomes.
* The [verifier](verify.py) matched all 2,259 centered slow and fast waits and gaps within 5.0 × 10⁻¹¹ months, all nine core grid rows and all 117 survey distances to displayed precision. The 307 root and endpoint records agree down to the saved dyadic intervals. No numerical discrepancy in the original tables was found.

The [first sweep](sweep.txt) stopped when two pairs of threshold brackets overlapped near +1 at depth 35. The [diagnostic run](sweep2.txt) preserved those overlaps. The frozen [program](sweep.py) groups intervals and requires all events in each group to move in the same direction. Its completed [rerun](continuous.txt) followed the freeze after an interruption. It recovers the diagnostic events. I formed ordinary power coefficients by backward recursion, transformed them for Descartes' rule and used 40-digit decimal arithmetic. This is a numerical corroboration. The study's integer enclosures carry the certification. In each [wait row](counts.txt) the count immediately before the minimum contrast measures reversals with **change from baseline** of at least 0.1 month. The later comparison additionally applied the main table's different rule, a **reversed contrast** of magnitude above 0.1 month, yielding 35 starts overall and 33 simultaneously.

## C3 · Timing forced at the smallest departure

The [numerical reconstruction](missing.txt) uses a backward optimum over each row and date. An inner polygon expands by exposed points. A separating direction certifies failure. A feasible mixture supplies common rows by averaging flows conditional on entry into each origin and month. The bracket lies within the primary pooled, lag-zero, U-entry, normalized-point result.

The two dates in that witness suggest a stronger [exact check](certificate.py), added after comparison. Let $e,u,n$ denote rows of the observed December–January product and $q$ the U row of January. Decompose the normalized target $y=\alpha e+\beta u+(1-\alpha-\beta)q$. With $B$ the pooled reference, the smallest row radius is

$$
r_* = 1 - B_{UE} - \sqrt{\beta/(\alpha+\beta)} = 0.228293494816992\ldots .
$$

At that radius put $\alpha+\beta$ of losses in September 2025 and the rest in December. In both missing months the U row is $(1-s,s,0)$ with $s=1-B_{UE}-r_*$. The November E row keeps everyone employed. All other rows can stay at the reference. The September cohort then has November shares $(1-s^2,s^2,0)$, so the mixture hits the target.

For necessity take payoff $f=((q_U-y_U)/(y_E-q_E),1,0)$. The target and December loss have the same score. The exact rational check gives $ef>uf>nf$ and verifies that every date except September and December scores strictly below the target even at the upper bracket. Near the candidate radius the maximized November continuation values retain that strict order. Thus both optimal U rows move mass first from N and then from U to E. The best September score is $ef-(1-B_{UE}-r)^2(ef-uf)$, strictly increasing to the target at $r_*$. At smaller radii outside that active region, nesting suffices. December alone gives $q\ne y$. At equality only September and December can receive positive weight, and their mixture is unique. **The required weights are 77.37558% and 22.62442%.** This uniqueness concerns the minimum radius and normalized target only. It gives no estimate of the true dates of loss.

## Replay

Run `python3 -B verify.py PATH_TO_CALENDAR` from this review folder with Python 3.11 or later. The verifier reads the chapter and writes no files. For a direct fresh sweep use `python3 -B sweep.py PATH_TO_CALENDAR`. The primary comparisons exclude later external-history and C4c extensions.
