# Completed search time near zero displacement

The comparison keeps total first arrivals fixed and has no repeat entries, relative search preference or independently created tasks. The hiring technology is the harmonic mean times \(h\). The ordinary baseline stock and inflow are \(B\) and \(hB\). Ordinary and targeted applicants have the same hazard. Let \(h,B>0,\ 0\le\beta\le1,\ 0\le\tau<\infty,\ 0\le\rho<\infty\). Unless taking an explicit limit, durations and parameters stay fixed as displacement \(D\) falls. The initial condition is stationary. Translation on a calendar with complete undiscounted follow-up has no effect.

## An exact normalization

Write \(a=h/2,\ \epsilon=D/B,\ p=1/T\) over the rollout and zero afterwards. Use \(x=X/D,\ u=(b+X-B)/D,\ v=(V-B)/D\), all initially zero, and \(z=u-v,\ c=2+\epsilon(u+v)\). Here \(u\) is **total** excess per displaced unit. The equations become
\[
\dot x=p-hx+h\epsilon xz/c,\quad
\dot u=p-a(u+v)+a\epsilon z^2/c,\quad
\tau\dot v=\beta u-v+\rho\epsilon x^2/(1+\epsilon x).
\]
At zero delay the last equation is algebraic. Keep the same notation with subscript \(\epsilon\) on the completed quadratic terms
\[
G_\epsilon=2\int z^2/c,\qquad J_\epsilon=2\int xz/c,\qquad
H_\epsilon=\int x^2/(1+\epsilon x).
\]
All integrals are over the complete path including the tail. Denote total, target and ordinary waiting net of the stationary baseline by \(W,W_X,W_b\). Direct integration gives **exact** formulas
\[
W=\frac{2D}{h(1+\beta)}+
 \frac{D^2}{B(1+\beta)}(G_\epsilon/2-\rho H_\epsilon),\quad
W_X=\frac{D}{h}+\frac{D^2}{2B}J_\epsilon,\qquad W_b=W-W_X.
\]
These avoid subtracting two order-\(D\) levels before dividing by \(D^2\). The linear filters below supply \(G,J,H\), the limits at zero. Rates here are per month. A difference \(Q\) of quadratic coefficients gives a time contrast \(D^2Q+O(D^3)\) per unit of initial employment. It is not a percentage of a workforce.

### Why termwise integration is legitimate

At \(\epsilon=0\) the aggregate poles solve \(\tau s^2+(1+a\tau)s+a(1+\beta)=0\), or \(s=-a(1+\beta)\) when \(\tau=0\). The target pole is \(-h\). All poles are stable, including repeated ones. After eliminating a zero-delay vacancy, let the normalized state be \(y\), its linear matrix \(A\) and its drive \(e p(t)\). In any fixed bounded state ball the other terms are bounded by \(C\epsilon\|y\|^2\) for sufficiently small \(\epsilon\). This follows by keeping both denominators bounded away from zero.

The convolution kernel satisfies \(\|\exp(At)\|\le K\exp(-\lambda t)\) for suitable \(K,\lambda>0\). The linear solution has supremum at most \(K\) for the unit-mass input. On the ball of radius \(2K\) the nonlinear convolution is bounded by \(4CK^3\epsilon/\lambda\), so a first exit is impossible for small enough \(\epsilon\). Integrating the same inequality over a finite horizon bounds the state integral by \(K/\lambda+(2CK^2\epsilon/\lambda)\int\|y\|\). Absorb the small factor uniformly in horizon. After the ramp the derivative is bounded. Integrability implies decay, and the deviation from the linear path is \(O(\epsilon)\) in both supremum and integral norms. Therefore all three products differ from their linear limits by \(O(\epsilon)\). This argument is local in displacement and makes no uniform claim in lag or proximity to a hard capacity boundary.

## Exact linear products without root differences

For positive lag the ordered state is \((x,u,v)\), \(e=(1,1,0)^\top\), and \(A\) is the matrix in the normalized equations at \(\epsilon=0\). For no lag use \((x,u)\), \(e=(1,1)^\top\), \(v=\beta u\). Compute
\[
P=\int_0^\infty e^{As}ee^\top e^{A^\top s}ds,\qquad
AP+PA^\top+ee^\top=0 .
\]
The notation \(e^{As}\) denotes the matrix exponential, distinct from the drive vector. For positive lag set \(L=(h+a)(1+h\tau)+a\beta\). The independent entries are
\[
P_{xx}=1/(2h),\quad P_{xu}=(1+h\tau)/L,\quad P_{xv}=\beta/L,\quad
P_{uv}=\beta/[h(1+\beta)(1+a\tau)],\quad
P_{uu}=1/h-P_{uv},\quad P_{vv}=\beta P_{uv}.
\]
For no lag \(P_{ij}=1/(\lambda_i+\lambda_j)\) with rates \(h,a(1+\beta)\). All entries satisfy the identity even for a singular covariance. Splitting the two arrival times by their order gives
\[
M_T=\int y(t)y(t)^\top dt=L_TP+PL_T^\top,\qquad
L_T=(AT)^{-2}\{\exp(AT)-I-AT\}.
\]
Indeed, the later arrival in a pair leaves an impulse-product integral equal to the covariance with an additional lag exponential on one side. The area at lag \(s\in[0,T]\) has weight \((T-s)/T^2\). Contract \(M_T\) against the linear coordinates \(x,z\) to obtain \(H=\int x^2,\ J=\int xz,\ G=\int z^2\). This method uses no division by differences of poles. Computation uses 66 decimal digits with a scaled Taylor series for the exponential. Numerical and structural cases include complex roots, equal aggregate roots, an overlap with the target pole, and the joint collision \(\beta=1/3,\tau=8/3\) when \(h=1/4\).

## When can a scale effect change the sign?

Let \(\Delta\) mean short minus long. The total and ordinary quadratic coefficients vanish respectively at
\[
\rho_*=\frac{\Delta G}{2\Delta H},\qquad
\rho_b=\frac{\Delta G-(1+\beta)\Delta J}{2\Delta H}.
\]
The slope of either coefficient in \(\rho\) is \(-\Delta H/[B(1+\beta)]<0\), since \(H=(hT-1+\exp(-hT))/(h^3T^2)\) decreases strictly. For instance, the derivative has sign \(2-hT-(2+hT)\exp(-hT)<0\). The target coefficient \(\Delta J/(2B)\) does not depend on \(\rho\). Thus all of the scale effect on the quadratic term accrues to the ordinary pool. A negative \(\rho_b\) lies outside the allowed parameter set. A vanishing quadratic prediction supplies no finite-shock sign.

Here are two analytical checks on delay.

1. **Integer duration ratios.** A uniform arrival stream on \(nT\) is the average of \(n\) time shifts of a stream on \(T\). In squared Fourier amplitude its multiplier is at most one and strictly below one away from the discrete alignment frequencies. The transfer from arrivals to \(z\) is \((1-\beta+\tau s)/Q(s)\), \(Q(s)=\tau s^2+(1+a\tau)s+a(1+\beta)\). Thus \(\Delta G>0\) unless \(\beta=1,\tau=0\). The real cross kernel for \(J\), on denominator \((\omega^2+h^2)|Q(i\omega)|^2\), has numerator
\[
ha(1-\beta^2)+(1-\beta+2a^2\tau^2)\omega^2+\tau^2\omega^4 .
\]
It too implies strict positivity of \(\Delta J\) outside that one exception. At \(\beta=1,\tau>0\) the numerator of the kernel for \(G-2J\) simplifies to \(-\tau^2\omega^4\), so ordinary applicants gain under the faster rollout at second order even at zero scale. These arguments cover three of the four design pairs. They do not order arbitrary noninteger durations by a frequency-by-frequency inequality. The 24 versus 60 case is evaluated by the matrix formula.

2. **No universal positive lower bound.** Hold \(\beta=1,\tau>0\) and compare \(T,nT\) for a fixed \(n>1\). The output \(z_T\) is \((r(t)-r(t-T))/T\) for the causal response with transform \(1/[s^2+(a+1/\tau)s+h/\tau]\). Its impulse energy is \(\tau^2/[2h(1+a\tau)]\), by integrating the homogeneous second-order equation against \(r\) and \(r'\) with \(r(0)=0,r'(0+)=1\). Exponential decay makes the lag-\(T\) cross term vanish. Hence
\[
 \rho_*(T,nT)\sim \frac{h\tau^2}{2(1+a\tau)}(1+1/n)\frac1T .
\]
Even a fixed positive delay therefore gives no positive floor across arbitrarily slow rollouts. At fixed \(\beta<1\), the nonzero direct-current gain of the \(z\) filter instead gives the long-ramp limit \(2[(1-\beta)/(1+\beta)]^2\). An exponentially decaying impulse produces energy equal to squared integrated response divided by \(T\), up to \(O(T^{-2})\), by the triangular-weight integral above.

At \(\beta=1\) and fixed durations, \(z_T/\tau\) tends in squared-integral norm to \(p-hx\) as \(\tau\downarrow0\). In the frequency domain the multiplier \(i\omega/Q(i\omega)\) is bounded by \(1/(1+a\tau)\) and converges to \(i\omega/(i\omega+h)\). Thus \(G/\tau^2\to1/T-h^2H\), using \(\int xp=hH\). The limit of \(\rho_*/\tau^2\) for 12 and 60 months is 0.01909276522 at the design hazard. See [limit calculations](first/limits.csv).

## Nonlinear quadrature and the conditional tail

The independent direct calculation uses classical RK4 on the states and product integrals. It restarts at the ramp end. Two step doublings give successive fourth-order Richardson extrapolations. Further doubling is automatic until their absolute change is below \(2\times10^{-10}\) on all three products. Separate stock integrals check both exact identities. This is a refinement test, not a bound on floating-point error.

After the ramp choose \(P_0\) solving \(A^\top P_0+P_0 A=-I\). The target entry is \(1/(2h)\). In the \(u,v\) block the entries are \(q=(\beta-1)/[2(1+\beta)(a+1/\tau)]\) off diagonal and \((1/2+\beta q/\tau)/a,\ \tau(1/2-aq)\) on the diagonal. The no-lag block has the single entry \(1/[2a(1+\beta)]\). Let \(P_s=\operatorname{tr}P_0,\ P_i=\operatorname{tr}(P_0^{-1})\) and \(d_0\) be the terminal Euclidean state norm. Then the ellipsoid \(y^\top P_0y\le P_s d_0^2\) lies within radius \(R=\sqrt{P_sP_i}d_0\).

In that ball require \(\epsilon R\max(3,\rho)\le1/2\). Using \(x\ge0\), the nonlinear remainder has norm at most \(C\epsilon\|y\|^2\), with \(C=2h+4a+\rho/\tau\) at positive lag. At zero lag use \(|v|\le2\|y\|\) and \(C=3h+a(9+\rho)\). The code checks \(2P_s C\epsilon R\le1/2\). Then the quadratic derivative is at most \(-\|y\|^2/2\), establishing invariance. Integration bounds the remaining state norm integral by \(4P_sR\) and the squared norm integral by \(2P_s d_0^2\). Each product tail is at most \(36P_s d_0^2\). The bounds assume the inspected numerical state is exact. They do not certify the earlier numerical trajectory.
