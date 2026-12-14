# WP01-G4 · Independent calculation of disclosure diameters

**Internal AI review, 14 December 2026.** I used the two designs and the common input frame. I did not read the G4 implementation, its tests or its outputs. Prior exposure is recorded in [the pre-analysis note](preread.md). This review checks the mathematical problem and supplies independent numerical targets. It does not audit the authors' code or validate an actual grouping rule.

## Verdict

The two-price approach works for the stipulated nonadaptive problem. A fixed list of seven exact measurements identifies the age-weighted contrast under known age conservation. When the rule remains hidden, using that same list leaves **1.702837 percentage points** of worst-case ambiguity. Reoptimizing cuts the diameter to **0.643227 points**. Reporting only the worst width within a rule would give 0.574903 and understate the residual ambiguity.

| Per-response error bound (pp) | A known | B revealed later | C still hidden | Old A list under B or C | Extra width under C |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0.574903 | 0.643227 | 1.702837 | 1.059610 |
| 0.05 | 0.007352 | 0.615927 | 0.687961 | 1.715100 | 1.027139 |
| 0.25 | 0.036759 | 0.780024 | 0.866901 | 1.764155 | 0.897254 |
| 1 | 0.147035 | 1.395387 | 1.395387 | 1.948109 | 0.552721 |

Age target, cost seven, diameter in points. A selects AGO COG ERI GHA GUY SSD TKM. B and C select AGO COD ETH NGA SDN TZA UGA. Each optimum is unique at all four error bounds. The old list loses 1.127934 points under B with zero error. At higher budgets the original choice can have many ties. Transferred widths then refer to the specified lexicographic winner only. For the equal-label target at zero error, C has three optimal lists at cost seven, width 1.200411 versus 1.246742 transferred. The original list remains optimal under B for this target and error bound.

## Identification and sharpness

Let $x,y$ be two vectors of deviations from printed changes, $r=2$ and $c$ the fixed target coefficients. A shared answer exists exactly when $|x_i-y_i|\le 2e$ on measured members. Take the midpoint. Each history uses the displayed start levels and adds its deviations to the displayed end levels. The cap keeps levels inside support. Independent rule choices across pools permit separate maximization and summation. This step would fail with one unknown rule shared across all pools.

At zero error write $U$ for omitted coordinates and $D$ for measured ones. For A, exact recovery requires and suffices that $c_U$ be a multiple of the conserved vector $a_U$. For B this must hold for each candidate separately. For C consider the two conservation equations on $(x_U,y_U,x_D=y_D)$. The target difference vanishes on their kernel exactly when some prices satisfy

$$
c_U=\lambda a_U=\mu b_U,\qquad \lambda a_D=\mu b_D.
$$

Otherwise a kernel direction can be scaled into the box. Nonproportional full vectors thus force $c_U=0$. C4 has an unrestricted option, also requiring $c_U=0$. With positive error the origin has slack in every answer inequality. C4 alone then rules out exact recovery. At zero error the minimum budgets are **7, 27, 27** for the age target and **27, 27, 27** for the equal target. At 27 the B problem has 720 exact lists for either target, while C has one. The distinction matters even where thresholds coincide.

For an elementary example, measure only member 2 with $a=(1,2)$, $b=(1,1)$ and $c=(1,0)$. Each within-rule diameter is zero. With that second answer equal to −1, $x=(2,-1)$ and $y=(1,-1)$ are both admissible under different rules. The hidden-rule diameter is one.

## Dual and independent checks

For each rule pair minimize over free prices $\lambda,\mu$. Write $L_i=c_i-\lambda a_i$, $M_i=c_i-\mu b_i$, and $s_i=\min(r,e)$ on $D$, $r$ otherwise. For each coordinate the support of $L_ix_i-M_iy_i$ is

$$
s_i(|L_i|+|M_i|)+(r-s_i)|L_i-M_i|.
$$

This follows by choosing the half-difference in $[-s_i,s_i]$ and using the remaining radius for the midpoint. LP duality gives the minimum sum exactly. Break lines are $L_i=0$, $M_i=0$ and $\lambda a_i=\mu b_i$. A minimum lies at an arrangement vertex, since the full arrangement includes horizontal and vertical lines and each closed cell is pointed. Keeping lines with zero multipliers in the objective is harmless. Swapping and negating histories covers the reverse pair. In the focal C optimum, C5 alone adds 0.067499 points over B. Its common exact answer for NGA deviates from the printed change by $103673006/130155065$ points. Restricting shared answers to zero would miss this witness.

Run `python3 -B check.py` here, optionally with `--frame PATH/TO/frame.csv`. Python 3.10+ standard library. [Finite prices and budget optimization](referee.py) regenerate [888 rows](frontier.csv). [Independent primal checks](primal.py) use greedy weighted fills and an integer-pivot simplex with exact feasibility and dual-certificate tests. For the focal zero-error optimum, 3,629 local masks were checked. A within-rule lower bound left 330 candidates for full evaluation before enumeration of 688 cost compositions. [Attainment records](attainment.csv) show all 36 offsets for the optimum and transferred lists at each error level. Pair codes use a for age, e for equal and free for C4. Offsets, answers and contributions are exact fractions in points. [Checks](check.py) also cover 120 small cases including 24 direct grid comparisons.
