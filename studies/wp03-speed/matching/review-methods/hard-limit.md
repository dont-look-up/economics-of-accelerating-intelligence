# Equal spare flow can reverse the ordering of timing effects

This is an analytical extension after seeing the chapter's results. Time is in months. Accumulated waiting is in months per baseline worker. Fix $h,B,D>0$ and the durations $T_f<T_s$. Write $\Delta W=W_{T_f}-W_{T_s}$ and $L_*=D(T_s-T_f)/2$. Ordinary arrivals continue at $hB$. Search weights are equal, without further entry, return or efficiency shifts apart from a linear displacement ramp. With $d=D/T$, excess evolves as $U'=d-g(U)$ during that ramp and $U'=-g(U)$ afterwards, starting at zero.

Compare the smooth law in [section 5](../methods.md) and a literal minimum at **the same maximum excess match flow** $c$.

$$
 g_q(u)=hB\left(\left[\frac{2}{1+(1+u/B)^{-q}}\right]^{1/q}-1\right),\quad
 c=c_q=hB(2^{1/q}-1),\quad
 g_H(u)=h\min(u,K_q),\quad K_q=c_q/h .
$$

This matches the high-queue absorption limit. It leaves different local slopes at zero, $h/2$ and $h$. For every positive finite $u$ the smooth outflow is strictly smaller than its hard counterpart. Consequently each positive-duration smooth path has larger completed waiting by scalar comparison. **The ordering of the duration contrasts changes.** At $(B,h,D,T_f,T_s)=(.06,.25,.10,12,60)$ the following independent enclosures come from [crossing.csv](checked/crossing.csv).

| $q$ | Smooth contrast | Hard contrast |
| ---: | ---: | ---: |
| 1 | 0.14990 to 0.15083 | 0 |
| 2 | 0.28138 to 0.28325 | 0.06026 to 0.06088 |
| 4 | 0.66925 to 0.67424 | 0.85864 to 0.86348 |
| 8 | 1.52138 to 1.53642 | 2.18064 to 2.19583 |
| 16 | 2.07551 to 2.11699 | 2.30014 to 2.34232 |

At least one crossover lies strictly between 2 and 4. Dependence on real $q$ is continuous there by finite-time ODE dependence and continuity of the tail potential, with a uniform positive lower bound on $g(u)/u$ on that compact parameter range. The calculation does not identify the number of crossings. A separate bound below proves the hard contrast exceeds the smooth one for **all real** $q\ge32$. These are stress comparisons of two mechanisms. A common spare flow alone does not determine the timing effect.

## 1. Enclosing the finite cases

Both absorption functions are increasing in the weak sense, concave, zero at zero, and Lipschitz with constant $h$. During the ramp $r=d-g(U)>0$ since its almost-everywhere derivative lies between $-hr$ and zero while it is positive. Thus for $\delta=1/64$,

$$
 U+\delta(1-h\delta/2)r\ \le U(t+\delta)\ \le U+\delta r.
$$

The first inequality follows by integrating $r(t+s)\ge r(t)e^{-hs}\ge r(t)(1-hs)$. Both one-step maps are nondecreasing in their input because $h\delta\le1$. Iteration from zero using lower and upper states remains valid across the kink in the hard law. The potential $F(x)=\int_0^x u/g(u)\,du$ gives the completed area $W_T=\int_0^T d F'(U(t))\,dt$. Indeed $dF(U)/dt=dF'(U)-U$ during the ramp, and the remaining waiting is exactly $F(U(T))$. Concavity makes $F'$ nondecreasing. Lower left and upper right sums therefore enclose the completed integrals including the entire tail. At zero use $2/h$ and $1/h$ respectively.

[crossing.py](crossing.py) implements that argument with state mesh $2^{-112}$. At each lattice point, successive integer square roots and a direct powering check give adjacent multiples of the mesh bracketing the needed power root. Time increments, drifts and sums all use directed integer rounding. The contrast bounds above and the uniform comparison below require no floating-point solution. [matched.csv](checked/matched.csv) separately provides illustrative hard-reserve phase integrals evaluated to high precision.

## 2. Separate the common level from the timing error

Write $e=U(T)$, $\phi=g/c$, $A=\int_0^T U(t)\,dt$, $L=\int_0^T[1-\phi(U(t))]dt$, and
$E_T=W_T-F(D)+DT/2$. Then $D-e=c(T-L)$. For either law,

$$
 0\le E_T\le D L,\qquad
 0\le DL-E_T\le cTL+DT\,\frac{1-\phi(e)}{\phi(e)} . \tag{1}
$$

For the lower bound, concavity of the ramp in time gives $A\ge eT/2$. Also $D-e\le cT\phi(e)$, so $F(D)-F(e)\le (D+e)T/2$. For the upper bound put $P=DT/2-A$. The path $dt-U(t)$ has slope in $[0,c]$ and endpoint $D-e$. Its integral satisfies $(D-e)^2/(2c)\le P\le cT^2/2$. Now write

$$
 F(D)-F(e)=\frac{D^2-e^2}{2c}+R,\qquad
 0\le R\le DT\frac{1-\phi(e)}{\phi(e)}.
$$

Substitution gives $DL-E_T=P-(D-e)^2/(2c)+R$. This proves (1).

For the smooth law, put $\ell=\log 2$, $a=q\log(1+u/B)$, $J(a)=\log(1+e^{-a})$, $a_e=q\log(1+e/B)$. Here the symbol $e$ in the subscript or endpoint denotes $U(T)$, while $e^{-a}$ denotes the exponential. Then

$$
 \lambda_q(a)=1-\phi(u)=\frac{1-\exp[-J(a)/q]}{1-\exp[-\ell/q]},\qquad
 \frac{J(a)}{\ell}\le\lambda_q(a)\le
 \frac{J(a)}{\ell(1-\ell/(2q))},\qquad
 \lambda_q(a)\le2e^{-a}.
$$

The lower bound follows from concavity of $1-\exp(-x/q)$ on $[0,\ell]$. The last uses $1-2^{-1/q}\ge1/(2q)$ from the chord in $1/q$ for $q\ge1$. Changing variables on the strictly increasing ramp yields

$$
 qL=B\int_0^{a_e}\frac{\lambda_q(a)\exp(a/q)}
 {d-c[1-\lambda_q(a)]}\,da .
$$

For large $q$, $e\ge D-cT\to D$ and $d>2c$. The integrand including $B$ is bounded by $(4B/d)\exp(-a/2)$ for $q\ge2$ in that range. Dominated convergence and (1) give

$$
 \lim q E_T=\frac{BT}{\ell}\int_0^\infty J(a)\,da
 = \frac{BT\pi^2}{12\ell},\qquad
 \Delta W_q=L_*-\frac{B(T_s-T_f)\pi^2}{12\ell\,q}+o(q^{-1}). \tag{2}
$$

In particular $q[1-\phi(e)]\to0$, so the second error in (1) vanishes under this scaling. The integral $I$ is the alternating reciprocal-square sum by termwise integration with summable absolute integrals. Its value follows by separating even terms in the reciprocal-square sum. For a direct numerical check, $I=\int_0^1-\log(x)/(1+x)\,dx=\sum_{n\ge1}H_n/(n2^n)$ with $H_n=\sum_{j=1}^n1/j$. Expand $1/(1+x)$ in powers of $(1-x)/2$ and integrate each term using $\int_0^1(1-x)^{n-1}(-\log x)\,dx=H_n/n$, obtained by interchanging the two integrals in $-\log x=\int_x^1 dt/t$. The omitted sum after 84 terms is at most $2^{-84}$.

For the **level** let $b_0=4B/q$. At $u\ge b_0$, $q>2$, $\lambda_q\le 2/9$ since $(1+4/q)^q\ge9$. Below $b_0$ concavity gives $\phi(u)\ge (7/9)u/b_0$. Consequently

$$
 0\le F_q(D)-\frac{D^2}{2c_q}
 \le\frac1{c_q}\left[
 \left(\frac97-\frac12\right)b_0^2+
 \frac{18B^2}{7(q-1)(q-2)}\right]=O(q^{-1}).
$$

Indeed integrate $u(1/\phi-1)$ first up to $b_0$ and then use $(18/7)u(1+u/B)^{-q}$, extending the latter bound over the positive axis. Thus the smooth level is $D^2 q/(2hB\ell)-D^2/(4hB)-DT/2+O(q^{-1})$.

For the matched hard law $K_q\to0$ and eventually $e>K_q$. Here
$L=\int_0^{K_q}(1-u/K_q)/(d-hu)\,du=K_q/(2d)+O(K_q^2)$. The last term of (1) vanishes and $cTL=O(K_q^2)$. Thus

$$
 \Delta W_H=L_*-\frac{B(T_s-T_f)\ell}{2q}+O(q^{-2}).
$$

The ratio of the leading shortfalls is $\pi^2/[6(\log2)^2]\approx3.424$. For the chosen durations, $q(L_*-\Delta W)$ tends to 3.417319 in the smooth case and 0.998132 with matched hard reserve. At the zero-reserve literal limit the excess never drains. None of these limits of contrasts assigns a difference to two infinite lifetimes.

## 3. Uniform finite bounds

For $q>1$ and $c<d$ choose $z\ge(1+(D-cT)/B)^{-q}$. Using the preceding integral and bounds on $\lambda_q$,

$$
 \frac{B(I-z)_+}{d\ell}\le qL\le
 \frac{B[I+1/(q-1)]}{(d-c)\ell[1-\ell/(2q)]}.
$$

The missing tail of $J$ is at most $z$, and $\int_0^\infty J(a)(\exp(a/q)-1)da\le1/(q-1)$. When $2z<1$, (1) yields $qE_T\ge(D-cT)qL-qDT\,2z/(1-2z)$. Use $qE_T\le D qL$ throughout. [rate.csv](checked/rate.csv) records the resulting enclosures, using the weaker $0\le E_T\le DT$ if needed. At $q=4096$ the smooth $q(L_*-\Delta W)$ is between 3.41022 and 3.42573, consistent with the reported numerical value near 3.42133.

For every real $q\ge32$ use $\bar c\ge c_{32}$ from [bounds.py](bounds.py). Then $c_q\le\bar c$ and $qK_q\le32\bar c/h$ by convexity of $2^x$. As $D-\bar cT_s>B$, take $z=2^{-q}\le 2^{-32}$, with $qz\le32\cdot2^{-32}$. Use the lower bound for $qE_{T_s}$ and subtract the upper bound for $qE_{T_f}$ with these common restrictions. This gives
$q(L_*-\Delta W_q)>2.49542$.
For the matched hard reserve, $q(L_*-\Delta W_H)\le q E_{T_s}\le DqK_q/[2(D/T_s-\bar c)]<1.57085$. Hence $q(\Delta W_H-\Delta W_q)>0.92457$ throughout. See [uniform.csv](checked/uniform.csv) for outward bounds on these certificate constants.

The proof arithmetic uses rational numbers. The logarithm uses the first 20 terms of $2\operatorname{atanh}(1/3)$ and a geometric upper bound for the tail. The exponential in $c_q$ uses its positive Taylor series through degree 18 and a geometric tail starting at degree 19. The CSV endpoints of proof intervals are rounded outwards. They describe this model under its stated units and timing conventions.
