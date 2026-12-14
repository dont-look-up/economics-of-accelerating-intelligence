# Can the pooled transitions reproduce the status of displaced workers?

*WP03-C external target check · 14 December 2026 · exploratory.*

A common limitation of a forecast check is that it asks whether aggregate rates can predict other aggregate rates. Here we transport the monthly transition model to a different target. **For long-tenured US workers displaced in 2021–23, the joint prediction assuming immediate unemployment misses their January 2024 status distribution by at least 15.54 percentage points in total variation, even with arbitrary unemployment entry dates within the loss window.** If direct job-to-job entry is allowed, some mixture fits the aggregate. The aggregate discrepancy therefore cannot isolate a failure of the transition matrix.

## Target and identifying restriction

[US Bureau of Labor Statistics, 29 August 2024, Table 1](https://www.bls.gov/news.release/archives/disp_08292024.htm) reports current labor force status among workers aged 20 or older who lost or left a job held for at least three years after closures or moves, insufficient work or abolition of a position or shift. The 2.578 million weighted total divides into 65.7% employed (E), 16.1% unemployed (U) and 18.2% outside the labor force (N). These percentages all use the displaced population as denominator. The 16.1% figure is not the unemployment rate within the labor force. Current employment does not identify whether someone ever worked again. A respondent could have returned to work and subsequently lost that job.

For loss month m in January 2021 through December 2023, let the row vector

    x_m = e_U P_(m+1) … P_(January 2024)

be employment, unemployment and nonparticipation probabilities. Use the calendar study’s destination-month kernels and continue the chain after employment. Each P normalizes the three in-universe destinations within each origin. This deliberate stress assumes workers start in U at the loss observation, then face the same calendar probabilities as everyone else in their status. The survey does not require the loss to have led to unemployment. The target was never fitted by this model. However, the supplement shares a survey infrastructure with the rates and the revised kernels include the outcome month. This is a separate-target specification check, not an independent sample or a real-time forecast.

## Unknown dates cannot remove the discrepancy

Any distribution over dates produces a convex combination of the 36 vectors. For observed composition y, minimize the total variation distance over this hull. In three categories, half the sum of absolute deviations equals their maximum because deviations sum to zero. This allows optimization on the polygon in E,U coordinates by checking membership and minimizing a piecewise linear function on each boundary segment.

A second proof avoids a polygon solver. Give E score 1, U score 0.7345524514 and N score 0. The coefficient is chosen analytically to equalize the two extreme-date scores, then all 36 dates are checked. The largest model score is 0.61981727. The measured score is 0.77526294. Differences in any score ranging from zero to one are bounded by total variation. Hence the distance is at least 0.15544567. A mixture placing 69.7551% on January 2021 and the rest on December 2023 gives (0.501554, 0.161000, 0.337446), attaining the bound. The two dates are a mathematical witness, not estimated loss frequencies.

Employment alone exceeds the model maximum by 5.41 points and nonparticipation falls below its minimum by 7.10. A joint check is stronger because the dates that bring one coordinate closest can move another away. Even if each published percentage is rounded to the nearest tenth, the minimum distance remains at least 15.49 points with kernels held fixed. This is a rounding calculation only, with no adjustment for sampling error, seasonal adjustment, revisions or panel linkage noise.

How large a share of the population would have to be exempt from the model? If fraction a can have any endpoint distribution and the remainder is in the hull, the largest possible score is 0.61981727 × (1−a) + a. Thus at least 40.89% of the mass must be unrestricted to fit the published center. The bound is attained by putting that fraction entirely in E and mixing the rest across January 2021 and December 2023 with respective weights 45.3343% and 54.6657%. This is a mathematical contamination fraction. It does not estimate direct job-to-job moves, misclassification or the fraction of people affected by AI.

## Where the stress breaks

|Observed age|U only|U or N|U or E|Any initial status|U only, next month|
|---|---:|---:|---:|---:|---:|
|20 and older|15.54|15.54|0.00|0.00|14.00|
|25–54|24.79|24.79|1.04|1.04|23.17|
|55–64|5.14|5.14|0.00|0.00|3.60|
|65 and older|13.15|0.00|13.15|0.00|13.15|

Minimum total variation in percentage points, allowing separate date mixtures by group. The age bins are secondary diagnostics. The 20–24 nonparticipation cell is a dash in Table 1 and is excluded rather than filled with zero. With age 55–64 all three componentwise predictions individually admit the targets while their joint prediction fails. Even identical-looking margins can hide a timing conflict.

Allowing immediate E restores aggregate feasibility. Allowing N alone does not. The 25–54 difference under completely flexible initial status falls to zero when first observation is delayed a month. That last exercise is vacuous: December 2023 losses can be allocated directly into the three survey-month statuses, so their hull contains the entire simplex. The flexibility of an accounting identity should not be mistaken for model validation.

## A more direct challenge to the pooled U row

[Ilg, BLS, May 2011, p. 2 and Charts 2–3](https://www.bls.gov/opub/btn/archive/how-long-before-the-unemployed-find-jobs-or-quit-looking.pdf#page=2) links unemployment duration to next-month status. For 2010 the reported chance of employment was approximately 30% among people unemployed under five weeks and 10% among those unemployed at least 27 weeks. Calendar-study pooled U-to-E fractions ranged from 15.97% to 18.14% over January 2010–January 2011, allowing for either endpoint convention. The mean is about 16.95% using 2010 destination months. A common monthly rate cannot generate both published conditional point estimates merely by reweighting those months. The original charts use unadjusted 12-month moving averages while our rates use adjusted flows. This is a diagnostic challenge to exact homogeneity and not a statistical test. It cannot distinguish duration dependence from selection by search ability or other persistent differences.

The survey comparison and duration evidence motivate an extension with competing initial destinations, stratified ages, spell duration and recent labor-force attachment. The decisive test would match exact loss dates and initial statuses to subsequent job histories. Until then, the difference between two synthetic schedules remains conditional on the specified chain. Neither the direction nor magnitude of its bias for actual AI-related job losses is identified.

## Deutsche Zusammenfassung

Die US-Erhebung erlaubt einen gemeinsamen Test für drei Zustände nach einem Arbeitsplatzverlust. Unter der Annahme, dass alle Betroffenen sofort arbeitslos werden und anschließend die allgemeinen Übergangsraten gelten, verfehlt selbst die günstigste Verteilung der Verlustmonate die beobachtete Zusammensetzung um 15,54 Prozentpunkte in der Totalvariationsdistanz. Lässt man einen unmittelbaren Übergang in Beschäftigung zu, ist die Gesamtverteilung rechnerisch erreichbar. Der Befund zeigt eine Grenze der gemeinsamen Annahmen. Wie stark die Übergangsraten allein den Vergleich schneller und langsamer Automatisierung verzerren, bleibt offen.
