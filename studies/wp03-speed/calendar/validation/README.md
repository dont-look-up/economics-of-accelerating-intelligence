# WP03-C validation companion

Use the Python 3 standard library from this directory. The programs read the same archived core flows as the main study.

    python3 validate.py ../data/flows.csv
    python3 certificate.py ../data/flows.csv
    python3 -m unittest -v
    shasum -a 256 -c SHA256SUMS

The first command regenerates results.csv (32 targeted checks) and points.csv (status probabilities for every loss month, initial state and lag). Status conventions follow the paper. Coverage of the target files is determined by the design. A dash in the published youngest row is preserved as a dot in targets.csv and excluded. An arbitrary endpoint contamination weight is calculated by minimizing max_i(x_i/y_i) over x in the polygon for positive targets y. If y is inside, the required exception weight is zero. Otherwise the optimum is on the boundary because moving an interior candidate toward y reduces that maximum. Along each edge evaluate intersections of coordinate ratios and both endpoints. The exception share is one minus the reciprocal of the optimum. The second program independently pushes scores backward to verify the main distance and contamination witnesses, then checks the 2010 pooled rates.

## Vintages and provenance

* targets.csv: transcribed weights (thousand persons) and percentages for Total, Table 1, all race and sex groups combined, USDOL Bureau of Labor Statistics, [Worker Displacement 2021–2023, release August 29, 2024](https://www.bls.gov/news.release/archives/disp_08292024.htm). Survey date January 2024. The [2026 release](https://www.bls.gov/news.release/archives/disp_08272026.htm) covers job losses in 2023–25. The two missing transitions in October and November 2025 interrupt the required calendar path, so January 2024 is the last eligible biennial endpoint. Age bands are the displayed categories. Reported totals can differ due to rounding. No seasonal correction applied here.
* [Ilg, BLS Issues in Labor Statistics, May 2011](https://www.bls.gov/opub/btn/archive/how-long-before-the-unemployed-find-jobs-or-quit-looking.pdf#page=2), p. 2 and Charts 2–3. Approximate next-month job finding percentages read from prose. This was an additional known-evidence check, not a held-out test.
* Original calendar data/flows.csv SHA-256 4c62726f9d2b7f00060176e8d7dae3206a16d196fbc2ac8c3da4d050b12830b2. Retain the accompanying data/manifest.csv. Nine BLS CPS series retrieved via FRED, seasonally adjusted monthly flows in thousands, December 4, 2026 update. No forecasts, alternative vintages or overlays were used.
* Target sources inspected December 14, 2026. Targeted searches in searches.json. [BLS public-domain guidance](https://www.bls.gov/opub/copyright-information.htm) governs federal material, with no BLS endorsement or agency marks. No microdata, third-party FRED files or complete publications copied. Preserve attribution.
* design.md hash at initial recording 8c971a67e3ebbe44094eb043d31d7185f49418bc245fe0c3388eeaadaa194995. Additional EU and UN variants diagnose which initial state assumption drives fit. The sharp contamination calculation strengthens the original necessary bound. Codex selected the target, transcribed the table and implemented the check. No human peer review.
