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

## P2–P6 · Decisions after the timing review

[Independent audit](delays/review.md) · [proofs](delays/proofs.md) · [5,067 numerical comparisons](delays/comparison.txt).

* A weak assumption about timing at each destination can implicitly use inputs more than once. The additional cohort calculation imposes conservation and changes the estimand. The return to the original monthly outcome isolates the difference, about 0.026 percentage point in the quarterly threshold.
* Opposite routing by occupation may exaggerate feasible change. We added fully common flexible movements, a separate stationary restriction and an all-share envelope. The internal reviewer also tested a distance bound for the flexible share. We include their derivation and the near-empty-window counterexample in the manuscript. The referee's thresholds at q=1 and the zero-floor bounds agree.
* Small deviations from common routing can overturn the answer when volume collapses. The [later full-law calculation](../floor-design.md) quantifies this exactly. Its floor is sensitivity input only. The test suite compares synthetic vertex solutions and boundary cases. An independent full-data reproduction of P5 is open.
* The label calculation came after reading a published appendix. It conditions on rounded aggregate counts and distinguishes uncertainty over the validation table from transport to unlabelled records. Separate integer enumerations share the same transcription. The supplementary analysis cannot invalidate the labelled estimates or reconcile every printed share. An independent labelled validation set from missing-requirement jobs would change this assessment.
* Conclusions surviving all the checks remain about relative advertising and the assumptions needed to translate it. Field validation of actual delays, survey selection, contractor flows, entrant populations and prior histories remains open. Reviewers were AI agents with access to the same work environment and data. No human referee was involved.
