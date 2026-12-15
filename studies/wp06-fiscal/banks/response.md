# WP06-B · Criticisms, revisions and scope still open

The two [initial US](review/review.md) and [model](review/dynamics/review.md) reports are internal AI reconstructions. Original design notes and post-result additions are retained, including weaker bounds and calculations that fail. The [check record](checks.md) distinguishes the blind calculations from reconciliation after disclosure. The following is the study response. Some objections came from the separate implementation, others from the authors’ own attempts to challenge the premise.

## A balance sheet cannot tell us how borrowers behave

**What changed.** The scenario does not use an aggregate delinquency rate as a settlement hazard. We compared six diagnostic forecasts in a fixed retrospective holdout, added an independently implemented training-support change and checked later forecasts with labour and price predictors. We also calculated the immediate elasticity implied by a specific mortgage payment cut. This is a sharp check on a proposed mapping. In the fragile fast example, a payment cut of one half removes every positive trigger. In the observed hybrid mortgage study the corresponding delinquency hazard falls substantially but remains positive.

**What remains.** An arrears episode can end in repayment, modification, sale or repossession. The single sale event in the model combines several stages. The aggregate series cannot separate them. A household panel linked to its loans, income history, liquid savings, contract and eventual recoveries would be more informative. The sensitivity to including credit cards and to adjusted data is evidence against a universal short-horizon rule.

## The simplifying capital law could force the result

**What changed.** A separate empirical exercise asks how sharply earnings and balance changes limit any loan-loss-only account. The independent minimax calculation kept the same initial asset value in the numerator and denominator, improving our original conservative calculation. Both versions and institution omissions remain. We checked signs at displayed zero, changing panels, bank-level residuals and the asset correction to a ratio decline. The endpoint income rule helps but still leaves substantial unexplained changes. We report unsuccessful attempts at reproducing a static theory benchmark under alternative published inputs.

**What remains.** These are constraints on the information in projections. Earnings terms within the same projection are not independent forecasts. Our model has one deposit base and a mortgage book. Its capital target is proportional to the specified loans. It cannot represent changing risk weights, all loss reserves, market or conduct losses, cross-bank lending, capital market issuance or regulatory resolution.

## A slope above one need not imply failure

**What changed.** The second model calculation found that an initial price of 1.35 could permit a large decline in the number of mortgages and eventual recovery of the capital ratio. We restrict the supercritical statement to leaving a small neighbourhood. We checked the equality case analytically, derived the leading square-root term after first-pass comparison and proved indefinite survival or failure for the six stated supercritical paths using outward intervals. We retained a monthly clock that fails where finer clocks survive.

**What remains.** Local contraction of the gap is compatible with permanent change elsewhere in the balance sheet. A new-loan programme that replaces every departing mortgage removes the stabiliser. The alternative calculation on p. 51 replaces the current mortgage at full appraisal, funds it with new deposits and shows how the slope can cross back above one. It requires an extreme lending rule. A long-horizon model would need explicit underwriting, amortisation, outside lenders, lending spreads and consumer choices. We only derive the separate current cash effect of scheduled principal. Reusing the no-amortisation recurrence after principal changes would be inconsistent.

## Survival, selection and the calendar

**What changed.** The archive retains all 29 incomplete pairs in the four-update grid, including the failed step's accounting and comparison to the earlier observed date. It records events at the other update frequencies. Every missing spending sign is counted in each possible direction. The ranges for the original loan book exploit its monotonic decline. Spending bounds with arbitrary consumption ceilings are separated from the unconstrained row. A mean among survivors alone no longer carries the ranking. Timing comparisons vary onset, midpoint, completion and discounting.

**What remains.** These bounds do not assign welfare to households after a banking failure. The 512 corners reuse factors and have no probability measure. We do not claim continuity in the transaction clock. A credible post-failure extension would need a loss waterfall, depositor treatment and the identity of the buyer of impaired assets.

## Contract repricing might be the wrong channel

**What changed.** We separated a fixed rate, an indexed rate and a variable margin, cut the margin slopes, allowed smoothing, changed deposit pass-through, tested private subscriptions and gave the bank a choice to decline project finance. The project account preserves the deposit and ownership entries. It nests a self-financed benchmark. A floor equal to the target can make every first loan impossible under the chosen approval clock. That edge case is derived, not used as the only result. The French evidence makes an unchanged coupon an important comparator.

**What remains.** Neither a Swiss or British spread estimate nor the representative-bank static formula identifies the selected stress slope on old mortgages. Approval need not have priority over earnings, and a refused borrower may find another lender. The investment good is bought and valued here, without a production response. A mechanism that affects capacity or innovation as well as today's orders requires a different growth model.

## International exposure and public capacity are not one account

**What changed.** We separated borrower collateral from aggregate housing values, followed foreign and domestic deposits and replacement purchases, added a one-step currency translation and reconstructed the companion treasury calendar independently. Rollover is holder-specific. We check the exact set of affine pieces up to floating tolerances across all tested schedules, including counterfactual demands that lack buyer cash. The 72 cash-infeasible comparisons are outside the 312 feasible ones. The UK, Brazilian, Australian, Korean and French checks each probe a different conversion. Their source conventions remain visible.

**What remains.** Equal initial output in a common unit is an imposed scaling. Matching public and deposit rates is essential to changing holders without changing the underlying path. A funding premium, exchange intervention, a run, a broader sovereign repricing or a common market correction could affect the ceiling and the underlying cash flows jointly. The cash test and placement ceiling are conditional at the specified prices. An actual clearing yield and general-equilibrium quantity adjustment are unknown.

## How close is the paper to measuring the effects of AI?

The financial mechanism applies to a range of rapid income changes. Its value for this series is to say when a particular speed, assignment, contract and refinancing rule could amplify a shock and which extra information could change that conclusion. The necessary link from adoption to household income loss is deliberately left open. A household exposure score, a synthetic credit rating, an early hiring signal or an index of model capabilities cannot fill it. Any statement about global incidence, fiscal need or a welfare-optimal programme would exceed the evidence here.

