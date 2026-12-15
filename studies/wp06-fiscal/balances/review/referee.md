# WP06 F2 · Independent budget review, 14 December 2026

**Verdict.** Retain the mathematical proposition in its stated domain. Add the opening-stock boundary term and an explicit pooling caveat before attributing the reversal to credit contracts in general. Internal AI review, no human peer review. [Pre-reading derivation](pre.md) used only the design and data anchors. [Independent code](audit.py) then rebuilt gross tax, service and collection budgets in 55-digit decimal arithmetic. [Results](checks.txt) reproduce 14 archived rows across five columns within 1e-12 using 4,000 periods. Run `python3 audit.py path/to/synthetic_pace.csv`. The table comparison is skipped when the source table is unavailable.

## 1. Boundary condition and accounting

In paper notation sum dates t=0,...,N−1. For a lag ℓ=0 or 1 and zero prehistory the exact formula is

    (k+1−A) Σ x_t = Σ (f u_t + T_t + h q_t + η x_t²) − x_N + ℓ k x_{N−1}.

This follows from gross interest minus primary surplus, allowing the entire opening stock to reprice. A fixed-rate portfolio with partial rollover would need a separate maturity recursion. Do not count the transfer payable on the last stock inside the finite sum unless accrual is intended. At infinity both boundary entries vanish under the stated summability certificate, restoring (2). The common-start severe guarantee case gives fast-minus-slow differences of +0.026759675 in summed forcing and +0.010763943 in the boundary term at 20 quarters, giving +1.389763627 after dividing by 0.027. Over the lifetime the numerator is −0.184132330, yielding −6.819715941. The five-year sign depends on unsettled flows as well as the terminal debt stock. Delaying the fast ramp eight or sixteen quarters gives −1.231887197 and −2.863149621 in the short window.

The paper's fixed-price resource closure is valid. Government bonds are purchased by the same agents receiving the guarantee and interest. With no worker levy, the debt term therefore cancels from their current consumption. Cumulative excess debt is stock exposure, not economic damage. The quantity called the worker floor in the CSV is the minimum pooled consumption along a path. It is not a guaranteed minimum or an individual loss.

## 2. Stability and sign

The delayed recursion has a negative lag coefficient. Monotone iteration alone would fail. The proof correctly uses positive convolution weights. With effective coefficients A in [1.005,1.0194] and k in [.024,.04], the polynomial is negative at .95, positive at 0 and 1, and its larger root exceeds .95. The upper bound 1.1 on impulse weights is conservative. The tightest comparison margin is .024−.0194=.0046. The infinite-tail inequality correctly drops a nonpositive lag carryover. It certifies deterministic truncation error conditional on the computed state, not numerical rounding. The uncapped shortfall is convex as a function of prior nonnegative debt and affine benefits, so the mixture proof goes through. Upper clipping is necessary within these regimes but does not imply a reversal.

## 3. Counterexamples and amendment

Before reading the manuscript, the independent calculation found that delaying wage replacement one period can either increase or decrease total creditor calls. With immediate owner levy, constant interest and low claim, on the four-quarter path calls rise from .02830048 to .03497425 for D=.10, but fall from .17489565 to .16098838 for D=.30. There is no general direction for a settlement delay.

**Proposed manuscript insertion.** “The point at which the cap is applied matters. Consider D=.30, c=.054Y, guarantee coverage .8, no replacement, owner-only immediate levy and fixed financing cost. Applying the contract to pooled wages gives a fast-minus-slow lifetime exposure of −4.05979. Instead let every worker separately owe c under the same exemption without sharing income. Employed workers pay c and unemployed workers pay zero. Total missed payments become c u_t. Both paths now generate calls of .8 c D/(1−ρ)=.03888, and the lifetime exposure contrast vanishes. The aggregate cap mechanism depends on risk pooling. Microeconomic repayment behavior cannot be inferred by applying a nonlinear household rule to aggregate resources.”

The counterexample retains output, wages, fiscal rules, individual contractual limits and aggregate promised claims. It changes risk sharing and the level at which collection occurs. Zero consumption during unemployment is a stress case. It does not characterize an actual household institution.

## 4. Country checks

The indexed BIS WS_DSR observations for [Germany](https://data.bis.org/topics/DSR/BIS%2CWS_DSR%2C1.0/Q.DE.H?view=observations) and [Australia](https://data.bis.org/topics/DSR/BIS%2CWS_DSR%2C1.0/Q.AU.H?view=observations) show 5.400 and 15.700 percent for 2026-03-31, households and NPISHs. The plain direct page yielded only the page shell. Verification used the indexed BIS observation extracts with the two exact keys, not a separately archived vintage. The [BIS methodology](https://www.bis.org/pages/statistics/dsr-documentation.pdf), pp. 1–2, supports the installment approximation and explicitly cautions against level comparisons. Add that last caveat to §7. A ratio to sector income does not determine contractual installments relative to a worker pool's net wages, default exposure, or the causal effect of displacement. The synthetic treatment of these values as scales is appropriate.
