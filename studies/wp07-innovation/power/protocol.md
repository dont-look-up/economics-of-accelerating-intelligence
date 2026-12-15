# WP07-P · Publication protocol and decision history

Version 0.2 of 15 December 2026 UTC. This index was compiled after analysis. Earlier design statements and their exact sequence are retained separately. All are internal records. File hashes help to detect later changes, without establishing an external time stamp, preregistration or independent human supervision.

## Scope and target

The target is the set of counterfactual power limits and source-equivalent service shortfalls compatible with specified aggregate reports and physical assumptions. The principal units are MWh and MW. The Irish data refer to CSO-selected meter points in the national statistical universe and the Singapore observation to a ministerial estimate. The project measures neither an AI fraction nor investment returns. Other WP07 modules study dynamics or indicators under different assumptions.

The shorthand WP07-P here means the electricity chapter at `studies/wp07-innovation/power/`. The earlier verification protocol one level up also used WP07-P for a numerical pilot on growth equations. That historical pilot did not pre-specify the present empirical tests. The 14 December companion in this chapter's archive used WP07-D and WP05 to identify its links to other work.

## Order of work

| Stage | Record | Prior knowledge and choices |
|---|---|---|
| Origin | [Inherited plan](archive/design.md), [input rows](inputs.csv) | Prior investigator had already found both countries' observations and chosen the thresholds. Three intended blocks, mobility counterexample, efficiency and local examples. |
| Reconstruction | [Independent plan](audit-plan.md) | The new audit read only the prior plan and three inputs before work on the numerical reconstruction. Related research had exposed the CSO release title and conflicting date, broad IEA headlines and growth references. The new implementation was separate. Source discovery was visible. |
| Historical extension | [Edition note](vintage-note.md) | Added the full accessible history after seeing differences between older pages. Preserve all adjacent common-year comparisons. Impose accounting restrictions on closed rounding intervals. |
| First results | [Independent record](independent-record.md) | Single-block, linked-rounding, clock, growth, vintage and aggregate timing results were recorded before examining the prior calculations and conclusions. Tables and code subsequently received publication checks. |
| Integration | [Integration plan](integration-plan.md) | The original code and argument were then opened. Add a local fixed requirement, common-window scheduling, matched synthetic grids and local trend diagnostic after the Q4 maxima were known. |
| Host budget | [Timing note](timing-note.md) | Post hoc annual host energy with quarterly source reports. The 1 MW witness is deliberately selected. |
| Proxy challenge | [Tariff note](proxy-note.md) | Additional tariff and time-of-day comparisons after the broad user profile had been seen. No substitution for centre traces. |
| Valuation | [Value note](value-note.md) | Added a same-path gain calculation when assessing the missing economic objective. |
| Waiting | [Deferral note](deferral-note.md) | After seeing zero annual residual under joint advancement, test an empty queue that can only serve work as it arrives or later. |

[Earlier checksums](audit-plan.sha256) cover the original design, inputs, early plans, independent record, core statistical tables and integration plan. A [second list](archive-inputs.sha256) covers originals including the complete initial textual results and manuscript. Later exploratory notes are covered by the final package manifest. Earlier sources and hypotheses remain in `archive/`. Earlier PDF rendering was not needed for replay.

## Acceptance rules

1. For each tested constant cap use strictly greater mean power for rejection. Equality is feasible. Require one compatible joint realisation for possibility, all for robustness. In the main grid the unit is year times cap. The calendar contrast reuses the same observations. Repeated vintages are comparisons of the same years. No unit in these exercises is treated as an independent draw.
2. Require all six release panels and ten national annual matches. Verify explicit half-GWh display consistency under each clock. Cases with missing periods or inconsistent accounting fail, without automatic imputation. For growth bounds, expand marginal ratios conservatively. Interpret published revisions descriptively without a sampling or stochastic revision model.
3. For each stress case fix the original electricity requirement unless changes in efficiency or timing are allowed explicitly. Test the domain, local and host units and finite grid endpoint conditions. A claimed guarantee must hold for every permitted path. A feasible construction establishes only possibility.
4. For the case on incremental value, hold the original path fixed at both limits. For full-window scheduling specify job releases and deadlines separately. For the temporal queue, final backlog is valued as unfinished work at year-end. Work that could finish later is not categorised as permanently lost.
5. Use exact rational arithmetic before decimal publication, except for matching the predecessor's printed formatting. Preserve false starts, checks and inference limits in the [audit record](checks.md). The current chapter can be rebuilt independently of all other chapter calculations with Python and the series TeX preamble.

## Deviations and unresolved scope

The primary display of other customers allowed a direct growth comparison. The difference from national totals was also calculated instead of discarding the one-GWh discrepancy. No official individual or aggregate centre load trace was established for the target years. The extra public time profile is a different tariff population. A separate, timing-specific comparison was added to show why this matters. We could not verify the Irish settlement convention assigning readings to statistical quarters or recover a Singapore centre series with verified common units for a later year.

The two examples impose identical synthetic headroom margins and portable shares for comparison, without asserting comparability of their underlying populations. No demand elasticity, welfare weight, AI allocation, growth equation, supply response or marginal emissions parameter was estimated. Detecting a counterexample to a universal claim is a valid outcome. Establishing local scarcity is a different task requiring different data.
