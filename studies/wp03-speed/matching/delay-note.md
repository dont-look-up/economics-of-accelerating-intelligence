# WP03-L · Does a slower hiring response always raise the cutoff?

Analytical extension after the original finite grid. [Design](delay-design.md). The only estimand here is the **local threshold** from §4 of [methods.md](methods.md). The full loss at a fixed nonzero mass also depends on higher-order terms. Even at quadratic order, comparing values across tracking rules involves a factor $1/(1+\beta)$.

## A time unit and a spectrum

Write $a=h/2$, $p=a\tau$, $y=(\omega/a)^2$ and $b=\beta$. Use the Fourier transform at angular frequency $\omega$. For either input let $\mu$ be its first-arrival law normalized to unit mass, nonnegative with bounded support. For a comparison let $w=|\widehat\mu_f|^2-|\widehat\mu_s|^2$, $H_x=1/(h+i\omega)$, and $H_Z$ the imbalance filter of methods §4. Then
$$
  2\rho_*=\frac{\int w |H_x|^2 R_p\,d\omega}{\int w|H_x|^2\,d\omega},
  \qquad
  R_p=\frac{|H_Z|^2}{|H_x|^2}
  =\frac{(4+y)[(1-b)^2+p^2 y]}
    {(1+b)^2+(1-2pb)y+p^2 y(1+y)} .
$$
For a strict compression in the sense of the manuscript, the denominator is positive. In fact the inverse transform of $|H_x|^2$ is $\exp(-h|t|)/(2h)$. Its integral over differences of independent draws equals the average of a strictly decreasing function of the pairwise distances in mass ranks. Here and below strictness means a strict inequality on a positive measure of rank pairs. The transfer functions are those of the linearized system. The formula follows from the Fourier norm identity or from integrating the impulse autocorrelation against the pair of arrival times. These operations are valid for finite input measures by integrability of the squared responses.

With integer duration ratio, the longer uniform input is a mixture of translates of the shorter one. More generally suppose the slower input is the convolution of the faster input with a nontrivial law on time shifts. Then $w\ge0$, positive on a set of positive measure. This last sufficient condition does not require rank compression. The sign of the derivative of $R_p$ for positive $y,b,p$ is the sign of
$$
 (1-b)^2+p[4+(2-b)y]-p^2y .
$$
It follows by expanding the quotient derivative, cancelling the common positive $2b(4+y)y$ and the squared denominator. Hence $\rho_*$ is strictly increasing on $0\le p\le2-b$ for any such ordered pair with $b>0$. At $b=1$ the derivative is zero at the left endpoint only in this range. Pointwise monotonicity suffices and does not require exchanging a derivative and the integral. The published first grid is entirely inside this region.

## Why the apparent monotonicity cannot persist

The fixed posting comparison $b=0$ has $R_\infty=(4+y)/(1+y)$ at any delay. At positive tracking and fixed nonzero frequency it is the limit as $p\to\infty$. Denote that threshold by $\rho_\infty$. Subtraction gives
$$
 R_p-R_\infty=
 \frac{b(4+y)[(2p-2+b)y-4]}
 {(1+y)\{(1+b)^2+(1-2pb)y+p^2y(1+y)\}} .
$$
For $p\ge4$ the brace is at least $1+p^2y(1+y)/2$. For fixed positive $y$, $p(R_p-R_\infty)\to 2b(4+y)/(1+y)^2$. The apparent nonuniformity near zero frequency matters. Since $|\widehat\mu|^2$ is the expectation of the cosine of $\omega$ times the difference in two independent arrival times, $|w|\le C\min(y,1)$. This makes $w|H_x|^2p(R_p-R_\infty)$ dominated by an integrable function. At $y\le1$ the potentially large term is bounded by a constant times $py/(1+p^2y/2)$ and the others are bounded. At $y\ge1$ the product is $O(y^{-2})$ uniformly for $p\ge4$. The limit may therefore be integrated.

Write $\Delta$ for the difference of expectations under $\mu_f\otimes\mu_f$ and $\mu_s\otimes\mu_s$ and $d$ for the absolute separation of two times. The inverse transform of $2b/[a^2(1+y)^2]$ is $b(1+a|t|)\exp(-a|t|)/(2a)$, obtained by differentiating the exponential transform with respect to $a$. With $\Delta K_{xx}=\Delta \mathbb E[\exp(-hd)]/(2h)$ this yields
$$
 \rho_\infty=\frac{\Delta\mathbb E[\exp(-ad)]}{4a\Delta K_{xx}},\qquad
 \rho_*(p)=\rho_\infty+
 \frac{b\,\Delta\mathbb E[(1+ad)\exp(-ad)]}{4ap\Delta K_{xx}}+o(p^{-1}).
$$
Both functions of distance are strictly decreasing for positive distance. Thus under any strict compression the first correction is positive when $b>0$. Under a convolution spread it is also positive, directly by the spectrum. The limit is approached **from above**. For the spread ordering $\rho_*(0)<\rho_\infty$ by the pointwise kernel comparison. Continuity then gives an interior maximum and a range of $\rho$ for which the leading timing effect is negative at a short lag, positive at an intermediate lag and negative again at a sufficiently long lag. Uniqueness of any turning point is unnecessary and has not been established. If $b=0$ all thresholds are independent of lag.

This result is about a pairwise timing difference. The limit frequency of zero cannot be removed separately from the two area levels without care. Time spent waiting before and after final adoption is included for every finite lag. A permanently frozen budget and waiting an arbitrarily long time for a previously promised adjustment are different experiments.

## Extending duration at the same time

Let $T_s=nT_f$, $n>1$ real. Set $\tau=kT_f$ for $k>0$ and let $T_f$ tend to infinity. With rescaled frequency $v=T_f\omega$, $|H_x|^2$ tends to $h^{-2}$ and
$$
 |H_Z|^2\longrightarrow a^{-2}
 \left(1-\frac{4b}{(1+b)^2+k^2 v^2}\right).
$$
As $p\to\infty$, the bound on the brace above controls the frequency response uniformly. The rescaled squared transform of a uniform density on an interval of length $L$ is at most $\min(1,4/(Lv)^2)$, an integrable envelope. Thus the limiting calculation is valid for noninteger ratios too. If $R(u)=2(u-1+e^{-u})/u^2$, the expectation of $e^{-u d}$ under two independent unit uniforms, inversion of the second kernel gives, with $z=(1+b)/k$,
$$
 \lim\rho_*(k)=2\left[1-
 \frac{2b}{k(1+b)}\,\frac{R(z)-R(nz)}{1-1/n}
 \right].
$$
For $b>0$ this limit is strictly increasing in $k$. Indeed $z[R(z)-R(nz)]=2[f(z)-f(nz)/n]$ where $f(z)=1-\int_0^1e^{-zs}ds$. The derivative $f'$ is strictly decreasing, which gives the claim. The two endpoint values are $2[(1-b)/(1+b)]^2$ and $2$. For fixed finite $\tau$ the first also follows by evaluating the zero-frequency gain as durations grow. Taking $\tau\to\infty$ first at fixed durations instead gives $\rho_\infty$, which tends to $2$ as the durations grow.

So two apparently natural claims concern different objects. Slowing the vacancy response at fixed durations must eventually violate the monotone ordering in the shift-mixture comparison. At long durations the limiting threshold increases with the delay measured as a fraction of the short duration. The finite-duration excess over the frozen threshold then vanishes.

## Independent algorithms within the lead implementation

For a uniform ramp of length $T$, the two expectations in the first correction use $R(u)$ and $3R(u)-2(1-e^{-u})/u$ at $u=aT$. The latter is $R-uR'$. These are compared with delayed calculations without imposing the limit. The first solution uses the repeated and complex poles in [local.py](local.py). The second in [delay.py](delay.py) writes the linear system in $U,v$ deviations as a matrix $M$ with rows $(-a,-a)$ and $(b/\tau,-1/\tau)$. The unit impulse enters component one. The integral $G=\int_0^\infty e^{Mt}e_1e_1^\top e^{M^\top t}\,dt$ satisfies $MG+GM^\top=-e_1e_1^\top$ with entries
$$
 G_{12}=b/[2a(1+b)(1+p)],\quad G_{11}=1/(2a)-G_{12},\quad G_{22}=bG_{12}.
$$
With $c=(1,-1)$, the ramp imbalance energy is $2c L G c^\top$ where $L=\int_0^1(1-r)e^{MTr}dr$. A Taylor expansion after scaling the maximum entry below .0625, followed by exact doubling recursions at 47 decimal digits, avoids roots. For $E=e^{MT}$ and $J=\int_0^1 e^{MTr}dr$, doubling maps $(E,J,L)$ to $(E^2,(I+E)J/2,[(I+E)L+J]/4)$. These follow by splitting the integrals in two. No truncation or rounding interval proof is claimed. The two programs share the model and the same implementer. The accompanying review is a separate reconstruction.
