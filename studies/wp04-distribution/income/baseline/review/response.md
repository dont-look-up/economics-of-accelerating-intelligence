# WP04 F2 · Responses to the internal review

The [joint review](review.md), its [original output transcript](checks.txt) and [unbundled results](unbundled.csv) are retained unchanged. F2-1 through F2-3 address this study. T2-1 and T2-2 concern the separate export-chain exercise. No T2 statistic or coefficient enters F2. The review predates this manuscript and its new proof. The reviewer saw the design and source code and used a separate implementation. This was an internal AI check with common inputs. There has been no blind review, external certification or human re-extraction.

|Objection|Response in this version|Remaining risk|
|---|---|---|
|F2-1. Foreign demand and residual exports are different economic closures.|Section 3 and equation (4) show the external account. Equation (8) solves the independent foreign-order case with an autonomous scale common to all payouts and an endogenous baseline. Ten paired settings change class. The reference real cash sign reverses.|Neither closure is estimated. Prices, wages and foreign finance remain imposed.|
|F2-1. Real value added depends on an unobserved reference price. Saving is distinct from consumption.|Sections 3–4 separate nominal domestic output, accrued resident income, institutional foreign asset purchases and household purchasing power. Section 4 gives the reference-price threshold. Sections 8 and 10 track the price effect and redistribution separately.|Subsequent benefits, trading costs, asset returns and actual leisure values remain unknown.|
|F2-2. Bundling direct and retirement ranks is restrictive.|Section 9 reports 60 × 120 separate assignments and the interaction with independent foreign demand. The second calculation uses integer income cells and exact fractions, with all endpoints compared to the reviewer's floating-point results. Three sign classifications change under independent foreign demand.|Five-slot separate permutations do not exhaust fractional three-way tables. Equal ownership changes the margins.|
|F2-2. Finite extrema, stable assignments and changing income ranks must be distinguished.|Sections 5–7 prove a quantile-ratio result for fractional paired assignments and illustrate rank reversals. The six tied initial medians in the reference setting are tracked as sets. The initial minima are unique. The witness 51234 avoids a baseline tie.|The general proof and the count-based checks were added after review. The internal reviewer did not examine this proof. A new human mathematical review is particularly useful here.|
|F2-3. Two survey concepts and different denominators should not be pooled.|Sections 11–12 distinguish full-group and exposed denominators, pooled versus stratified exposure and all-family amounts versus conditional holder amounts. Table 3 of the SCF adds a direct-only cross-check. The 2.96-point HFCS bound uses the within-bin premise only.|The surveys lack the joint exposure and relevant portfolio cash flows here. No source microdata, confidence bands or causal estimates have been reproduced.|

## Portable review files

The original combined scripts used sibling source folders. The local [check.py](check.py) extracts the F2 routine, omits the unrelated trade routine and adjusts the input path. The [pairing.py](pairing.py) input and output now resolve relative to this study, with the numerical logic unchanged. From the study directory run the commands below. The second writes the archived sensitivity file in place.

    python3 -B review/check.py
    python3 -B review/pairing.py

The three F2 lines produced by the first script agree with the beginning of the original joint transcript. The original joint scripts before path adaptation had SHA-256 values b2efd8cdbe8e3630a274b3e1517f023374876d443379a067ea11f1d02b0c1c72 and 61e7b0e7d9803593ea99f03da9354683eed4787108adb12dd1cfaf0045131444 respectively. The transcript and review document retain the earlier reviewer's own archive instructions. Use the local commands here for F2.
