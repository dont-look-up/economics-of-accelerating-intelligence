# WP03 · A compression theorem for any two integer durations

**Independent theory check, 14 December 2026.** The proof and test design were developed using the protocol and the assigned problem before inspecting the study README. The comparison with T1 at the end follows that inspection. This is a separate AI derivation, not independent human review.

## 1. Stationary monthly flows

Take $x_t=R(x_{t-1})+d_t$, with $x_0=0$, $D=\sum_t d_t>0$, finite nonnegative inflows, and $0\le R(x)\le r x$ on $[0,D]$ for $0\le r<1$. Assume that $R$ is nondecreasing. Count each arrival in the period of entry before its first matching opportunity. For a uniform ramp of $n$ consecutive dates define $W_n=\sum_{t\ge1}x_t$ and $P_n=\sup_t x_t$.

**Proposition.** For any integers $1\le n<m$, convex $R$ gives $W_n\ge W_m$, and concave $R$ gives $W_n\le W_m$. Both give $P_n\ge P_m$. No divisibility condition is needed. A common time shift of either ramp is immaterial with lifetime follow-up and initial zero.

**Proof of lifetime claim.** Define the future person-months without new inflows,

$$V(x)=\sum_{j=0}^{\infty}R^{\circ j}(x).$$

The zero-fold iterate is the identity. The sum is bounded by $x/(1-r)$. Monotonicity and composition imply that every iterate inherits the same curvature, as does $V$. Since $V(x)-V(R(x))=x$, telescoping gives the exact representation

$$W(d)=\sum_t [V(y_t+d_t)-V(y_t)],\qquad y_t=R(x_{t-1}).$$

For fixed mass $a$, $V(y+a)-V(y)$ is increasing in $y$ under convexity, decreasing under concavity. Insert idle months between any two arrivals in an $n$-ramp. Since $R(x)\le x$ and $R$ preserves order, every later pre-arrival stock is weakly lower at its corresponding arrival. Thus gaps reduce lifetime under convexity and raise it under concavity.

Choose uniformly one subset of $n$ dates among $m$ and allocate $D/n$ on those dates. Its mean inflow is the $m$-ramp. As a function of the full vector of inflows, each stock, hence the lifetime sum, inherits the curvature by induction. Jensen and gap insertion therefore give

$$W_m\le E W(\text{gapped schedule})\le W_n$$

under convexity, with both inequalities reversed for concavity. For strictly curved $R$, the first inequality is strict because date-one arrivals vary, generating a strict Jensen gap at date two. Linear $R(x)=rx$ gives $W_n=D/(1-r)$ for every schedule by direct summation.

**Proof of peak claim.** During a uniform ramp the stock is nondecreasing by induction. It falls after the final arrival. Inserting gaps cannot increase the peak. With convex $R$ the maximum of the convex stock functionals remains convex, so the same averaging argument applies. With concave $R$, a maximum need not be concave. Instead compare adjacent lengths. Let $a=D/n$, $b=D/(n+1)$, $\delta=a-b=b/n$, and $X_i(c)$ be the stock after $i$ consecutive inputs of size $c$. Write $z_i=X_i(b)-X_{i-1}(a)$ for $1\le i\le n+1$. Every secant slope of $R$ on $[0,D]$ is at most $r$ by concavity and the radial bound at zero. Thus $z_1=b$ and

$$z_{i+1}\le\max(0,z_i)-\delta.$$

Inductively $z_{n+1}\le b-n\delta=0$, proving the comparison. The adjacent-length proof works for every nondecreasing 1-Lipschitz residual map, even with mixed curvature. A higher peak by itself says little about lifetime burden.

## 2. What calendar comparisons can overturn

For common linear $R_t(x)=r_t x$, one unit arriving at $s$ generates lifetime weight

$$w_s=1+\sum_{k\ge1}\prod_{i=1}^{k} r_{s+i}.$$

Consequently $W=\sum_s w_s d_s$. Fix the 12-month ramp at 25–36 and the 60-month ramp at 1–60. Set all $r_t=0$ except for one $r_j=1/2$. This gives exactly $W=D+d_{j-1}/2$. At $D=0.1$, $j=26$ yields a fast-minus-slow gap $1/300$ and $j=2$ yields $-1/1200$. The timing effect alone can give either sign. If strict monotonicity is required, continuity preserves both signs after replacing zero coefficients by sufficiently small positive values.

Even peaks can reverse. Set $r_t=0.99$ for $2\le t\le24$, zero elsewhere. The slow peak at date 24 is $(D/60)(1-0.99^{24})/0.01>D/12$, the fast peak. This example does not invalidate averaging across a portfolio of shifted schedules under common maps. It invalidates a direct two-ramp comparison without stationarity. Under stationary linear maps, finite-horizon stocks also depend on alignment. A common-start comparison stopped at month 12 has larger fast cumulative stock, while a common-end comparison stopped just before fast entry has larger slow cumulative stock.

## 3. Continuous-flow extension

Consider $\dot x=a(t)-g(x)$ with $g(0)=0$, Lipschitz $g$, and $g(x)\ge\kappa x$ for $\kappa>0$. Use bounded, piecewise continuous rates positive and bounded away from zero throughout each ramp, zero outside. Set $z=\int_0^t a(s)\,ds$ and let $t_i(z)$ denote the arrival time of mass quantile $z\in(0,D)$ in schedule $i$. A compression satisfies $t_f'(z)\le t_s'(z)$ almost everywhere, as for constant rates $D/T_f$ and $D/T_s$ with $T_f<T_s$. A higher maximum rate alone is insufficient.

The stocks at matched mass quantiles obey

$$X_i'(z)=1-g(X_i(z))t_i'(z),\qquad X_i(0)=0.$$

The fast right-hand side is at least the slow one at every common state. Scalar ODE comparison gives $X_f(z)\ge X_s(z)$, so the fast peak is weakly higher. Define the potential $V_c(x)=\int_0^x y/g(y)\,dy$. Integrating its time derivative and letting the post-ramp stock decay to zero gives

$$\int_0^\infty x_i(t)\,dt=\int_0^D \frac{X_i(z)}{g(X_i(z))}\,dz.$$

Thus a decreasing per-capita exit rate $g(x)/x$ suffices for higher fast lifetime burden, and an increasing rate gives the reverse. This condition is weaker than curvature of the aggregate flow. For example $g(x)=x(1+e^{-40x})$ has decreasing per-capita rate and changes curvature at $x=0.05$. A constant hazard $\lambda$ gives lifetime $D/\lambda$ and peak $D(1-e^{-\lambda T})/(\lambda T)$.

For an Euler approximation use step $\Delta$, inflow $a(t)\Delta$, residual $x-\Delta g(x)$ and cost $\Delta\sum x_t$. Taking $\Delta$ below the reciprocal Lipschitz constant ensures monotonicity. On each finite horizon consistency and the Lipschitz error recursion give convergence for piecewise constant ramps aligned with the grid. After inflows end both tails are bounded by the terminal stock divided by $\kappa$, yielding lifetime convergence. This extension changes the timing convention. A discrete monthly exit probability $p$ converted to a constant continuous hazard is $-\log(1-p)$ per month. Continuous lifetime $D/[-\log(1-p)]$ differs from the original mandatory-month $D/p$. A genuine fixed eligibility delay requires a separate waiting state.

## 4. Check against T1

The five-block Jensen result in the study README is sound under common calendar maps and full follow-up. Its stationary equalities are consistent with section 1. For 24 versus 60 months, ordinary disjoint tiling is unavailable. The gap insertion proof establishes the same stationary comparison there. It does not extend the gap argument to date-dependent maps. Neither proof identifies the matching function from observed baseline data. T1 uses end-of-month stocks. Our recursion counts the new arrivals before their next opportunity, producing the same discrete series.

Run the companion independent Python script to check three alternative quadratic/linear cases, every duration 1–240 and every nonempty proper subset of ten dates. It imports no production code. On $[0,0.1]$ all three maps satisfy the assumptions with $r=0.9$. Geometric tail error below $10^{-15}$ per schedule does not certify near-equalities; the analytical proof determines those.
