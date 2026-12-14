# The Economics of Accelerating Intelligence

**Research draft · Germany, 2026–2040 · uncalibrated demonstration 01**

Can the same amount of automation cause a larger temporary employment shock simply because it arrives faster? In a benchmark with fixed re-entry probabilities, yes. It changes how many people are displaced at once, even when total time out of employment is unchanged. This is a property of the equations. No German employment effect has been estimated.

![Synthetic displacement paths](../../results/demo.svg)

## A comparison that controls for cumulative exposure

Take 100 initially employed people. Over five years 20 distinct workers experience task automation. Half of those lose their jobs. From the following month, 10% of the remaining displaced group return to work each month. These are assumptions. The slow ramp lasts months 1–48 and the fast ramp months 19–30. They share the same midpoint, endpoint coverage and integral of coverage (7.3 exposure-months per initial worker). The fast path starts later. Moving it to months 1–12 isolates a timing shift but increases cumulative exposure.

|Path|Peak (% of cohort)|Peak month|Month 6|Month 12|Month 24|Month 60|
|---|---:|---:|---:|---:|---:|---:|
|Slow|2.07|48|0.98|1.49|1.92|0.58|
|Fast|5.98|30|0|0|3.90|0.25|
|Early fast|5.98|12|3.90|5.98|1.69|0.04|

The 3.91 percentage point peak gap compares different months. At month 24 the gap is 1.99 points. At month 60 it is −0.33 points. A single terminal observation can therefore reverse the ranking.

### Why the peak rises and the lifetime total does not

For a uniform ramp of n months with total separations D and monthly re-entry probability p, the stock at the end of the ramp sums n surviving inflows. It is the peak because inflow is constant until then and zero thereafter.

$$U_{max}=\frac{D}{n}\sum_{j=0}^{n-1}(1-p)^j=\frac{D[1-(1-p)^n]}{np}.$$

For positive p the average of these decreasing survival weights falls as n increases. For p = 0 both peaks are D. Summing the recurrence through month T after all separations gives

$$\sum_{t=1}^T U_t + U_T(1-p)/p = D/p,\qquad p>0.$$

The second term is the unobserved tail. With D = 0.1 and p = 0.1 each path costs one person-month per initial worker in total. Stopping at month 60 gives 0.977 for fast and 0.947 for slow. The difference comes entirely from censoring. The benchmark cannot generate congestion, persistent scarring or endogenous instability. A next test should allow job finding to slow when many people search simultaneously and compare against this fixed-hazard null.

## Empirical guardrail

[Destatis release 444](https://www.destatis.de/DE/Presse/Pressemitteilungen/2024/11/PD24_444_52911.htm) reports enterprise AI use rising from 12% in 2023 to 20% in 2024 in the surveyed population. The denominator is firms. It cannot identify either worker exposure or separations. The numeric coincidence with the synthetic scenario carries no empirical meaning. [Transcribed observations](../../data/sources.csv).

## Reproduce

Run `make verify` in a clean checkout with Python 3.14.1, make and shasum. No external Python dependencies or network. This reruns tests and the example, then checks hashes. The 20 rows in the [sensitivity table](../../results/sensitivity.csv) cross four paths and five re-entry probabilities. See [monthly paths](../../results/monthly.csv), [run record](../../results/run.json), [protocol](../../research/protocol.md), [evidence](../../research/evidence.md), [brief](../../RESEARCH_BRIEF.md) and [status](https://github.com/dont-look-up/economics-of-accelerating-intelligence/blob/cfdc49ecb9342c254ad63d740be3403b09294736/STATUS.md).

## Kurzfassung

Im Rechenbeispiel müssen bei schneller Automatisierung mehr Menschen gleichzeitig eine Stelle finden. Bei unveränderter individueller Vermittlungschance bleibt die gesamte Zeit ohne Arbeit gleich. Entscheidend für die nächste Untersuchung ist deshalb, ob sich die Arbeitssuche verlängert, wenn viele Menschen gleichzeitig suchen. Die Zahlen sind keine Vorhersage für Deutschland.
