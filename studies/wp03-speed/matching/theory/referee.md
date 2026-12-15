# WP03 · Second internal referee report

**Scope, 14 December 2026.** Review of the four sections in `work/independent-s/independent.md` and their relationship to the original T1 note. The reviewer saw both proofs and the prior script before writing a separate implementation. This is AI-assisted mathematical review with independently implemented numerical checks, neither blind nor human peer review.

**Verdict.** Retain both comparison theorems with the qualifications below. The constant-hazard peak formula needs a constant-inflow qualifier. Avoid extending the continuous derivative condition to clocks with jumps. Neither defect overturns the main comparison on its intended domain.

## R2.1 · Discrete lifetime, any pair of integer lengths — pass

Write $R^j$ for composition. The radial bound implies $R(0)=0$, preservation of the state interval along feasible schedules and $R^j(x)\le r^j x$. It is not a two-point contraction. Every schedule has $W\le D/(1-r)$ by summing the linear majorant. Composition with a nondecreasing map of matching curvature preserves curvature of each iterate and hence of the finite-valued sum $V$. No differentiability or continuity is needed, even for an admissible jump at the right endpoint under convexity.

For a finite cutoff $T$ one has exactly

$$
\sum_{t=1}^T [V(x_t)-V(R(x_{t-1}))]=\sum_{t=1}^T x_t+V(R(x_T)).
$$

This follows by subtracting and adding $V(R(x_t))$. Once all arrivals have occurred, the boundary term is precisely the remaining tail. The all-time expression in the manuscript is correct. The monotonicity of the finite difference $V(y+a)-V(y)$ follows by the convex four-point inequality, including overlapping intervals. Under convexity inserting a gap reduces each subsequent pre-arrival stock, hence its incremental cost. Under concavity the direction reverses. This argument compares corresponding arrivals rather than matching clock dates, a distinction needed for nonstationary laws.

The subset mixture has exactly the desired uniform mean. Jensen holds on the convex simplex of feasible inflows by induction in calendar time. It does not require the longer duration to be a multiple of the shorter. For strict curvature on the full domain and $1\le n<m$, the date-two stock produces a strict gap because the date-one stock takes both zero and $D/n$ with positive probabilities. Other dates cannot cancel it. A kink somewhere outside the realized range does not give strictness.

## R2.2 · Discrete peaks — pass

During consecutive equal inflows monotonicity makes the path nondecreasing. Gapped paths have no larger corresponding arrival stocks and can only decline between arrivals. For convex $R$, Jensen for the maximum is valid as a supremum of convex stock functionals. For concave $R$, secant slopes from any $v>u>0$ are bounded above by $R(u)/u\le r$ and below by zero. At $u=0$ the radial bound suffices directly. Hence the adjacent-duration argument is valid. In detail $z_{i+1}\le\max(0,z_i)-\delta$, and $b-(i-1)\delta\ge0$ for $i\le n+1$, yielding the induction and final comparison.

The separate proof for convex $R$ matters. One test below has upper slope 1.2 while still satisfying $R(x)\le(13/15)x$ on the unit interval. The adjacent-duration estimate cannot simply be transplanted to that map. The mixed-curvature 1-Lipschitz remark should explicitly retain $R(0)=0$, nonnegativity and the common stationary timing convention.

## R2.3 · Calendar examples — pass

With a single nonzero coefficient at $j$, the only additional term is $d_{j-1}/2$. For the stated dates, exact fast-minus-slow values are $1/300$ and $-1/1200$. The high-persistence interval gives peaks 0.0083333333 (fast) and 0.0357203099 (slow), reversing the stationary ranking. The series representation with general $r_t$ is valid as a nonnegative extended sum. To claim finite weights for all dates, restate $0\le r_t\le r<1$ or require summable survival. Merely requiring every $r_t<1$ is insufficient. For example $r_t=t/(t+1)$ gives harmonic tails. Perturbing zeros to a small positive coefficient is legitimate by continuity under a uniform geometric majorant.

## R2.4 · Continuous rates, nonsmooth laws and discontinuities — pass with explicit domain

State the common zero initial condition in the continuous section. Require each positive-rate support to be a single bounded interval, with the rate between positive finite bounds almost everywhere there. Leading and trailing idle intervals can be removed. The cumulative arrivals restricted to that active interval and its inverse are bi-Lipschitz. Endpoint assignments and jumps of the entry rate on a null set are irrelevant. Interpret the ODE as an absolutely continuous integral solution, not a classical derivative equality at jumps. On $[0,D]$, use $\kappa x\le g(x)\le Lx$ with finite Lipschitz constant $L$. This gives nonnegative states bounded by cumulative arrivals and strict positivity after entry begins, for instance by comparison with the solution of $x'=a-Lx$.

Neither monotonicity nor differentiability of $g$ is needed for the quantile argument. For $Y=(X_s-X_f)_+$ the chain rule gives $Y'\le L t_s' Y$ almost everywhere. On the positive set, subtract the two equations and use $g(X_f)(t_f'-t_s')\le0$. On the zero set an absolutely continuous function has derivative zero almost everywhere there. Gronwall with $Y(0)=0$ yields the order. The peak comparison follows by taking suprema over equal mass, including endpoints, and by decay outside the active interval. This proof allows kinks in $g$, and even decreasing pieces of aggregate exits. A discontinuous exit law violates the hypotheses and requires a separate well-posedness analysis.

The potential integrand $x/g(x)$ is bounded between $1/L$ and $1/\kappa$ for $x>0$. Assign any bounded value at zero. The potential is Lipschitz and differentiable at every positive state. Its time derivative there is $a x/g(x)-x$. At zero the composition is absolutely continuous and has derivative zero almost everywhere on the zero set. Integrate and use exponential tail decay. This gives the claimed identity without presuming differentiability of the potential at zero. The example $g(x)=x(1+e^{-40x})$ has second derivative $40e^{-40x}(40x-2)$, so the interior sign change requires $D>0.05$ as in the pilot.

## R2.5 · Two repairs and a useful boundary example

**Peak formula.** Constant hazard alone implies $W=D/\lambda$. For arbitrary variable inflow, $P=\sup_t\int_0^t e^{-\lambda(t-s)}a(s)\,ds$. Only for uniform inflow $D/T$ on a single interval does this specialize to the stated $D(1-e^{-\lambda T})/(\lambda T)$ as a general formula. Set $D=1$, $T=1/3$, $\lambda=1$ and use rate 2 for 1/4, then 6 for 1/12. The peak is 0.886759720 versus 0.850406068 for uniform rate 3. Replace the sentence with two separate claims. Likewise the conversion $-\log(1-p)$ is finite and positive for $0<p<1$. The discrete endpoint $p=1$ has no finite hazard equivalent.

**Broken ramps.** The derivative condition alone ignores atoms of waiting time in an inverse arrival clock. Under $g=x+x^2$, $D=1$, compare a constant rate 6 for 1/6 with rate 12 for 1/24, a two-unit gap and then another 1/24 at 12. The latter inverse clock has derivative 1/12 almost everywhere, yet its peak falls from 0.876774 to 0.529889 and its lifetime burden rises from 0.706497 to 0.798623. The jump of two at mass 1/2 causes the reversal. The existing positive-rate assumption excludes this if “ramp” means one interval. Say so explicitly. For finitely many internal gaps a sufficient alternative is the same derivative inequality on continuous pieces and a weakly shorter fast gap at every matched mass, treating absent gaps as zero. Across a gap, scalar uniqueness preserves initial ordering and a longer wait lowers stock. Apply the comparison successively on the finitely many pieces. No general singular-clock theorem is asserted.

**Maximum speed.** Still with $g=x+x^2$, a contiguous 0.01 mass arriving at rate 12 followed by 0.99 at rate 2 yields peak 0.698906 and burden 0.730275. Both rankings reverse relative to uniform rate 6. This confirms that comparing maximum speeds alone is insufficient even when both supports are intervals.

## R2.6 · Euler statement — pass with timing detail

For $0<\Delta<1/L$, $R_\Delta(x)=x-\Delta g(x)$ is nondecreasing with radial bound $(1-\kappa\Delta)x$. Use exact bin masses $\int_{t_{j-1}}^{t_j}a(s)ds$ or aligned constant bins with a consistent one-sided convention at jumps. The former avoids quadrature ambiguity and exact-mass discrepancies. On a fixed horizon the solution is Lipschitz in time with constant $M\le\|a\|_\infty+LD$. The local exit-integration error is at most $LM\Delta^2/2$. Propagating by $1+L\Delta$ gives global $O(\Delta)$, also for the stock integral. After the ramp, the exact tail is at most $x(T)/\kappa$ and the discrete tail from its terminal state $x_N$ is at most $x_N/\kappa$. Extend the common finite horizon well into decay before bounding tails so both become uniformly small. Convergence follows. This does not imply equality of continuous and mandatory-month models.

## Reproduction

Run `python3 audit.py` from this folder. [Saved output](checks.txt). All examples are mathematical checks with synthetic parameters. The script imports only Python standard-library components. It checks all 4,005 pairs of durations 1–90 for each of three laws using rational arithmetic and exact geometric tails. At $D=1$ the laws are $\max(x/5,6x/5-1/3)$, $\min(4x/5,x/5+1/5)$, and $x/4$ except at one, where it jumps to $3/4$. The calendar checks also use rational arithmetic.

For the variable-rate tests, within each constant-rate segment solve $x'=a-x-x^2$ by $r=(\sqrt{1+4a}-1)/2$ and $z=(x-r)/(x+r+1)$. Then $z(t)=z(0)e^{-(2r+1)t}$, with segment burden $rt+\log[(1-z(t))/(1-z(0))]$ and exact continuation tail $\log(1+x)$. This calculation uses floating point evaluation of closed forms, without time discretization. The matched half-mass variable ramps with rates (2,6) and (6,12) satisfy the intended compression. The peak rises from 0.838353 to 0.922962 and lifetime falls from 0.718691 to 0.703247, consistent with rising per-capita exits. These checks illustrate rather than establish the proofs.
