# WP07 · When AI accelerates its own development

*Theory note 0.1 · research draft · 14 December 2026 · no empirical calibration*

**Question.** Does a two-year delay between a discovery and its use as a research tool protect against runaway growth in the same way as a constraint on computing or validation capacity? In this model both can eliminate a finite-time singularity. Their implications for long-run growth differ. The two mechanisms can also be observationally indistinguishable over an entire sample. A rapidly growing knowledge series alone gives weak grounds for selecting a mechanism.

**Scope.** The state is a stylized world stock of validated research methods in a single field, such as algorithms that help design subsequent algorithms. This is a partial-equilibrium statement about idea production. Labor substitution, the distribution of access to the frontier, prices, GDP, strategic behavior, the temperature of hardware and probabilities of AGI are outside the equations. No calendar date is implied.

## 1. Evidence and benchmark

**J95.** [Charles I. Jones, 1995, Journal of Political Economy 103(4), 759–784](https://web.stanford.edu/~chadj/JonesJPE95.pdf), p. 767, equations (7) and (8), gives knowledge growth as research labor to power λ times productivity δ divided by knowledge to power 1−φ. With constant research labor share and labor growth n, the balanced rate is λn/(1−φ). Our numerical reimplementation solves the time path using the production equation and checks the resulting rate against (8). It covers only the knowledge block. No original code or estimated parameter is reused.

**B20.** [Bloom, Jones, Van Reenen and Webb, 2020, American Economic Review 110(4), 1104–1144](https://doi.org/10.1257/aer.20180338), abstract, report substantial growth in research effort behind sustained chip density improvements. This cautions against attributing output growth to research efficiency alone. It supplies no estimate of feedback in AI research.

**BJ25.** [Benjamin Jones, 2025, NBER Working Paper 34312](https://www.nber.org/papers/w34312), abstract, highlights the share of research tasks performed by AI, productivity on those tasks and bottlenecks. We collapse these into one effective multiplier. This loses the ability to infer a specific bottleneck from measured growth. We study a restricted dynamic implication of lagged reuse. Novelty remains unverified. These sources were checked on 14 December 2026, with abstract-level scope for B20 and BJ25. This is a targeted comparison.

## 2. A nested model

Measure t in years. Let A be a positive index of validated knowledge, normalized to one through time zero. L(t)=exp(nt) is a normalized research labor input and a=λn>0. Write b=1−φ>0 for research difficulty, δ>0 for initial proportional growth per year, and x=A^b. For feedback power p≥0 and fixed reuse lag τ≥0 consider

$$
\frac{d\log A(t)}{dt}=\delta e^{at} A(t)^{-b}
\min\{A(t-\tau)^{bp}, B e^{ct}\}. \tag{1}
$$

The exogenous cap on the *multiplier per unit of effective research effort* has B≥1 and c≥0. B=∞ removes it. A fixed cap still allows expanding research inputs. The elasticity of the unconstrained multiplier with respect to reusable knowledge is bp. Consequently p compares the strength of reuse with the difficulty of discovery. The hard minimum assumes strict complementarity with validation or infrastructure. It is an assumption to challenge with smoother substitutes, not a measured engineering law.

Writing k=bδ reduces (1) to

$$
\dot x(t)=k e^{at}\min\{x(t-\tau)^p,B e^{ct}\}. \tag{2}
$$

This change of variable isolates feedback. The numerical solver instead works on log A, so the transformed solutions serve as independent checks. Positive history and monotonicity keep x≥1. For zero lag the right side is locally Lipschitz on the positive domain. For a positive lag one can integrate successively over intervals of length τ using known history.

## 3. What kinds of acceleration are possible?

**T1. Instant access and unconstrained reuse.** Let S(t)=k(exp(at)−1)/a. Separation in (2) gives x=[1+(1−p)S]^(1/(1−p)) for p≠1 while the bracket stays positive. For p=1, x=exp(S). Thus p=0 recovers J95, p<1 gives long-run log growth a/[b(1−p)], p=1 gives double exponential knowledge growth, and p>1 produces a finite singularity at

$$
T^*=a^{-1}\log\left(1+\frac{a}{k(p-1)}\right).
$$

This last conclusion uses unlimited instantaneous recycling. The date at which an equation ceases to have a finite solution has no direct economic interpretation.

**T2. A positive minimum delay eliminates every finite singularity.** With τ>0 the history is bounded on the first lag interval. If x is bounded through mτ, the next derivative is bounded by k exp(a(m+1)τ) x(mτ)^p on the entire next interval. Induction covers each finite horizon even when p>1 and B=∞. A delay distribution allowing an instantaneous component breaks this proof.

**T3. Long-run average log growth and the role of capacity.** For any fixed finite lag and finite cap,

$$
\lim_{t\to\infty}\frac{\log A(t)}{t}
=\frac{1}{b}\begin{cases}
\min\{a/(1-p),a+c\} & p<1,\\
a+c & p\geq1 .
\end{cases} \tag{3}
$$

For an uncapped positive-lag path replace a+c by infinity. Thus with p≥1 a positive lag alone leaves long-run average log growth unbounded.

*Proof.* Integrating the cap bounds the upper exponential rate of x by a+c. For p<1 monotonicity also gives x'≤k exp(at)x^p and the upper bound a/(1−p) by T1. For the lower bound start with r₀=0. Whenever liminf log x(t)/t≥r, for every ε>0 and sufficiently large t, the delayed stock is at least exp((r−ε)(t−τ)). Integrate (2) over the last unit interval. Taking logarithms, dividing by t and sending ε to zero yields a new lower bound a+min(pr,c). Iterate from r₀. For p<1 this increasing recursion converges to the lower of a/(1−p) and a+c. For p≥1 it reaches a+c for finite c and diverges otherwise. A fixed τ changes only constant factors in each finite iteration. This proves (3) and the uncapped extension on global paths. The result concerns average log growth, not convergence of its instantaneous derivative.

**T4. Identification failure.** Under B=1,c=0 every p and τ gives the same observed trajectory. With a slack cap throughout a finite sample, any higher cap gives the same sample. Even the limit in (3) can arise through different mechanisms. For example, with a=0.02 and b=0.5 both p=0.5 without a cap and p=1.25 with c=0.02 give average growth 0.08 per year when τ>0. Without observations on inputs, a flexible δ(t) can absorb the entire multiplier. Faster growth cannot by itself identify stronger feedback.

## 4. Numerical attempt to break the derivation

[Verification design](protocol.md) · [J95 checks](synthetic_jones.csv) · [48 synthetic paths, six horizons](synthetic_feedback.csv) · [code](verify.py)

Across six parameterizations, the largest error in the implied rate in the last year of a 1,000-year mathematical convergence test was 0.000000652 per year, below 0.000002. The exact finite-time solution agrees with numerical log levels within 1e−8. The 1,000-year horizon isolates the convergence result and has no forecasting role.

The table reports **synthetic log knowledge at elapsed year 25**, using 48 steps/year, p=1.25, b=0.5, δ=0.04 and a=0.02. B=1.2 except for the fixed cap (B=1) and the unconstrained column.

|Lag in years|Fixed c=0|Slow c=0.01|Fast c=0.06|Unconstrained|
|---:|---:|---:|---:|---:|
|0|1.0000|1.2513|1.4156|1.4156|
|2|1.0000|1.2319|1.3196|1.3196|
|5|1.0000|1.1956|1.2188|1.2188|

For the two-year delay, fast capacity growth and no constraint agree through year 25 yet predict respectively 0.16 and infinity for the limiting average log growth rate. To check equality analytically, delayed x is bounded by the no-delay unconstrained solution through year 25. For the latter, d log(x^p)/dt is increasing and remains below 0.06 at 25. Hence even that upper envelope stays below the fast cap. Extrapolating the lack of visible constraints would give no warning of the eventual divergence between the models.

The calculation uses explicit fourth-order Runge–Kutta within lag intervals and linear interpolation of past states. Kinks at capacity switching and interpolation limit numerical order. Among all 48 terminal comparisons the largest absolute 24-to-48-step change is 1.06e−7. This grid diagnostic cannot establish economic accuracy. A separate check verifies that integration refuses to cross the instantaneous singularity at roughly 80.47 artificial years while the five-year delay still yields finite values at year 100.

## 5. What would distinguish these mechanisms?

A useful international design would record discovery, internal validation, availability to other laboratories and first verified use in a successor project separately. Measure staff hours, inference and training compute, energy, queue time, failed runs, validation throughput and fixed-quality performance per unit cost. Compare jurisdictions with distinct infrastructure access and record transnational model reuse. Publication date can lag first internal use, so it cannot identify τ by itself.

* **Reuse hypothesis.** After a plausibly exogenous staggered release of a research tool, predeclared technically exposed tasks should show stronger gains after validation than unexposed tasks. Estimate changes in independently verified output per input, tracking abandoned projects. Evidence of improvement before access, or a tight null after adoption in demonstrably slack facilities, weakens this account.
* **Capacity hypothesis.** Where queues bind, exogenous capacity increments should raise throughput disproportionately. Compare pre-existing queues around externally scheduled capacity changes, controlling for common time shocks and site fixed effects. A tight null despite sustained queues and actual relief weakens the hard minimum. Placement responding to expected breakthroughs destroys the proposed exogeneity.
* **Input expansion.** Growth may track increased staffing and compute alone. Test forecasts from a no-feedback production equation on later research cohorts and held-out locations. Distinguish effort inputs from a binding input constraint to avoid counting the same compute twice.

A credible test needs site-level logs, adoption timing, comparable quality metrics and spillover mapping. These have not been secured. Estimate exposure before treatment, cluster at the release or infrastructure assignment level, examine anticipatory changes and cross-site contamination, and refine power and exclusion rules before estimation. Neither AI benchmark scores nor counts of papers alone identify the needed objects. Elastic R&D budgets, diffusion delays varying with the frontier, depreciation, congestion and uncertain validation outcomes remain open.

## 6. Audit and reproducibility

Run `python3 verify.py` here to recompute both CSV files in memory, compare all cells with archived values and execute five tests. Results use deterministic arithmetic. No AI adoption measurements enter. The code generated these outputs, and the same AI process derived the proofs and checked them. Independent human review remains outstanding.

|Challenge|Response and status|
|---|---|
|C1. A fixed lag is too strong.|Open. A strictly positive lower bound on reuse time is essential to T2's induction.|
|C2. The cap could just proxy for an unobserved productivity trend.|Confirmed by T4. No empirical regime classification is claimed.|
|C3. Coarse time steps could mimic slowdown.|Three grids agree to the stated tolerance for this experiment. Beyond-grid dynamics rest on the proof.|
|C4. The exercise reproduces an entire growth model.|Only J95 equation (7) and its knowledge-rate implication in (8) were reimplemented. The remaining model is an illustrative extension.|

## Kurzfassung

Verzögert sich die Wiederverwendung einer Entdeckung um eine feste Mindestzeit, kann der Wissensstand im untersuchten Modell zu keinem endlichen Zeitpunkt unendlich werden. Trotzdem kann er auf Dauer schneller als exponentiell wachsen. Begrenzt dagegen etwa die verfügbare Prüfkapazität den Produktivitätsgewinn je Forschungseinsatz auf höchstens exponentielles Wachstum, bleibt die langfristige durchschnittliche logarithmische Wachstumsrate endlich. Zwei Modellwelten können 25 Jahre lang exakt gleich verlaufen und sich danach grundlegend unterscheiden. Die Zahlen sind bewusst gewählte Rechenbeispiele. Zur Unterscheidung der Mechanismen bräuchte man unter anderem Daten über Prüfzeiten, Rechenkapazitäten und die tatsächliche Weiterverwendung von Ergebnissen.
