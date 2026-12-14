# WP02-P · Checks and objections

[Independent implementation](audit.py) and [audit](review.md). A separate internal AI calculation read the design and original provider data before the main analysis. Both calculations share provider files and model environment. Regression constants were added after seeing results. No human peer review.

|Objection|What survived|
|---|---|
|A decline in software might simply reflect the general cycle.|Both national and occupational comparisons are provided. Relative changes need not purge a differential tech cycle. Hiring Lab's [2025 presentation, slide 26](https://www.hiringlab.org/wp-content/uploads/2025/09/Adapting-to-Uncertainty-Dr-Svenja-Gudell.pdf#page=26) already describes a tech peak. Evidence here concerns the exact timing contrasts and their limits.|
|Installation is a bad counterfactual.|We use no causal control. The mean sign persists with production and construction and their country omissions. UK signs differ with both alternatives. Driving lacks full coverage and is fragile.|
|Seasonal adjustments can yield impossible posting counts.|The series are indices. Flagged nonpositive days are stored and their months are not logged. Subsamples by weekday yield similar results. Overlap, revisions and dependence still invalidate naive daily inference.|
|Changing the start can change the conclusion.|Yes. Over Q3 2023–26 the relative increase reflects faster comparator contraction. All annual comparisons and every six-month rolling contrast are retained. The absence of parallel trends is part of the result.|
|Vacancy filling and platform market share are missing.|An unrestricted advertising-to-hiring factor permits both signs. The immediate and delayed factors are bounded only in explicit scenarios. With independent lags the pre-period change can take either sign even if relative advertising per hire is fixed. This cannot alter the timing of the observed advertisements themselves.|
|The interval appears to contain zero even for discrete lags.|Taking only lower and upper endpoints would give a false positive for exact equality. The final implementation searches sums over the discrete support. A sign-straddling example tests the distinction.|
|National keyword growth is a useful treatment measure.|The Canadian disclosure check, added after inspection, is a concrete violation. A recruitment tool and a required applicant skill can trigger similar text. Do not assign national keyword shares to individual occupations.|
|Personal first-job data are absent.|Age, experience, prior employment and actual spells require other evidence. The measured result concerns postings only. Selection into platform coverage remains unquantified.|

Open checks include out-of-vintage replication, stable employer identifiers, task-level classifications and direct gross hires in exchangeable populations. None can be supplied by treating six countries as independent trials.
