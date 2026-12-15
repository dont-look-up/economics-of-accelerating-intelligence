# WP05-I · Independent requirements and price reconstruction

Internal AI review · 15 December 2026 UTC · No outside peer review. [Initial information](scope.md) · [Sealed calculation](BLIND.sha256) · [First output](first.txt). The first pass used the aggregate inputs, their definitions and the design. It did not use the primary implementation, forecasts, signs or manuscript. The digest of the sealed list at 04:34:57 UTC is 25d569faf7e295639f685714b69267b443a74f9f5550c2d2466eaa4efb4df277. The primary analyst and reviewer shared an environment and the supplied extracts. A discrepancy flagged by the analyst, the raw input check and the Morocco exercise below came **after** this freeze. No outcome masking is claimed for that extension.

## How the check works

Use the whole 243-node system in each year. A row of $Z$ supplies and a column buys. With observed gross outputs $X$, $A=Z\operatorname{diag}(X)^{-1}$. In both years nonnegative coefficients and a maximum column sum below 0.981 bound the spectral radius below one. Include output from all origins even if a labour quantity is missing. For a particular subtotal zero the *weights* on other quantities. Let $l$ contain benchmark direct requirements, in persons or USD millions of compensation per USD million of real output. For unit final orders the benchmark content vector solves

$$
M y=\operatorname{diag}(X)l,\qquad M=\operatorname{diag}(X)-Z^\top .
$$

I solved this simultaneously for six weights. Each labour concept is split between the directly shocked US industry, the remaining US industries and the observed foreign origins. Writing $y_d$ for the direct US C26 **compensation** content vector, the post-shock price is $p=1-y_d/5$. The change includes all intermediate rounds as well as direct intermediate demand for these products. Across the two years all prices lie in $(0,1]$. Quantities use the same physical $A$ and open primary supply. Every subtotal including the directly affected source loses one fifth of that source's own initial content per physical unit of final demand. This assumes an unchanged ratio of compensation to persons at the shocked producer.

Gaussian elimination in binary floating point supplies candidate solutions and one residual refinement. No floating accuracy assumption is needed for the resulting linear brackets. Let $S=10^{26}$, $\hat y$ a vector of integers, $b=\operatorname{diag}(X)l$ an integer vector in original data units, and $g=M1>0$. The componentwise ceiling maximum $e=\max_i\lceil |S b-M\hat y|_i/g_i\rceil$ satisfies

$$
M(\hat y-e1)\le S b\le M(\hat y+e1).
$$

The signs of all entries of $M^{-1}$ are nonnegative by the convergent series for $A^\top$. Thus the two sides bound $S y$ after applying that inverse. The maximum radius is 36 integer units for 2022 and 26 for 2019. A second computation iterates direct unit value added, taxes and the explicit source discrepancy through the price equation. A separate primal solve computes physical requirements for each demand vector, using $I-A$. It checks the quantity equation, all specified origin elasticities, agreement with the content vectors and the identity of expenditure with value added plus taxes and the fixed wedge. The physical and accounting cross-checks use floating residuals.

### Sign coverage across all elasticities

Let $f_j$ be origin purchases in source units, $F$ their total and $B=\sum f_j y_j/F$ pre-shock total content for one unit of spending. Write $y'_j$ for the post-shock content per unit of the same origin. For a constant final budget, multiply the change by the positive quantity $\sum_j f_j p_j^{1-\sigma}$. The sign is exactly the sign of

$$
N(\sigma)=\sum_j f_j(y'_j-Bp_j)(1/p_j)^\sigma .
$$

This expression avoids numerical cancellation of two near-equal CES indices around one. Each term's derivative multiplies it by $\log(1/p_j)$. At an integer endpoint power products with directed rounding suffice. At a dyadic midpoint use outward integer square roots of the product of the two endpoint powers. Monotonicity of each power gives the interval range. For the derivative use twice the odd series for $\operatorname{atanh} z$ with $z=(1-p_j)/(1+p_j)$, ending at degree 113 and upper-bounding the tail before doubling by $z^{115}/[115(1-z^2)]$. This is a nonnegative expansion since the shocked prices do not exceed one.

If the function interval excludes zero we are done. If its derivative has a strict sign, check endpoints and bisect any single crossing. Otherwise subdivide. Endpoint touches and unresolved cases halt the check. The two-root fixture $(2^\sigma-1.5)(2^\sigma-3)$ has the same sign at both ends, and tests that a reversal and its reversal back are both found. For the actual primary curves, one full interval per subtotal sufficed before any necessary bisection. The root brackets below round out from the numerical transcript. The transcript displays bisection endpoints to ten decimals, rounded individually.

| Subtotal | 2022, sign at zero and crossing | 2019, sign at zero and crossing |
|---|---|---|
| Direct producer, either measure | − to + in 5.47443–5.47445 | − to + in 5.93027–5.93029 |
| Other US suppliers, either measure | + throughout | + throughout |
| US compensation | − to + in 4.08974–4.08975 | − to + in 4.01988–4.01989 |
| Foreign compensation observed | + to − in 1.25298–1.25300 | + to − in 1.17559–1.17560 |
| Covered compensation | − throughout | − throughout |
| US people | − to + in 3.07823–3.07824 | − to + in 2.70204–2.70206 |
| Foreign people observed | + to − in 1.25377–1.25379 | + to − in 1.17334–1.17336 |
| Covered people | + to − in 1.03749–1.03750 | + to − in 0.97406–0.97407 |

For a 2022 order and $\sigma=4$, US person requirements rise by 0.05366 while the covered total falls by 1.45934 per USD million. Within the US, a decline of 0.05682 in the direct industry is more than offset by 0.11048 elsewhere. Yet US compensation changes by −0.0007375 million USD. At $\sigma=8$ US compensation increases by 0.03052 million while covered compensation falls by 0.01904 million. These are required inputs for one order. Reallocating resources elsewhere can change realised employment. Thirteen areas have no person counts and one has no compensation weights. The two covered totals consequently have different geographical support.

## Post-freeze source checks

[Physical audit](physical.py) · [Trace](audit.txt) · [Supplementary source search](screen.csv). I checked five raw SHA-256 identities and independently parsed the ICIO and compressed SDMX data. I used text activities and areas rather than workbook row IDs. The workbook itself was checked by digest only. The code re-sums all intermediate transactions to the target 118,098 cells over the two years, all 13,122 bilateral electronics investment values, primary columns and final-use totals. It checks 888 labour values and 84 blanks. In each year 396 of 400 value-added comparisons fail on the VA row alone and all pass when the intermediate tax row is included. These files share an upstream statistical framework. Exact agreement is not an independent national benchmark.

### A challenged observation and its possible effect

The supplied 2022 TiM record for Morocco, EMPN, PS, multiplier 3, industry C26, displays 2,840.7 thousand persons. The corresponding nominal value added is USD 180.498 million, giving USD 63.54 per person. The related TiM VALU_EMPN series reports USD 63.5. The same pattern is present in 2019. This rules out a simple downstream transcription error in the three-industry file. It cannot verify the original estimate. Compensation per reported person in C26 is USD 17.25 in 2022. Persons engaged and wage earners need not have the same coverage.

The Moroccan Ministry of Industry and Commerce [industrial survey, section VII, printed page 43](https://mcinet.gov.ma/sites/default/files/Rapport%20Enquete%20industrielle_VF-D%C3%A9f_compressed.pdf#page=43), read 15 December 2026, reports 870,759 people in the industrial survey in 2022 and describes coverage as 80%. The 2023 survey collected 2021 and 2022 accounting data from industrial enterprises. Its scope section 2.2 specifies a size criterion and exceptions. Its electrical and electronics group differs from C26. Even dividing the survey count by 0.8 gives about 1.09 million across industry, far less than the single C26 input. These margins challenge interpretation, but do not identify a corrected input on exactly the same basis. The HCP Agadir return covers a region and supplies no national total here. The [OECD TiM description](https://www.oecd.org/en/data/datasets/trade-in-employment.html) describes a comparable employment and value-added accounting structure. This cannot resolve a conflict in the levels. Two additional HCP queries matching the literal 10.758.000 along with active employment and industry terms returned no hits. No result is imputed from those searches.

As an adverse diagnostic hold production, price and sourcing fixed. Multiply each of the three reported Moroccan person counts independently by any number in $[0,1]$. Thus the scope includes deletion of its labour weight while continuing to use its materials. This diagnoses overstatement only. Price determination in this case uses US compensation alone. Changes in total person requirements are affine in the three retentions at any $\sigma$. Each vertex places zero or full weight on each entry. The interval hull of all eight changes is sharp at that elasticity. No re-estimation of national production or new wage rates is implied.

[Retention program](retention.py) · [All eight cases per year](retention.txt). Each vertex has one crossing from positive to negative. In 2022 these crossings all lie within **1.03065214–1.03749030**, in 2019 within **0.97010747–0.97406572**. Outside the corresponding strip every retention choice has the same strict sign on each side. Between the first and last vertex crossings it is possible to get opposite signs. At unit substitution elasticity the signs therefore disagree between base years throughout this stress. Both differences are small. At four in 2022 the 1.45934 decline with full weight becomes 1.37046 with none. Missing origins, production heterogeneity, other final orders and higher true counts are distinct uncertainties. The result is explicitly conditional on the aggregated technology matrix.

## Replay

Supply a study-root path to the first and third programs and an additional raw-input directory to the second. With this directory one level below the study root and a local raw cache the commands are

    python3 -B independent.py ..
    python3 -B physical.py .. ../build/source
    python3 -B retention.py ..

Compare stdout with first.txt, audit.txt and retention.txt respectively. Only the middle program requires raw provider files. The other two reproduced byte-identical output on Python 3.9.6 and 3.14.1 on the reference platform. Calculations rely only on the Python standard library and require enabled assertions. The point calculations display rounded floating numbers, which may vary in the last place under a different math library. The interval arguments rely on integer operations and verified residuals. No fee, external submission or random sampling was used.
