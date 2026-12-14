# WP01-G · Referee check on disclosure and survey claims

**Verdict, 14 December 2026.** The minimax result and the EU arithmetic reproduce. Their interpretation requires the maintained constraints and survey denominators. Internal AI review only. Before viewing the implementation and its results I read the two named designs, extracts and two supplied workbooks. I wrote [the derivation](preread.md) and computed independent disclosure and survey results. I then inspected information.py, survey.py and output tables. No production calculation was imported.

## G1 · Why the optimization works

For a fixed disclosed set let h be the difference of two feasible deviation vectors divided by twice the cap r. Then h vanishes on the disclosed set, lies in the unit box and conserves pool weight. Conversely the symmetric pair of deviations ±rh with equal starts attains any such h and agrees on every disclosed value. This uses support away from both endpoints, no monotonicity and exactly known pool weights where imposed. Consequently the largest remaining diameter is 2r times the sum of pool supports, including unrestricted absolute coefficients for the relaxed C4 group.

An alternative direct construction sets u=(1+h)/2 on the undisclosed entries. Fill half their total weight with u in [0,1], taking the largest objective coefficient per weight first and fractionally splitting the final member. A feasible exchange from lower to higher ratios proves optimality. This gives the same cost as a weighted absolute-deviation minimum. To optimize which entries to disclose, instead of evaluating every disclosure subset, commute the minimizations over the ratio threshold and the set. At a fixed threshold trim the b largest weighted absolute deviations. Some optimum threshold is a member ratio for every nonempty remainder. Enumerate these ratios, expand ties and deduplicate minimizers, then check every one of the 70,200 possible six-pool budget splits per objective/constraint pair. The comparison script also applies the direct half-weight construction to every selected and population-first plan.

**Sharper diagnostic.** Zero width requires all remaining coefficient-to-weight ratios in each constrained pool to be identical. In C4 without conservation, every remaining coefficient must be zero. Thus in each constrained group one retains the largest equal-ratio class. With equal-economy target and age conservation the minimum numbers to disclose in C1–C6 are 2, 6, 4, 1, 11, 3 respectively, totaling 27. The multiplicity at this first zero is 3×1×5×1×12×4=720. With age target and age conservation the counts are 1, 2, 1, 1, 1, 1, totaling seven, with a unique minimizing set. Both depend on maintaining conservation even when a member has zero objective weight. At r=2 pp, the initial diameters for these two objectives are 2.1524463596 and 0.2940695336 pp. The independent release.txt reports diameter **per unit r**, so double that column for this comparison.

**Information limit.** Even an adaptive deterministic agency querying exact member changes cannot improve the minimax value. Follow the branch on which every answer equals the printed pool change. Its final set admits the symmetric worst-case pair and produces the same transcript. This argument does not address expected loss, uncertain pool membership, changing tails, correlated survey errors, privacy guarantees or costs other than unit disclosure. Relaxation of C4 is a maintained worst-case outer design. It does not infer a missing demographic weight.

## G2 · Survey extraction and ranking

The EU27 Eurostat workbooks contain 27 matching country labels. Exact cell checks after normalizing Excel binary artifacts to hundredths found one enterprise total discrepancy: Netherlands 33.21 in the enterprise workbook versus the flagged text “33.2 (b)” in the other workbook, normalized to 33.20. The latter is reported to one decimal and compatible with rounding 33.21. Do not call this evidence of a true revision. Label the CSV field firms_revision as a difference between extracts. The time-series break warning remains relevant. All 27 have strictly increasing reported usage from small to medium to large firms. The spreadsheet labels establish enterprise-level shares. Exact statutory coverage and size cutoffs require external metadata beyond this check.

The three-way EU intersection excludes Cyprus, Estonia, Latvia, Luxembourg and Malta. I used centered signed-comparison scores (twice centered ascending midranks), pair-sign cosine for tau-b, and projection off the corresponding GDP-per-resident score on the same countries. Rank 1 means **lowest**. Membership in the top quarter is selected in descending order, using ISO to split a cutoff tie. On the common 22:

|Pair|Spearman|Tau-b|Discordant of 231|Top 5 overlap|GDP-rank residual correlation|
|---|---:|---:|---:|---:|---:|
|H1 vs persons|.42022|.29501|81|2|−.18490|
|H1 vs enterprises|.47261|.30736|80|2|−.31079|
|Persons vs enterprises|.72296|.58135|48|3|.29718|

For the EU27 the last raw correlation falls to .62739. This variation is sample sensitivity. Residual sign changes do not identify a causal effect. Repeating the calculations after omitting the Netherlands gives .37869, .45584 and .69828 respectively. The comparisons validate descriptive rank arithmetic conditional on the supplied 2024 GDP and Microsoft columns. I did not verify their upstream populations or extraction.

The persons workbook explicitly labels professional use conditional on use of generative tools within three months. For all ages 16–74, 32.66% times 46.13% yields 15.066058% of that population. Under nearest-hundredth rounding the interval is [15.06211875, 15.06999775] percent. This excludes survey and design uncertainty. The implied joint share is highest among ages 25–34 (26.971125%), despite the highest overall usage among 16–24 year olds. Neither product uses an employed-person denominator.

## Verification

Run the scripts from here with Python 3.10+ and the two optional arguments shown. The integration changed the default paths to this study directory and its optional build/upstream subdirectory. The upstream folder needs eu_persons.xlsx (SHA-256 4603cff6bfd7245ef4ce9206f791ff6ec138218a7f732e0055ca07ab32c3de1f) and eu_firms.xlsx (fc4590e92fcb8ff2608ee985518d3231fcbcf9a90bdbb1686948303f2099ec66). Use source workbooks only where permitted.

    python3 release_check.py PATH_TO_GLOBAL PATH_TO_UPSTREAM
    python3 survey_check.py PATH_TO_GLOBAL PATH_TO_UPSTREAM
    python3 compare.py PATH_TO_GLOBAL PATH_TO_UPSTREAM

Verified all 148 plans including tie counts, selections and comparator widths, 34 summary rows, 798 rank rows with deletion statistics, 4,654 country-pair signs and seven products with endpoint intervals. Numeric comparison tolerance 6e−11 for estimates printed to ten decimal places. For the extended sample outside the EU I used supplied CSV values rather than independently revalidating all source cells. The first comparison script trial assumed descending ranks and was corrected to ascending after checking the actual implementation; aggregate correlations and pair concordance are invariant to reversing both ranks. [Verification output](comparison.txt).
