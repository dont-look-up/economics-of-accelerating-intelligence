# WP07-P · Data dictionary

Numeric display in the derived CSV files uses at most nine decimal places. All decisions precede formatting and use integer arithmetic or exact fractions. In CSV headers `_mw` means electrical power, `_mwh` energy and `_pct` percentage points for an expressed percentage, so 9.9 means 9.9%. Shares without that suffix and all multipliers are unit-free fractions or gross factors. Calendar years are Gregorian. Date intervals include the first date and exclude the last. A blank cell means inapplicable or outside the matched period. No missing attribute is set to zero.

## Inputs

| File | Keys | Observations and meaning |
|---|---|---|
| `inputs.csv` | id | Three inherited blocks. IE25 and IE25Q4 nest. SG24 is approximate. `gwh` is source energy, `stress_mw` and `assumed_max_mw` are synthetic. I and S are defined in [sources](sources.md). |
| `cso.csv` | edition, year | 51 annual observations across six editions. `q1_gwh` through `q4_gwh` are centres only. `dc_gwh`, `other_gwh` and `total_gwh` are published annual centre, other and total series. |
| `cso-overall.csv` | year | 10 annual observations in the total release. Quarters and annual series refer to all published customers. |
| `cso-tariff.csv` | year | 10 observations of the broader large-user tariff total. |
| `cso-profile.csv` | starting_hour | Four columns v2022–v2025 by the start of 24 time-of-day bins, original displayed scale. For the DG10 and TCON profile only. Power and energy units are not inferred from the figure extraction. Only ratios of like entries are used. |

Source I20 through I24 denote the five preceding CSO centre releases and I the 2025 edition. T denotes the national release. H is its profile chapter. A common source system and multiple releases do not create independent observations.

## Derived files in results

`clock` is `calendar` for 24 hours per date and `civil` for elapsed time. The first is an analytical convention. The annual hours agree. Indicator values 1 and 0 mean true and false respectively.

| File stem | Rows | Keys and fields |
|---|---:|---|
| blocks | 6 | id, clock. Printed energy in MWh, hours, cap C, assumed peak M, mean and slack CH−E. Lower and upper excess follow (1). Unbounded-load supremum is E. Duration infimum and supremum use strict x>C. `sup_achieved` is for duration. `down_to_equal_pct` is signed 100(1−CH/E), negative when an increase would be needed. `hours_to_equal` is E/C. `mean_minus_half_gwh_mw` is (E−500)/H for Irish rows. |
| thresholds | 102 | edition, year, clock. Displayed differences A−sum of quarters and N−A−O. Point annual and highest quarterly means, maximising quarter, admissible annual mean interval and minimum and maximum required block peaks L and U. `gap_mw` is the nominal difference. `gap_robust_mw` is nonnegative width from A+/H to L. `extra_caps` and `extra_robust` count grid reversals. |
| cells | 484 | year, cap_mw. For each clock, annual and quarterly rejection, `extra` for reversal on printed amounts, `robust` for all admissible allocations and `possible` for at least one. `always_extra` requires both clocks throughout the intervals. `ever_extra` requires a single clock and realisation. |
| revisions | 40 | first, next_edition, year. Later minus earlier figures for annual centre, other and total series, all four centre quarters, shifts in mean and highest block power, and counts of changed indicators on the 44-cap grid. |
| growth | 12 | edition, base, end. Reported centre, other and total changes and accounting difference. Centre and other growth rates, conservative lower centre and upper other rates, centre share of net increase and outer ratio bounds. Equal-rate counterfactual is base centre energy times other gross growth. The final field is actual less this prediction. |
| seasons | 80 | year, quarter, clock. Centre, inferred residual and national average powers, within-year maximum indicators, centre percentage of total and separate maxima less joint maximum repeated for each quarter. |
| timing | 22 | year, clock. Conservative power advantage of each stated highest quarter over the largest rival. The last two columns compare the sum-of-maxima gap with Q4 minus Q1 centre mean. Total and residual comparisons start in 2016. |
| trend | 56 | year, clock, series. Year indexes Q4. Means in Q3, Q4 and following Q1, elapsed-time interpolation weight on Q1, predicted Q4, observed minus predicted mean and outer rounding interval. `sign_certain` is +1 if entirely above zero, −1 if below and zero otherwise. |
| tariff | 10 | year. Broad tariff, centre and national amounts. Intersection extremes given those marginal amounts alone. Growth and conservative bounds use the previous year. |
| profiles | 4 | year. Lowest and highest printed time-of-day bin, earliest hour attaining each, ratio excess over one as a percentage and outer range at ±0.05 original units. |
| stresses | 60 | clock, cap_mw, assumed_peak_mw. Displayed annual-only, Q4-only and summed quarterly minimum excess. Summed displayed quarters may differ from annual energy. Linked minimum before and after clipping and maximum after clipping. `required_transfer_floor_mw` equals max(0,L−C), the least extra equivalent MW permitting a profile with unrestricted portability. |
| singapore | 28 | change_pct, cap_mw. Synthetic perturbations of the approximate 6.5 TWh level with implied mean power and exposure interval, M=900 MW. |
| mobility | 576 | id, clock, a_mw, rho, host_ratio, mean_host_mw. B is 200 MW. Lower local obligation a, portable share rho of the remaining work, host electricity ratio r and average spare MW. The first five result columns describe (5)–(8) in source-equivalent MWh. `original_max_mwh` allows no movement with the same baseload. High-state durations and smallest overlap are construction witnesses pH, qH and wH. The annual Irish row alone omits the quarter restrictions. |
| destination | 14 | clock, mean_host_mw. 2025 linked Irish profile. Low and high required host means under constant or targeted delivery, the corresponding range of the minimum residual across rounding allocations, and the maximum residual with fixed or unrestricted host timing. |
| windows | 10 | clock, cap_mw. Zero host, 20% portable, advance and delay within the year or quarter. Endpoints across coherent displays. `share` is portable share. |
| deferral | 10 | clock, cap_mw. Same settings but no advance and one year-end deadline. Endpoints use (8a) for a fluid queue initially empty. |
| efficiency | 72 | id, clock, affected energy `share`, volume and productivity multipliers. Total load multiplier z, upper z for the mean or guaranteed cap test, new energy and exposure. Uniform scaling at all times. |
| gains | 48 | id, clock, scope, increment_mw. Same-path gain limits from (9). `single` keeps the printed amount in that block alone. `joint` keeps all four Irish quarters and annual rounding restrictions. |
| enumeration | 35 | hours, maximum_mw. Exact enumeration of integer power profiles. Counts of schedules, threshold choices, Cartesian pairs and grouped energy–threshold combinations. |
| paired | 108 | hours, a_mw, cap_mw, rho, host_ratio. Counts of paired paths, distinct pairs of energies, lower equality tests and upper equality tests under fixed and variable host timing. |
| checks | 17 | test. Counts of replay, domain, constructive and finite-grid cases. Repeated parameter settings contribute separate cases. |

## Generated typesetting inputs

The `.tex` rows and plotting `.csv` files in `tables/` display these same results. All are produced by [typeset.py](typeset.py). In the seasons plot, each group subtracts its own duration-weighted average over displayed quarters so the three plotted series add exactly. The trend plot contrasts Q4 minus the printed annual mean and Q4 minus the local interpolation. Peak and tariff plots respectively use the 2025 linked stress grid and the 2017–25 common growth window.
