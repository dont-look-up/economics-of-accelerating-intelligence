# WP03-L · Post-result mathematical review

The review found no missing stability condition in the smooth recovery argument on the stated parameter set, no reversal of the sign of the lag boundary in the accounting identity, and no gap in the selected peak verification. At the literal minimum with fixed zero spare capacity, neither completed waiting level is finite. The new [matched-reserve argument](hard-limit.md) shows why equalizing spare flow across alternatives does not equalize the comparison of fast and slow displacement. Its first correction and crossover tests were developed after the parent calculations became available.

This is a separate internal AI calculation with exposure to the parent analysis. It is distinct from earlier blind checks of other parts of the chapter. [Plan](plan.md) identifies the specific inspected versions of prose and source code. [CHAPTER.sha256](CHAPTER.sha256) fixes five tabular inputs, used for comparisons only. None of the independent engines imports the main solver.

## Replay

From the matching directory use Python 3.10 or newer with the standard library and assertions active.

```sh
python3 -B review-methods/verify.py
```

If this directory is elsewhere, pass `--chapter PATH` pointing at the matching directory. With `--without-chapter` the proof checks and independent calculations still run. The linked comparison of five chapter tables is omitted. Optional `--write PATH` exports new CSVs to a separate directory. The script also checks bytes against [checked](checked/) and verifies local checksums.

## Recovery and the accounting restriction

The three key restrictions are a positive ordinary arrival rate, vanishing displacement and repeated loss after the final ramp, and a finite smooth exponent $q\ge1$. The two cohort conservation laws directly bound the exposed stocks by cumulative displacement. Positivity of $b$ and $V$ follows by scalar comparison at $B/[2(1+c)]$ with $c$ the common efficiency coefficient. For the employer target, either reference function lies between its argument and $B$, other shifts are nonnegative in the implemented alternatives, and headcount is at least $b$. These facts prevent any singularity during the finite ramp.

Afterwards a bound on $b$ must not presume exponential recovery of exposed stocks. On any excursion $b\ge B$, recruitment targets at least $B$. Choose $v_*<B$ with $2^{1/q}v_*>B$. After $\tau\log[B/(B-v_*)]$, $V\ge v_*$. The per-ordinary-pool discharge $mb$ then exceeds $hB$ above a finite level because $P_q(b,v_*)b/(b+H_{\max})\to2^{1/q}v_*$, with $H_{\max}$ fixed by cohort size. During the initial delay $b$ can increase by no more than $hB$ times the delay. Thus every excursion has a common ceiling for each fixed specification. On this compact positive set the effective hazard and both exposed weights have strictly positive lower bounds, giving exponential decay of $X$. There is no uniform ceiling from this proof as $q$ tends to infinity.

For positive tracking and lag, differentiating the two integrals in the chapter's Lyapunov function gives cancellation of the terms $hFQ$ of opposite signs. The remaining products are nonnegative, simultaneously zero only at $(b,V)=(B,B)$. Perturbation by the exposed cells is integrable by the preceding step and local Lipschitz continuity on the compact set. Each dissipative product is uniformly continuous by bounded derivatives of the states, so finite integral forces it to vanish. With zero tracking the vacancy perturbation is integrable by convolution. With zero lag the reduced scalar drift points inward. The stable linearization of the restored subsystem ensures local exponential decay as well. This is convergence of active search and vacancies conditional on cumulative cohort sizes. Reemployment totals are fixed by those sizes. The conclusion does not select a market equilibrium under alternative employer value functions.

A direct substitution of $2P=S+V-\Gamma$ gives
$2\dot U/h=2(\dot C+\dot R_c)/h-U-(H-X)-v+\Gamma-2J/h$.
Substituting the integrated lag equation moves $+\tau v(t)$ onto the right of the completed waiting identity. A discontinuous algebraic vacancy target contributes no boundary at $\tau=0$.

## Stopping rule

[tail.csv](checked/tail.csv) checks sixteen strict rational inequalities. Use $a=h/2$, $u=b-B$, $v=V-B$, $r^2=u^2+v^2$, $E^2=u^2+a\tau v^2$, $N=E+256X$. For $N\le10^{-7}B$ and the stated positive lag range, $r\le4E$. Set $\delta=10^{-6}$. Both mean inputs lie in $B[1-\delta,1+\delta]$. The Hessian formula in the chapter bounds the quadratic Taylor remainder in units of $r^2/B$ by $65(1+\delta)/[4(1-\delta)^2]$. More than enough slack remains in the coefficient 200. Moving the first input and allocating back to ordinary workers each costs at most $2H$, and the common bonus costs at most $1.2X$ since the local mean is below $2B$. The increasing-cost response has slope $1/3$ at $B$ and $B|R''|<1$ locally. Its input change or the head alternative costs at most $1.6X$. A scale term costs at most $4X$. Thus the two residuals are bounded by $a(400r^2/B+16X)$ and $2r^2/B+6X$ as in the chapter. Minimal input divided by maximal denominator gives $m>.9h$, so $\dot X\le-.9aX$.

For positive lag,
$$
 E\dot E\le a[-r^2/2+402r^3/B+22r X].
$$
At $E=0$ the upper right derivative is at most $aX\sqrt{16^2+36/(a\tau)}\le29aX$. Elsewhere $E^2\le9r^2/8$ yields $\dot E\le-.4aE+88aX$. At zero lag first bound the target using $u$ alone and then the change in its input. The resulting $|v|\le |u|+6X+2u^2/B$ implies $r^2\le5u^2+108X^2$ by squaring with three terms. Hence
$$
 D^+|u|\le a[-|u|+2002u^2/B+22X+43200X^2/B]
 \le a[-.9|u|+24X].
$$
These cases all imply $D^+N\le-.30aN$, so the neighborhood is forward invariant and $\int (|u|+X)\le N/(.30a)$ for the remaining path. This is conditional on an exact admissible starting state. The proof gives no enclosure of numerical error in the earlier propagation or of every auxiliary integral.

**Literal minimum with positive tracking.** With unit weights and no extra shifts, $u,v$ are nonnegative, $U'=-h\min(U,v)$ after the ramp and $v(t)\ge\beta U(t)(1-e^{-t/\tau})$ by the lag convolution and monotonicity of $U$. For $0<\beta\le1$ this yields

$$
 U(t)\le U(0)\exp[-h\beta\{t-\tau(1-e^{-t/\tau})\}].
$$

Bound by $U(0)$ until $\tau$ and by $U(0)e^{-h\beta(t-\tau)}$ afterwards. The area is at most $U(0)(\tau+1/(h\beta))$, sharper than the chapter bound over its support because $h\beta\tau(1-\log2)<1$. At zero lag the exponential is exact. Either argument requires positive tracking or another spare-capacity assumption.

## Independent peak verification

The selected case has $B=.12$, $D=.03$, $h=.125$, $z=.12$, $k=.5$, $w=1$, $r=2$, and ramp vacancies $V=B+.48/T$. Put $C=(U,X,a)$, where $a$ now denotes the impaired stock. Conservation eliminates $y=dt-X$ with $d=D/T$ and gives $S=B+U-a/2$. On the ramp let $Z=S+V$, $I=d+(2/T)(dt-X)$. Then

$$
 Z C'= Z(hB+I-2hV,\ I,\ z(X-a))+2hV(V,\ -X+a/2,\ -a/2).
$$

[peaks.py](peaks.py) uses this multiplied equation in place of a series for the hazard. If the two vector factors are $F,G$, the normalized Taylor coefficient of degree $j+1$ is obtained by dividing
$(Z F)_j+2hV G_j-\sum_{i=1}^j Z_i(j+1-i)C_{j+1-i}$ by $(j+1)Z_0$. All interval operations round out to the dyadic lattice $2^{-180}$. For each step of $1/16$ month the initial enclosure enlarged by .001 must strictly contain its integrated interval field image over the step. Positivity of the denominator and this strict test guarantee no exit. Three further intersections with the image reduce the enclosing tube. The implementation tests positive $U'$ directly from the field on that tube. Taylor order 12 at the initial interval plus order 13 over the full tube encloses the endpoint by Taylor's theorem on each coordinate. Explicit time has derivative one in all coefficient computations. These choices passed on the first run.

At the switch $p=U(T)>0$, $a(T)<2p$. As $X$ cannot rise afterwards, on the face $a=2p$, $U\le p$, one has $S\le B$ and thus $m\ge h$. Therefore $\dot a\le zX_T-(2z+h)p<0$. On $U=p$, $a\le2p$, $S\ge B$, implying $\dot U\le0$. These inward or tangent conditions on the closed faces give positive invariance by local Lipschitz continuity, or by a first-exit estimate on the positive parts of the two violations. The post-ramp system keeps the physical stocks nonnegative. Both endpoint peaks are global, and the fast minus slow contrast lies between $-0.000059724870613$ and $-0.000059724870612$.

All 72 [monthly enclosures](checked/months.csv) fall inside the chapter ranges. [Peak bounds](checked/peaks.csv) include the weaker global hazard margin used by the chapter and the sharper face calculation here. This confirms the one selected case. It provides no uniform sign statement over the design grid or any actual market.

## Comparison record and limitations

The 13 printed singular cases pass the finite inequalities in [hard-limit.md](hard-limit.md). Those envelopes do not verify every digit of the numerical integrals. The first evaluation of the constant $\pi^2/12$ used an alternating 2,048-term sum, putting the limiting smooth shortfall coefficient between 3.41731854 and 3.41731954. The equivalent positive expansion in the final script narrows the interval without changing any conclusion.

For eight positive-reserve cases a separate 55-digit decimal calculation integrates each phase. On reaching $K$ at time $s$, $p=K+(d-hK)(T-s)$ and the four areas sum to
$(ds-K)/h+(p+K)[T-s+(p-K)/(hK)]/2+K/h$.
Of 58 numeric cells in [reserve_delta.csv](checked/reserve_delta.csv), one differs by more than half a unit at 12 decimal places. At $K=.00001$ the phase calculation gives 2.3997598558919044 versus the chapter's 2.399759855891 for the contrast. That difference of about $9.04\times10^{-13}$ is retained. It has no effect on the inequalities. Decimal phase comparisons are arithmetic diagnostics. The signed comparisons in [crossing.csv](checked/crossing.csv) and [uniform.csv](checked/uniform.csv) are separate exact integer and rational checks.

The first plan was locked after seeing the chapter’s numerical direction. The matched-reserve test, correction to the literal-reserve limit, dyadic endpoint refinement and sharper positive-tracking area estimate are additional internal work. No statistical uncertainty, assignment law or causal inference is supplied by any proof here.
