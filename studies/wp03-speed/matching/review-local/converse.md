# Scalar queue · which timing order characterizes congestion?

Consider a single state \(z\ge0\) with \(dz=dA-F(z)\,dt\), initially zero. Arrivals are a finite nonnegative measure of total mass \(D>0\) with bounded time support. Jumps add their entire mass to the state. Assume \(F(0)=0\), \(F(z)>0\) for \(0<z\le D\), continuous and locally Lipschitz on the attainable interval. Require finite clearance area
\[
\Phi(z)=\int_0^z g(s)\,ds,\qquad g(s)=s/F(s).
\]
Only the interval \((0,D]\) is observable by a timing experiment with this mass. A positive initial stock, exogenous inflows or a second state change the argument.

Write \(t_c(q)\) and \(t_s(q)\) for consistently chosen generalized inverse arrival clocks, \(0<q<D\). Compression means
\[
t_c(v)-t_c(u)\le t_s(v)-t_s(u)\quad(0<u<v<D).
\]
Use the same convention on both sides, for instance the first date by which mass \(q\) has arrived. Equivalently, the additional delay \(t_s-t_c\) is nondecreasing in mass rank. This admits translations, simultaneous arrivals and gaps. Pointwise earlier arrivals alone would also permit *wider* intervals and cannot provide this ordering. Nothing here involves discounting or a common terminal date.

**Equivalence at fixed mass.** Every such compression weakly increases \(\int_0^\infty z(t)\,dt\) if and only if \(g\) is nondecreasing on \((0,D]\).

For sufficiency take a common ordered list of packet sizes \(m_i\). Before each packet the compressed state is weakly larger by induction. Scalar drainage preserves state order by uniqueness and decreases the reachable state with elapsed time. Telescoping clearance areas gives exactly
\[
W=\sum_i\{\Phi(z_i^-+m_i)-\Phi(z_i^-)\}.
\]
When \(g\) is nondecreasing these increments are nondecreasing in the starting state. Neither monotonicity of total exits nor a linear exit law is necessary. Approximate each timing measure by equal-mass packets placed at coincident mass ranks on its clock. The gap inequalities persist. Cumulative arrivals converge at continuity points and in \(L^1\) on every common compact interval. On that interval a Lipschitz bound and the integral equation imply convergence in \(L^1\) of the states. At a fixed date strictly after all arrivals the states also converge by the integral equation, so the residual \(\Phi(z)\) converges. This proves the measure version.

For necessity choose \(0<a<b<D\) and packets \(y=b-a\) and \(x=D-y>a\), in the order \(x\) then \(y\). A positive finite gap \(\delta=\int_a^x dz/F(z)\) leaves exactly \(a\) just before the second packet. At nearby gaps the pre-arrival state \(r(\delta)\) has derivative \(-F(r)\). Thus
\[
 W(\delta)=\Phi(x)-\Phi(r)+\Phi(r+y),\qquad
 W'(\delta)=-F(r)\{g(r+y)-g(r)\}.
\]
Shortening the gap must weakly raise burden, so \(W'(\delta)\le0\), giving \(g(b)\ge g(a)\). Use continuity at \(D\). To obtain the implication with finite rates only, use the same two finite-width pulses on each clock and change only their intervening gap. As widths tend to zero the cumulative inputs converge in the sense above, preserving every strict violation. This argument allows arbitrarily high finite rates. A fixed exogenous rate ceiling can remove the required experiments.

## All constant ramps can pass while the clock order fails

Here is an explicit smooth counterexample on \(D=1\). Let
\[
g(z)=1+z-z^{64}/32,\qquad F(z)=z/g(z).
\]
The total exit flow is strictly increasing because \(g-zg'=1+63z^{64}/32>0\). Nevertheless \(g'=1-2z^{63}<0\) sufficiently near one, violating the previous condition. The example is confined to the reachable interval. One can continue the exit law outside it without affecting any assertion.

For a constant ramp with duration \(q>0\) and unit mass let \(z(m)\) be the queue at cumulative mass \(m\), ending at \(e=z(1)\). The state solves \(z_m=1-qF(z)>0\) up to the finite end of arrivals. If there is an equilibrium the state cannot reach it in finite time by uniqueness. The chain rule gives the completed burden \(W(q)=\int_0^1g(z(m))dm\). From the inverse clock \(m=\int_0^z ds/[1-qF(s)]\), differentiation at fixed mass and changing variables yield
\[
-W'(q)=\int_0^e g'(z)L_q(z)\,dz,\qquad
L_q(z)=\int_0^z \frac{F(s)}{(1-qF(s))^2}\,ds.
\]
If \(e\le0.9\), the integrand is positive except at zero. Otherwise \(s/2\le F(s)\le s\) implies \(1-e=q\int_0^e F(s)/(1-qF(s))\,ds\ge q e^2/4\), giving \(q<1/2\). Then \(z^2/4\le L_q(z)\le2z^2\), so
\[
-W'(q)\ge e^3/12-4e^{66}/66>0.
\]
Thus all shorter constant ramps strictly increase completed burden, even though some other compressions strictly reduce it.

For a numerical witness choose \(x=.996,\ y=.004\). Compare zero gap with a gap leaving \(r=.992\). Both intervals \([r,r+y]\) and \([x,x+y]\) lie on the strictly decreasing part of \(g\). The compressed clock has a smaller second increment of \(\Phi\). The exact gap is
\[
\log(x/r)+x-r-(x^{64}-r^{64})/2048,
\qquad \Phi(z)=z+z^2/2-z^{65}/2080.
\]
[Pulse checks](first/pulses.csv) include exact atoms and positive-width cases. For finite widths the gap is the time between the end of the first rectangle and the start of the second, held at zero versus this same positive number. Each of the two rectangles has the tabulated duration. For the separate uniform rows, the two total durations are `duration` and `duration + gap`. The code compares the stock integral plus clearance against the independently accumulated arrival-weighted integral and refines the step. The strict theorem for every constant ramp relies on the inequality above.
