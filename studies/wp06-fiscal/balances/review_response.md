# F2 · Response to internal budget review

14 December 2026. The prior F2 model, table and design were available to this revision. The earlier internal AI reviewer first read the design and observation anchors and then compared a separate decimal implementation against the archive. The review and the revision share model inputs and the same research environment. They do not constitute human or institutionally independent peer review. The revision used Codex (GPT-6). The prior reviewer did not record a specific backend version in its report.

## What changed

|Finding|Resolution|Check|
|---|---|---|
|The finite observation window needs both closing debt and the uncollected levy|Section 4 gives (2a) for cash flows, explicitly excluding unpaid terminal benefits. Section 6 shows the decomposition and sign change at quarter 34.|window.csv, trajectory.csv, tests for delayed settlement and the three alignments|
|The pooled consumption minimum can be mistaken for an entitlement|Sections 2 and 5 distinguish a collection exemption from a consumption guarantee and label both path minima. Owners purchase every issue and receive the corresponding interest and guarantee.|Original gross and net identities plus independent decimal calculation|
|Negative lag weights make naive induction invalid|Section 3 keeps the positive impulse-kernel proof, the 0.0046 worst margin, nonpositive tail carry and a counterexample outside the corridor. The numerical tail excludes rounding error.|Original envelope, derivative and feasibility tests|
|Delayed benefits may raise or lower guarantee settlements|Section 5 reports four- and twenty-quarter counterexamples with all costs on owners and no repricing.|referee_checks.txt and test_timing_signs|
|The sign can be an artefact of applying collection after full pooling|Section 7 holds the obligation and employment margins fixed and changes collection only. The individual contrast is zero versus −4.05979 pooled. Sections 7–8 add sharp paired bounds and separate common ranks from unrestricted rematching.|test_household_unit, pair_bounds.csv and full integer certificate|
|The BIS level comparison needs qualification|Section 10 uses only stress scales and distinguishes the sector income denominator from workers' net wages. The original indexed rows were checked again.|D1–D3 and source_checks.csv|
|Full repricing is a stress assumption|Section 13 distinguishes current rollover from market valuation. Sections 10–12 separate a consolidated social budget, collateral resolution and a local bank-demand-fiscal stability diagnostic from the simulation.|Equation (4) and the exact row-sum check for three illustrative values|

## Reconciliation

The independent script does not import the main model. It hard-codes the low claim only and checks 14 of 480 rows at five outputs. It is therefore a targeted cross-check. The original script could silently skip the table comparison if the input was missing and depended on Python assertions. The local replay copy, referee_audit.py, changes only the docstring, location and opening of the default table and guards for assertion mode, source size and comparison count. Its outputs match the previous check file byte for byte. Use python3 referee_audit.py synthetic_pace.csv. The original source hashes are recorded here for provenance.

|Original review file|SHA-256|
|---|---|
|audit.py|78dd6534b474f9e4ed71f4181e2c40f73abc517adc30e6f10af13713cbffbcfe|
|checks.txt|96616ba1ae82e4bef609d7665c18b0e1eda16ae9258e598d8017fa1ecfa3ea59|
|pre.md|82fe9d7e31dae22598604d531162a6a7f947be9afdf7c5759aef37e79f014b45|
|referee.md|8953439be6c4f5b76fa7b8fb061a6b329c17ed6f83e4a6431cf358a15fbd3f06|

The new paired proof, source arithmetic, figure and local stability test were added after the earlier review. The previous reviewer has not evaluated those additions. Equation (4) is a local diagnostic with assumed derivative signs, without empirical estimates or a solved macroeconomic financing regime. The separate certificate proves the constrained extremum exactly. It cannot establish whether the calendar coupling or collection rule is empirically appropriate.
