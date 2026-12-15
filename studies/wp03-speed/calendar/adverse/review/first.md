# C4f · Independent first solution, 15 December 2026 UTC

Only the four supplied designs and data/flows.csv were read. Prior figures disclosed by those designs were known. The scripts here were constructed afresh, without other results or code. The first solution is sealed in FIRST.sha256. Its labelled time is in first-time.txt.

## First bounds

With the 251 January 1995 to November 2015 starting months and endpoints measured before a transition, the infimum of the absolute control budget allowing any strictly negative comparison lies in the following closed intervals.

|Control|Lower budget, all 251 positive|Upper budget, witness negative|Start|Fast peak|Slow peak|
|---|---:|---:|---|---|---|
|U and N separately|0.612977463661522152|0.612977463661522153|2015-05|2018-04|2020-04|
|One per month|0.783181427027636846|0.783181427027636847|2005-01|2007-12|2009-12|

Each sign uses an integer enclosure at denominator Q = 2^96. Budget denominator is 10^18. The smallest lower numerators at the two lower budgets are 2,154,887,612,216 and 1,820,972,830,146 divided by 60Q. The upper-calendar gaps are approximately −1.55530e−19 and −1.35263e−19. These gaps fall within the 1e−9 cohort-share tie convention, so the listed intervals are for strict signs only. The same witnesses at .61298 and .78319 have gaps −.00000154422 and −.00000444363. With controls set to zero outside the witness's 59 transitions, only its own start reverses at either the near-root upper or the rounded upper. At magnitude one those fixed signs reverse 9 and 3 starts, respectively. There is no probability interpretation.

The broad witness at current-state offsets 0–58 chooses U plus during 24–34 and minus otherwise, N minus during 30–34 and plus otherwise. The common witness uses the 59 signs stored in witness.COMMON. The last fast arrival needs no transition for the fast maximum and its next transition concerns only the slow peak. The comparison uses the actual two maxima, including the complete 119 observations under the five-state check. Both witnesses attain the last fast and slow arrival dates as maxima.

## Universal certificate

Write x=(older U,N), and a for the entrant in U just before the transition. Suppress time subscripts. Failure in each row j keeps a fixed split v_j among U and N. If h,k are the population masses in that row from E and from nonemployment, the old failure probability s moves upwards with the control and the new probability moves by −k/h times the change in s. Thus survival from U has slope proportional to x_U−a k/h. For fixed controls T(x,a) is a nonnegative affine map, with substochastic old columns. Population h/k comes from exact integer propagation of the original row probabilities with the first origin sum vector, without resetting. Each transition is enclosed using integer division before propagation.

Normalize both schedules to arrivals of one. Call their stocks S and F. The gap is (5 max F−max S)/60. After the last arrival no stock can rise. Let H be the remainder of slow arrivals before time 24. On dates 24–35 the identity S=H+F is exact.

First advance a dominating upper set through date 24. With separate controls take N plus and whichever U endpoint maximizes the survivor scalar. Both coordinates are maximized together. With common controls take −b,0,b at every upper vertex and retain the upper convex chain plus the negative quadrant. Intermediate controls interpolate between actions, and each subsequent map is increasing and affine. Hence no true state can escape this outer set. The hull test uses exact signed cross products on rounded-up integer images. It never uses the exploratory float tolerance. The same rule bounds every slow suffix. Upper set interpolation does not claim all intermediate states are realizable.

Next F starts with zero older members at date 24. In the common problem check both other actions componentwise against all plus at the plus trajectory, each step to 35. The alternate lower evaluations at the lower enclosure exceed the plus upper evaluation at the upper enclosure. Thus all plus minimizes each coordinate by induction, and maximizes H since the earlier stock has no further entrants. In the broad problem fix any N sequence. Under U plus the greatest older U coordinate over such choices is bounded by the all-plus trajectory. Verify that it stays below k/h on all 11 transitions. For that fixed N sequence U plus then minimizes F and maximizes H. Replacing the N values by minus in F only gives a lower bound L on F_35.

Early slow dates need no knowledge of the maximizing fast date. The code checks that the pre-fast upper peak is below 5L and that the upper mass H_24 is below 4L. Since H only falls, every comparison with a slow peak from dates 24–34 is positive as well.

For any later fixed slow date, subtract five times F_35 from S at that date. This expression increases in the two coordinates of H_35. It decreases in both coordinates of the older fast vector at 35. Indeed the latter each have coefficient at most one in later S and five in the fast reference, including date 35. Evaluate an upper H and a lower F jointly, feeding that same lower F into both terms. This proves the all-plus simplification for common choices. For broad choices it proves the U-plus simplification holding N fixed. Only the eleven N controls remain shared. Holding everything else fixed, each N survival is affine in its old failure probability, so the maximum over these and any later slow dates is attained among endpoint sequences. This argument concerns the reference date, without making an endpoint assertion for the actual fast maximum.

The broad search branches on the shared N signs. In each unresolved suffix let H use N plus and F use N minus. This optimistic relaxation is discarded if its gap lower bound is positive. Otherwise split on the first common N choice. The search visited 7,681 nodes across 251 starts at the lower budget, including 1,427 at the tight start. The common certificate uses one node per start. A lower test over the whole closed budget cube excludes every smaller budget by inclusion. An upper construction does not need the maximizing date assumed by the lower certificate, although these two witnesses do attain it. Continuity on the compact normalized choice set gives an indifference point in each bracket.

## Preliminary failures and checks

The simple opposing per-cohort bound was insufficient near .56145. A naive aligned common switch over transitions 24–34 crossed later near .79129 in April 2005 rather than the optimized January start. The N pattern initially guessed for the broad calendar crossed near .61803. At .618 even the separated overlap relaxation left 63 starts unresolved. These are exploratory floats, retained in sketch.py, support.py and trial.py, with the reasoning log in attempts.md. Reversal signs in this report come only from enclose.py and witness.py.

Run python3 -B witness.py. Its second implementation uses 72-digit decimals, a five-state population and individual arrivals aged exactly 60 observations. The largest conditional row and mass discrepancy at the two witnesses was at most 2e−71. The independent formulation agrees with every simultaneous 60-date state enclosure to the stated decimal tolerance. Full small-instance enumeration, publication tables and comparison with the other solution follow the freeze.
