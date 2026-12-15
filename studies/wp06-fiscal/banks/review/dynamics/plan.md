# Separate model reconstruction · WP06-B

15 December 2026 UTC. I first read the model design at digest `0f9783b5f7608ac5253f8fdb74b752ad4e33db9b83bc6af98ce9cc4f8d8c9197`. The US benchmark calculations and some US comparison output were already known. No model program, result or suggested direction was supplied. I will keep the first computations in this separate subdirectory.

## Timing and balance checks

Work with s=1,2,4,8,16 and the centred 12- and 60-month ramps. The short ramp occupies months 24 to 36, the long one 0 to 60, both measured through month 120. In each finite step use the mean cumulative pressure and the mean adjustment gap. A lagged wage at step k is the mean wage at k−s, not the last complete month's average or the value at k−s−1. The prior-year exit statistic excludes the present settlement. End positions and peak shortfall refer to the post-distribution/recapitalization state. On failure report the attempted end date and the last completed state separately. Relative consumption loss compares with .91 real per year in the stationary path. Report absolute shortfall per initial principal, cumulative principal loss per initial principal, surviving share and consumption loss. Show nominal wage, price, transfers, balances and other diagnostics.

Check the two deposit ledgers independently against bank funding. Net financial positions are D_w−bn, D_j+h_j(K+J) and −G−J. They sum to zero. Current-valued wealth is P+p times the durable quantity, where P adds separately to p times that quantity. Check the valuation change against prior prices and opening durables, the goods account, title transfer, fiscal issuance, bank shortfall recursion and the foreign account using the excess of foreign over proportionate owner deposits. Foreign excess deposits B = (1−f)D_F − fD_H must satisfy ΔB=d[iB+f I_H−(1−f)I_F]. This is separately testable using flow accounts. All yearly rates are converted once. Use absolute discrepancies below 1e−10 on the design scales.

## Local benchmark and objection

Let g=κ−K/L, ℓ=(1−F/b)₊ and q the settlement probability over a step. Before paying any excess or subscribing fresh equity, constrained shortfall per opening principal is

    H=(1+d i)g−d[m+(r−r0)−(i−i0)(1−κ)]+q(ℓ−κ+d r).

Absent recapitalization the next gap is max(0,H)/(1−q). At an active interior coupon and hazard, q_r=(1−q)d μ b. The derivative of H with respect to r is (1−q)d[−1+μb(ℓ−κ+d r)] and the derivative of the positive next gap adds the denominator correction, yielding d[−1+μb(ℓ−κ+d r+g_next)].

In the zero-margin, fixed-rate, repriced, no-transfer, no-pressure benchmark set M=1−r0 b and freeze price at P0 as specified. With underwater collateral, no worker deposits and u=b r0 the current wage gap is χ ρ n' g, where χ=b α0/(1−α0). Let h=ℓ−κ+d r0. The positive-branch linear coefficients on current and one-month-old g are

    A=1+d(i0−ρ+μ b ρ h),  B=d μ h χ ρ n.

For nonnegative coefficients and B>0 the positive companion root exceeds one exactly when A+B>1. The surviving share has a distinct neutral direction. The equality A+B=1 requires a nonlinear argument, not a strict eigenvalue inference. I will check the specified P0=1.20 case, P0=1.35 as a possible temporary feedback counterexample with A<1<A+B, the equality price derived at each s, the reference H sign at a higher price, smoothing and a positive margin. Keep the lag fixed in physical time. Probe small positive initial gaps at n=1 and reduced books. No stationarity claim for a book that keeps shrinking.

## Coverage

Recompute the two centred named comparisons and, if feasible, the 512 exact binary corners at s=1 and 4. Retain invalid states. No data from the US panels enter the model or set its parameters. The first set of hashes will precede any comparison with the model implementation.
