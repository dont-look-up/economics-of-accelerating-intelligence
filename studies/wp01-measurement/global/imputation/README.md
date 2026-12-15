# Earlier regional imputations and later repeated paths

**G5 · post-analysis verification, 14 December 2026.** The prior protocols and results already identified six groups with identical displayed values. Section 2.4 of Misra et al. (2025) names the eight East African jurisdictions. During the article review we examined the individual markers in the older paper's appendix. This additional exercise followed the discovery of the repeated groups and the disclosure calculations. It supplies an earlier documented classification, with no out-of-sample claim.

## Evidence

Amit Misra, Jane Wang, Scott McCullers, Kevin White and Juan Lavista Ferres. [Measuring AI Diffusion](https://arxiv.org/pdf/2511.02781v1#page=14), arXiv:2511.02781v1, 4 November 2025. [Method](https://arxiv.org/pdf/2511.02781v1#page=5) and Table 2, pp. 14–18. This is vendor research. Accessed 14 December 2026. The dagger footnote on p. 18 marks regional imputation for insufficient telemetry. We transcribed the identifiers of the marked jurisdictions and the six distinct estimates in the AI User Share column, grouped by printed page and value in [flags.csv](flags.csv). We did not use the adjacent connected-population measure. Table 2 is the historical table. We do not redistribute the report or infer a data license for it. The release CSV has its own [terms](../../../../shared/data/MS-LICENSE.md).

Read across the page break when checking the heading. Include the Central African Republic as one row, using COG for Congo and COD for Congo (DRC). Use GUF for French Guiana. Verify 2, 11, 9, 8 and 6 coded entries on pp. 14–18 respectively by checking the actual page divisions in flags.csv. A second input path can be checked manually at the [HTML table](https://arxiv.org/html/2511.02781v1), subject to conversion differences.

The code groups all 147 later CSV rows by their four reported percentages, independently of the study's group identifiers. The 36 labels with a repeat are exactly the 36 marked in the earlier table. Even the partition by the earlier point estimate agrees. Each marked label's later H1 2025 value differs by at most 0.05 points from the older display. This is a tolerance check. Exact half-tenth ties do not reveal an underlying rounding rule. These comparisons share a provider, source observations and history. They are not independent validation of a national estimate. Coverage by variable and tail in [overlap.csv](overlap.csv) uses only labels with that weight. Its denominator concerns the stated group, not the world. Nominal GDP is in current 2024 US dollars. Employment uses only available area weights.

## Extra joint sensitivity

The earlier designs kept display and within-group uncertainty separate. After inspecting both, we asked whether an apparently robust sign survives both at once. For the six fixed blocks use the two-point deviation cap and no new releases. Allow each reported reference level to move separately at each date, with a common shift across labels inside a block. Each candidate group has at most one sign of nonzero target coefficient. Perturbations never reach the physical endpoints in this check. Consequently, a common date-specific bound e1 and e2 adds exactly 2(e1+e2) to each half-width. This is a worst case with different signs across blocks. The [program](../figure_data.py) independently optimizes levels with the original allocation solver for every case and compares them to the zero-budget diameter argument.

From the global directory, use Python 3.10+ without optimization.

    mkdir -p build
    python3 -B imputation/compare.py > build/overlap.csv
    cmp imputation/overlap.csv build/overlap.csv
    python3 -B figure_data.py --out build/display
    diff -r display build/display

The parent unit tests use temporary directories instead. No broader definition of technical capability, coverage of products, sample precision or data quality follows from this arithmetic.
