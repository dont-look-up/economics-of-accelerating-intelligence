# WP03-L · Mathematical and numerical supplement

The manuscript defines the experiments. This file collects details needed to audit global convergence, terminal bounds, the perturbation calculation and two apparent exceptions. For the independent scalar and discrete derivations see [independent.md](theory/independent.md) with [qualifications](theory/referee.md). For the finite data restrictions see [proof.md](observations/review/proof.md), the [coverage reconstruction](observations/review/coverage/) and [rational certificates](observations/seal.py). All claims below concern the specified deterministic systems.

## 1. State space and flows

Measure times in months and masses in units of employment in the original activity. Let $X$ be the sum of exposed searchers, $H$ their effective mass, $b$ the ordinary pool, $S=b+H$, $u=b-B$, $v=V-B$ and $U=u+X$. The manuscript uses $\dot A$ for the speed of the rollout. In design.md the same speed is denoted by v. It must be distinguished from the vacancy deviation here. A suffix 0 or 1 on the exposed stocks in the code identifies separated incumbents or applicants diverted from missing starts, respectively. An employed person who loses a second job enters the same group with a fresh spell. There is no mechanical multiplication of persons. At every date $X_i+y_i=\int_0^t d_i$.

Let $P_q(S,V)$ be the mean of order $-q$, $P_1=2SV/(S+V)$. A zero code selects the minimum. The match flow is $hP_q$ plus a common bonus $J=hP_q cX/(B+X)$ when applicable. The match rate per unit of effective search is $m=(hP_q+J)/S$. All capacity targets are nonnegative. At zero exposed stock, with no rollout, write their common form as $V_0(b)=(1-\beta)B+\beta R(b)$ for $R(b)=b$ or the positive solution of $R^2+bR=2Bb$. This second function is strictly increasing and lies between $b$ and $B$, as one sees by substituting each into the quadratic. Head-based tracking has the same limit as effective tracking. In the main system the target is

$$
 V_* = B+\beta(S-B)+G+L+N,\qquad
 G=\rho X^2/(B+X),\quad N=\eta\dot A/h.
$$

$L$ denotes the difference needed for either alternate linear tracking input or the increasing-cost rule. The hard-onset variant replaces $G$ by $\rho(X-B/2)_+$. All reported experiments have finitely many switching times and continuous state variables, except for the algebraic V when lag is zero. The rate switches are handled one-sidedly. The positive part is Lipschitz. On the positive domain the vector field is locally Lipschitz. At a zero worker cell its derivative is nonnegative. Since $P_q\le 2S$ for $q\ge1$, and also for the minimum, $b$ stays above $B/[2(1+c)]$. The same bound holds for $V$ by the target inequality. Each exposed stock is bounded by cumulative first arrivals. Since $\dot b\le hB$, neither $b$ nor $V$ can explode in finite time. These observations give a unique nonnegative trajectory, with strictly positive denominators. A match draws from a continual stream of positions. There is no additional stock balance for occupied positions or a budget closure for firms.

### A completed accounting identity

Set $\Gamma=S+V-2P_q(S,V)$ and $E=H-X$. Let $C$ be cumulative first arrivals to this market and $R_c$ cumulative returns to search. Initial deviations are zero. At time $t$, every integral below extends from zero to $t$. Substitute the total match flow into $\dot U$, then integrate the vacancy rule. This yields two checks on separately accumulated variables.

$$
 \int v +\tau v(t) = \beta\left(\int U+\int E\right)+\int (G+L+N)
$$

$$
 \int U =
 \frac{2[C+R_c-U(t)]/h+\int(\Gamma-2J/h-G-L-N)+\tau v(t)}{1+\beta}
 -\int E .
$$

The lag boundary has a **positive** sign in the second identity. At $\tau=0$ there is no boundary term even when the target jumps. The price of an unfinished search stock is different from the price of unfinished recruiting. In the harmonic case $\Gamma=(S-V)^2/(S+V)$. Each term is in searcher-months after scaling. A long list of accounting terms does not give independent structural shocks. Changing $\rho$ can also change $\Gamma$ and $R_c$. Paired interventions measure this total response.

## 2. Recovery in the smooth experiments

The convergence question is separate from solver accuracy. Here is an argument for every finite $q\ge1$ with the stated nonnegative parameters, $w,k>0$, $0\le\beta\le1$, finite lag and finite rollout. It covers the positive-part target, since that extra term vanishes for small $X$. After the ramp, no one enters either exposed group. Write $H_{\max}$ for a finite upper bound on $H$.

**Bounded long-run states.** If $b$ stays above $B$ for at least $\tau\log4$, then $V\ge 3B/4$. For any fixed $q$ the limit of $P_q(s,3B/4)$ as $s$ grows is $2^{1/q}3B/4$, which need not exceed $B$. For this reason use instead any $v_*$ strictly between $2^{-1/q} B$ and $B$ and time $t_*=\tau\log[B/(B-v_*)]$. During a continuous interval with $b\ge B$, this suffices for $V\ge v_*$. For all sufficiently large $b$,
$$
 P_q(b,v_*)\, b/(b+H_{\max})>B.
$$
Then $\dot b<0$. In the time before that bound applies, $b$ can rise by at most $hBt_*$. Apply this to every excursion beginning at $B$, retaining the finite value at the last switch for the first excursion. Thus $b$ is bounded, and so are the target and $V$. The bound may deteriorate with $q$. On this compact domain $m$ has a positive lower bound. Consequently $\dot X=-mH\le-\lambda X$ for some $\lambda>0$ after the ramp. The same conclusion holds if the stock has already vanished.

**Stability of the remaining block.** Put $F(b)=V_0(b)-B$ and $Q(V)=P_q(B,V)-B$. When $\tau>0$ and $\beta>0$ use
$$
 \mathcal L=\int_B^b F(s)\,ds+h\tau\int_B^V Q(s)\,ds.
$$
It is positive away from equilibrium. At $X=0$ differentiation cancels the cross terms exactly and gives
$$
 \dot{\mathcal L}=-h F(b)[P_q(b,V)-P_q(B,V)]-h (V-B)Q(V).
$$
The two products before the minus signs are nonnegative and their sum vanishes only at $b=V=B$. At $X>0$ the additional terms are bounded by a fixed constant times $X$ on the compact region. Their integral is finite. Hence the sum of the dissipative products has finite integral. It is uniformly continuous by bounded rates, and must tend to zero. Strict monotonicity gives the limit. If $\beta=0$, $v$ is an exponential filter of a decaying input and tends to zero with finite absolute integral. Apply the same argument to $(b-B)^2/2$ with the perturbation bounded by a constant times $X+|v|$. If $\tau=0$ the restored one-dimensional drift $h[B-P_q(b,V_0(b))]$ points strictly toward zero deviation, and its squared-distance calculation has perturbation of order $X$.

At equilibrium the two linear rates are the roots of $\tau s^2+(1+a\tau)s+a(1+\beta_e)=0$, $a=h/2$. Here $\beta_e=\beta$ for ordinary or head tracking and $\beta/3$ for increasing costs. They have negative real parts. At zero lag the one rate is $-a(1+\beta_e)$. Exposed search cells decay exponentially. Reemployed masses converge to the cohort totals and impose no feedback after adoption. Decaying oscillations in recruiting are possible. The system as specified has no second attracting queue size at the same fundamentals. This conclusion depends on a positive baseline, no further losses after completion and restoring entry. It gives no guarantee for other technologies, endogenous job values or continued shocks.

### Conditional tail bound in advance.h

Use $a=h/2$, $r_0=\sqrt{u^2+v^2}$, $E_0=\sqrt{u^2+a\tau v^2}$ and $N_0=E_0+256X$. Assume the exact state is nonnegative in levels, the ramp has ended and $N_0\le10^{-7}B$. For the positive lags in the code $1/16\le a\tau\le9/8$, so $r_0\le4 E_0$ and $E_0^2\le(9/8) r_0^2$. We also have $X/2\le H\le1.6X$, $q\le64$, $c\le.6$ and $\rho\le4$. Write the two rates as
$$
 \dot u=-a(u+v)+R_1,\qquad \tau\dot v=\beta_e u-v+R_2 .
$$
Sufficient bounds throughout this set are
$$
 |R_1|\le 200 h r_0^2/B+8hX,\qquad |R_2|\le 2r_0^2/B+6X,\qquad \dot X\le-.9aX.
$$
For clarity, differentiate the power mean using $p=S^{-q}/(S^{-q}+V^{-q})$. The gradient entries are $pP_q/S$ and $(1-p)P_q/V$. Its Hessian quadratic form in direction $(i,j)$ is $-(q+1)p(1-p)P_q(i/S-j/V)^2$. Within $10^{-6}B$ of the two baseline inputs this gives a second-order remainder below the first constant, even evaluating between the endpoints. Moving from $b$ to $S$ changes the match mean by at most $2H$. The allocation factor $b/S$ costs at most $2H$ more and the common bonus at most $1.2X$ in units of $h$, giving the displayed $8hX$ bound. For the increasing-cost root $R'(B)=1/3$ and $R''(s)=-8B^2/(s^2+8Bs)^{3/2}$ by differentiating $(\sqrt{s^2+8Bs}-s)/2$. Its slope is below one on the same neighborhood. The head alternative uses $X$ instead of $H$. The new-pool term is at most $4X$. Finally $m\ge.9h$ by the ratio of the smallest mean input to the largest denominator. These bounds hold throughout the stopping neighborhood.

Consequently
$$
 E_0\dot E_0 \le -.49 a r_0^2+22 a r_0 X,\quad
 \dot E_0\le-.4aE_0+88aX,\quad
 \dot N_0\le-.30 aN_0 .
$$
For the first inequality use $u^2+(1-\beta_e)uv+v^2\ge r_0^2/2$ and $402r_0/B<.01$. At $E_0=0$ use the upper right derivative of the norm or its limit along positive values. When $\tau=0$, eliminate $v$ by the target. To avoid any circular bound on $v$, expand the zero-exposure target $V_0(b)$ in $u$ alone. Its second-order error is at most $2u^2/B$ by the root curvature just computed. Moving its argument by $H$ (or $X$) then costs at most $1.6X$ by the local slope bound. The additional scale response costs at most $4X$. Then $|v|\le |u|+6X+2u^2/B$, $r_0^2\le 5u^2+108X^2$ locally, and differentiating $|u|$ gives at most $-.9a|u|+24aX$. The same $N_0$ inequality follows. In either case $N_0$ cannot escape. The absolute integral of $U$ still to come, or the sum of the absolute group integrals, is bounded by $N_0/(.30a)$. The code requires this bound below $10^{-11}$ for the inspected state. The bound is for waiting and its nonnegatively discounted counterparts. It is not a bound on every auxiliary integral or on the distance between the floating-point and exact states.

For the literal minimum with positive tracking the implemented case has unit weights and no bonus, extra roles or repeats. At zero ordinary excess its derivative is nonnegative. After the ramp $U$ falls at rate $h\min(U,v)$ with both arguments nonnegative. The lag equation gives $v(t)\ge \beta U(t)/2$ after at most $\tau\log2$ from any starting time. The remaining area is bounded by $U(\tau\log2+2/(h\beta))$ with $U$ evaluated initially. The no-tracking hard limit is deliberately outside the stopping routine.

## 3. A scalar timing test and its converse

Consider $\dot x=d-g(x)$, $g(0)=0$, $g$ Lipschitz and $g(x)\ge\kappa x$ on $[0,D]$ with $\kappa>0$. Define $F(x)=\int_0^x y/g(y)\,dy$. Compare schedules delivering a common mass $D$. A compression makes **every distance between ordered arrival quantiles** weakly shorter after any common translation. For absolutely continuous strictly increasing clocks within ramps, the derivative inequality in the [independent note](theory/independent.md) suffices. With gaps compare jump sizes too. For the following argument take finitely many continuous positive-rate pieces, pauses and optional pulses. Arbitrary peaks of the input rate give no ordering.

At each common cumulative arrival quantity $z$ write the stocks as $x_f(z)$ and $x_s(z)$. Between pauses $x_i'=1-g(x_i)t_i'$. A shorter time increment leaves a weakly larger stock by scalar comparison. At each pause a shorter application of the same declining flow preserves the order. At a pulse the state gains mass one for one. Induction gives $x_f\ge x_s$. Between arrivals the state falls. This proves peak dominance. The potential derivative integrates to
$$
 W_i=\int_0^D F'(x_i(z))\,dz .
$$
The integrand $F'(x)=x/g(x)$ is bounded on $(0,D]$, so $F$ is Lipschitz. No right derivative at zero is required. The derivative of the absolutely continuous composition with a continuous segment of the state is zero almost everywhere on its zero set. A pulse contributes the integral of $F'$ over the jump. A pause has no contribution in mass coordinates. Thus $F'$ nondecreasing suffices for weakly greater fast lifetime, and nonincreasing suffices for the reverse.

**Converse for all compressions.** Choose any $0<a_0<b_0\le D$. Deliver masses $a_0$ and $b_0-a_0$ together or with the second delayed by $\delta>0$. During the pause the state loses $\ell=g(a_0)\delta+o(\delta)$ by continuity. The first schedule's excess lifetime over the second, if these are the only two masses, is
$$
 F(b_0)-F(b_0-\ell) -F(a_0)+F(a_0-\ell).
$$
Dividing by $\delta$ gives $g(a_0)[F'(b_0)-F'(a_0)]$ in the limit. If $b_0<D$, put the remaining mass after a long pause of **equal length measured from the second arrival in each schedule**. This preserves the order on all distances. For fixed $\delta$, let that pause tend to infinity first. Exponential decay and continuity of the residual potential remove the last cohort from the difference. A strict violation of monotonicity therefore yields a finite counterexample. Pulses are dispensable. Replace both by the same sufficiently short high-rate blocks on the two clocks. Lipschitz dependence over finite intervals and the terminal potential give convergence to the two-pulse difference. If requiring continuous movement of the clock with no empty dates inside a rollout, replace a pause by assigning a vanishing common mass interval to it, moving that interval faster in the compressed clock and deducting the mass from the next block. Use a common last block only when there is residual mass. The same continuity argument applies.

Consequently greater weak lifetime under **all** such compressions is equivalent to nonincreasing $g(x)/x$ on $(0,D]$. Equality for every comparison forces linear $g$. The reverse weak inequality has the reverse characterization. The [independent proof](review-local/converse.md) sharpens this statement. For $0<a_0<b_0<D$ send the entire mass in packets $p=D-(b_0-a_0)$ and $D-p$. Vary the gap about $\int_{a_0}^{p} dz/g(z)$, so the second packet arrives to stock $a_0$. The derivative of lifetime with respect to the gap equals $-g(a_0)[F'(b_0)-F'(a_0)]$. No unused remainder or infinite gap is necessary. The same note extends the sufficiency proof by an approximation on common mass ranks to arbitrary finite positive measures of bounded time support. Neither proof covers an exogenous cap on instantaneous arrivals. With such a cap part of the state interval can become inaccessible.

Even **all** constant-speed comparisons are insufficient to establish the converse's premise. For $D=1$, take $g(x)=x/(1+x-x^{64}/32)$ and $F'(x)=1+x-x^{64}/32$. Total exits increase strictly, while the derivative of $F'$ changes sign just below one. On a unit-mass constant ramp of duration $T$ the negative derivative of completed waiting equals $\int_0^e F''(x)L(x)\,dx$ where $e$ is the stock at completion and $L(x)=\int_0^x g(z)/(1-Tg(z))^2\,dz$. Differentiate the inverse clock at fixed mass as detailed in the [proof](review-local/converse.md). If $e\le.9$, the integrand is positive on the interior. If $e>.9$, integrating the clock gives $T\le4(1-e)/e^2<1/2$ and $x^2/4\le L(x)\le2x^2$. Hence the integral is at least $e^3/12-4e^{66}/66>0$. Now deliver .996 and .004. Shortening the gap from one that leaves a stock of .992 to zero reduces the last packet's contribution, since $F'$ strictly decreases throughout $[.992,1]$. The opposite directions persist for [finite-width pulses](review-local/first/pulses.csv). Changing calendar hazards, reemployment exposure, applicant composition or a separately moving recruiting state violates the scalar restriction.

## 4. The first mechanism that separates small rollout shocks

Use the assumptions in [local-design.md](local-design.md). In the following $\Delta$ subtracts the longer-duration value from the shorter-duration value. Write $d=Dd_T$, $d_T=1/T$ on the ramp and zero elsewhere. Expand $X=D x+O(D^2)$, $U=D u_1+O(D^2)$ and $v=D v_1+O(D^2)$. The linear system is
$$
 \dot x=d_T-hx,\quad
 \dot u_1=d_T-a(u_1+v_1),\quad
 \tau\dot v_1=\beta u_1-v_1,\qquad Z=u_1-v_1 .
$$
All initial conditions vanish. Use the algebraic equation at zero lag. The expansion holds also in an integrable norm for each fixed pair of durations and bounded fixed parameters. On the ramp ordinary smooth dependence on $D$ gives remainders of order $D^2$. After the ramp the linear system is exponentially stable, including repeated roots. On a sufficiently small ball the nonlinear residual is at most a constant times the squared state. Variation of constants with a linear bound $K\exp(-\lambda t)$ and the trial bound $2KC D\exp(-\lambda t/2)$ closes by continuity for sufficiently small $D$. The integral of the squared state is then of order $D^2$. Convolution with the integrable linear propagator gives an $O(D^2)$ remainder both in supremum and integral norms. Constants need not be uniform as $T$ or $\tau$ grows.

The exact harmonic identity for the exposed group is
$$
 W_X=D/h+\int X(U-v)/(2B+U+v).
$$
Substitute the expansions in this and the market identity, using $G=\rho X^2/(B+X)$. Let $K_{ij}(T)=\int_0^\infty i(t)j(t)\,dt$ for the linear responses $i,j\in\{x,Z\}$. The expressions to the first noncancelling order are
$$
 \Delta W = \frac{D^2}{B(1+\beta)}\left(\tfrac12\Delta K_{ZZ}-\rho\Delta K_{xx}\right)+O(D^3),
 \qquad
 \Delta W_X=\frac{D^2}{2B}\Delta K_{xZ}+O(D^3).
$$
The common first-order levels are $2D/[h(1+\beta)]$ and $D/h$. Ordinary applicants thus receive **the entire first response to the scale term at second order**. The exposed group can benefit at higher orders because its own hazard then sees the additional capacity. The coefficient for the whole market vanishes at
$$
 \rho_*=\frac{\Delta K_{ZZ}}{2\Delta K_{xx}} .
$$
$K_{xx}=(hT-1+e^{-hT})/(h^3T^2)$ strictly decreases for positive $T$. With $y=hT$, the derivative sign reduces to $2-y-(y+2)e^{-y}<0$, by differentiating once and using $e^y>1+y$. No sign assumption about $\Delta K_{ZZ}$ enters this argument. A nonpositive crossing need not separate two feasible positive policies. On a zero coefficient the cubic remainder matters. At $\beta=1,\tau=0,\rho=0$ proportional tracking gives exact equality for every $D$. For fixed $\beta<1$ and zero lag, $Z$ equals $(1-\beta)$ times the response of a scalar filter of rate $a(1+\beta)$, proving a strictly positive threshold.

**Analytic evaluation.** With zero states the two transfer functions are
$$
 H_x(s)=1/(s+h),\qquad H_Z(s)=
 \frac{1+\tau s-\beta}{\tau s^2+(1+a\tau)s+a(1+\beta)} .
$$
An impulse kernel is a sum of $(c+dt)e^{pt}$, allowing conjugate or repeated roots with negative real part. Rectangular arrivals imply
$$
 K_{ij}(T)=T^{-2}\int_0^T(T-s)[C_{ij}(s)+C_{ji}(s)]\,ds,\quad
 C_{ij}(s)=\int_0^\infty k_i(t+s)k_j(t)\,dt.
$$
This follows by interchanging the absolutely integrable arrival-time and response integrals and dividing the arrival square by the sign of the time difference. For a kernel pair $(p,c,d)$ and $(q,g,j)$ put $r=-1/(p+q)$. The two moments needed are $m_0=gr+jr^2$ and $m_1=gr^2+2jr^3$. Let $I=(e^{pT}-1-pT)/p^2$. The integral for this order equals $(cI+d\partial_p I)m_0+dI m_1$. This algorithm is in [local.py](local.py). The check integrates the three state equations and all three products directly with classical fourth-order Runge–Kutta, splitting at the end of the ramp and continuing 320 months. The repeated pole stress case is $\beta=.125,\tau=4$.

At 16 steps per month one discrepancy of $1.277\times10^{-8}$ at $\beta=1,\tau=1,T=6$ failed the $10^{-8}$ criterion. The original residuals are retained for all 105 cases in first_error. At 32 steps the maximum is below $7.84\times10^{-10}$. The finite experiments use the primary nonlinear solver. Dividing a level difference by $D^2$ amplifies numerical error. The columns local_sign and finite_sign use a band of $10^{-6}$ in unscaled waiting, hence can be zero even at a large local coefficient. The 525 labels include duplicates at zero crossings. No independent-sampling interpretation applies.

## 5. Hard limits, smooth laws and the order of limits

Take equal weights, no repeats or additional role, fixed $V=B$. For finite $q$ the total excess solves $\dot U=d-g_q(U)$ with
$$
 g_q(U)=hB\{[2/(1+(1+U/B)^{-q})]^{1/q}-1\},\quad
 c_q=hB(2^{1/q}-1).
$$
This function is increasing and concave, vanishes at zero and is below $c_q$. The ratio $g_q(u)/c_q$ tends to one uniformly on $[\epsilon,D]$ for every positive $\epsilon<D$. On the ramp $0\le Dt/T-U(t)\le c_q t$. By bounded convergence the final excess is $D-Tc_q+o(c_q)$ and the area during the ramp tends to $DT/2$ at each fixed $T$. Write $F_q(x)=\int_0^x u/g_q(u)\,du$. By concavity $g_q(u)\ge ug_q(D)/D$ on $[0,D]$. Dominated convergence gives $c_q F_q(D)\to D^2/2$. Moreover,
$$
 F_q(D)-F_q(U(T))\ \longrightarrow\ DT,
$$
because over this shrinking interval the scaled integrand $c_q u/g_q(u)$ tends uniformly to $D$. Thus
$$
 W_T=F_q(D)-DT/2+o(1),\quad
 W_{T_f}-W_{T_s}\ \longrightarrow\ D(T_s-T_f)/2.
$$
The levels diverge and their ratio tends to one. Subtract the **same** $F_q(D)$ in both. Its leading order alone could not justify a finite difference. A mesh uniform in time did not resolve the thin initial region for $q=512$ through 4096. [failed_grid.csv](calculated/challenges/failed_grid.csv) preserves the discrepancy. The repaired grid uses $t_j=T(j/(NT))^2$ for $N=24,48,96$ steps per month on average, with the continuation integral evaluated by adaptive Simpson quadrature. The $24$ versus $96$ discrepancy falls below $2\times10^{-8}$ throughout. This exercise is distinct from the general C++ tail bound for $q\le64$.

For a literal minimum and fixed reserve $K>0$, $V=B+K$ and $\dot U=d-h\min(U,K)$ with baseline ordinary arrivals unchanged. If $d(1-e^{-hT})/h\le K$ there is no congestion cost beyond $D/h$. Otherwise let $s=-\log(1-hK/d)/h$. The queue grows linearly above $K$ for $T-s$ months and then drains at rate $hK$ until it is again below $K$. Integrating the triangle and the remaining exponential part gives
$$
 W_T=D/h+d(d-hK)(T-s)^2/(2hK).
$$
At $K=0$ the excess remains at $D$ permanently after completion, while each exposed person has a positive reemployment rate. All the permanent excess eventually consists of ordinary applicants as a group. Individual applicants still leave. Completed lifetimes are infinite and their difference is undefined. Subtracting **finite-window** integrals and then letting the window grow is a different operation. With a common start it gives the finite area difference between the ramps. With a common midpoint and observation through both ends it gives zero. There is no explosive response in this counterexample.

## 6. Repeated loss, staffing and ranking

At $V=S$ with ordinary weights the hazard is $h$ throughout. At adoption fraction $s$ reemployed mass then solves $y'=hTDs-(hT+r)y$ in adoption time. Set $k_0=hT+r$. Direct solution yields
$$
 y(s)=DhT\{s/k_0-(1-e^{-k_0s})/k_0^2\},\qquad
 R_c=rDhT\{1/2-1/k_0+(1-e^{-k_0})/k_0^2\}/k_0.
$$
$W=(D+R_c)/h$. At fixed positive $r$ the function $y$ increases with $T$ by scalar comparison, since $Ds-y\ge0$. Thus compression reduces repeat incidence under this clock. At fixed $T$, increasing $r$ reduces $y$ and increases $R_c=hT\int_0^1(Ds-y)ds-y(1)$. Its supremum is $DhT/2$. This explains the missing equalization in the six-month case. Under an eventual repeat probability $\pi$ per match, independent across rounds with no rollout cutoff, expected lifetime search is $D/[h(1-\pi)]$ for every schedule. The geometric_W column picks $\pi$ to reproduce the 60-month event count. This calculation requires no particular distribution of waiting *in* the job if the criterion is total undiscounted search. A common hazard $\gamma$ through date $C$ instead gives $R_c=\gamma(h\int_0^C DA-y(C))/(h+\gamma)$ by integrating $\dot y=hDA-(h+\gamma)y$. With common start this clock exposes fast reemployment earlier. Calendar comparisons are in common_clock.csv.

In the technology experiment put $c=.30$, $p=.18$, $P=1-pA$, $L=(1-cA)P^{-\epsilon}$. On a linear adoption interval the gross staffing reduction per month before clipping is
$$
 J_L=\{cP-p\epsilon(1-cA)\}P^{-1-\epsilon}/T.
$$
Its derivative with respect to $A$ is $p\epsilon[2cP-p(\epsilon+1)(1-cA)]P^{-2-\epsilon}/T$. For the simulated contractions $\epsilon=0,1,1.5$ the reduction is constant or increasing. At 2.5 it is negative throughout. These facts justify the endpoint test and the single internal switch in advance.h on this support. A new set of elasticities may need a different switch finder. The threshold on retirement flow that can absorb the entire contraction without laying anyone off is $\sup_A (J_L)_+$. The endpoint elasticity where staffing is unchanged is $\log(.70)/\log(.82)$. It differs from the local derivative threshold. At a given positive elasticity the break-even endpoint price is $.70^{1/\epsilon}$.

For a falling staffing target the baseline has $n$ ordinary replacement hires per month. The target preserves $n-\min(n,J_L)$ of them and releases $(J_L-n)_+$ incumbents. Only a share $\xi$ of forgone starts enters the search market. The complement is booked separately, without assigning it zero welfare loss. For expanding demand this branch assigns the extra employment to people outside the observed pool and records it. A combined run with $\eta>0$ additionally shifts capacity in the search market. Only if these are distinct roles can that be read as two inputs to a single experiment. The version with no capacity shift avoids this potential double count.

The ranking check in allocation.py evolves $U,X,v$ directly. A pure reordering uses $b+X$ in match volume and employer response, and divides matches proportionally to $b$ and $wX$. The equations for $U$ and $v$ then close without $w$. Uniqueness implies pathwise conservation. In the contact treatment $S=b+wX$ determines matches, with the hiring target still based on headcount. Letting employers respond to $S$ supplies the fourth case. An improved rate for an individual under any of these rules does not identify the change in the number of matches.

## 7. Certifying the selected peak and replaying the other comparisons

The ten bits 0100001101 give $D=.03,B=.12,h=.125,\beta=\tau=0,w=1,k=.5,z=.12,r=2,\rho=0,\eta=.06$. On the ramp $V=B+\eta/(hT)$. [peak_bound.py](peak_bound.py) uses intervals with scale $10^{44}$, directed integer arithmetic and a strictly positive denominator. Each step of $1/8$ month enlarges every current component of $(b,f,a,y)$ by .002 on both sides. The box must strictly contain the initial interval plus the field evaluated over the box times $[0,1/8]$. This is a sufficient no-exit test by integration up to first exit. Compute the Taylor coefficients through order 14 on the initial interval by using series products and the identity $m(S+V)=2hV$. Compute coefficient 15 on the entire box. Taylor's theorem bounds the step value. Differentiating the polynomial through degree 14 and using the interval for $15$ times coefficient 15 as the degree-14 remainder bounds the derivative on the step, by a separate application of Taylor's theorem to the derivative. Both ramp derivatives of total excess are positive on every step.

Write $p=U(T)$ and $X_T=X(T)$. At the end $a(T)<2p$. Afterwards $V=B$ and $X$ is nonincreasing. In the box $U\le p,\ a\le2p$, the match rate is at least $m_*=2hB/(2B+p)$. On the upper $a$ face,
$$
 \dot a\le z X_T-2p(z+k m_*)<0 .
$$
This last strict inequality is evaluated by directed intervals. On the upper $U$ face the effective excess is $p-a/2\ge0$, hence total matches are at least ordinary inflow. The box is invariant. The continuous maximum is therefore attained at the end of each ramp, including all future times. The disjoint intervals in [interval.csv](calculated/challenges/interval.csv) establish the sign for this fixed case. Only the arithmetic is enclosed. The selected parameters and sampling of other cases have no such guarantee.

The general solver uses the fifth-order Dormand–Prince update, with a cubic Hermite interpolant for within-step extrema. It restarts each rate at its calendar or internal switch. It inspects stock constraints and independently integrated identities at every accepted endpoint. Named cases use 1, 4, 8 and 16 subdivisions, the last for reporting. The grids begin at 4 and 8, doubling through at most 256 for uncertainty relative to the $10^{-6}$ lifetime band or for a maximum level revision above $2\times10^{-7}$. The refinement condition in experiments.py uses eight times the last contrast revision around either band edge. The disposition of each case is in precision.csv and issues.csv. This is a convergence check, not a theorem on truncation error. The time of an essentially flat maximum may be unstable. Independent 17-field reconstruction, the singular continuation checks and one interval certificate answer different numerical questions. [initial/record.md](initial/record.md) preserves aborted work, corrections and sign conventions. At the singular hard limit the general solver is deliberately bypassed.
