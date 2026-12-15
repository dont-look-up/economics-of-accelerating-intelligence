# WP05-I · Mathematical and computational supplement

15 December 2026. The [article](paper.tex) states the economic experiment. This note gives the computational arguments needed to reproduce or challenge it. [Design](design.md), [coverage checks](coverage-design.md), [data definitions](dictionary.md), [independent reconstruction](review/review.md) and [response](response.md) are part of the record. Throughout, amounts use the prices and statistical conventions of each annual table. There is no statistical sampling interval for the scenarios.

## 1. Sequence, constraints and outside accounts

The state is an annual production matrix, initial gross output and labor totals, and one investment use split by origin. The shock is known before the buyer orders. There is no learning or anticipatory inventory adjustment. A production unit uses fixed inputs including labor. The supplier takes primary prices, intermediate prices and the stipulated rule for retaining or passing through unit savings as given. The main exercise does not solve an adoption or markup problem. A one-fifth fall in the direct labor requirement per unit would raise output per unit of direct labor by one quarter.

The investment user minimizes the cost of an origin composite at delivered basic prices. At positive elasticity $\sigma\ne1$ the quantity index on its initially positive support is

$$
Q(q)=\left[\sum_j b_j^{1/\sigma} q_j^{(\sigma-1)/\sigma}\right]^{\sigma/(\sigma-1)}.
$$

At zero use $\min_{j:b_j>0}q_j/b_j$. At one use $\prod_j(q_j/b_j)^{b_j}$. Homogeneity and conditional cost minimization give the price index in the article and $q_j=Q b_j(P/p_j)^\sigma$. Given $Q=P^{-\eta}$, spending equals $P^{1-\eta}$. We assume an external account absorbs the difference from one, with no induced output here. With $\eta=1$ there is no such transfer. With $\sigma=\eta=0$ the original physical vector is unchanged. With unchanged prices, every specification returns $b$. There is no new origin if its benchmark delivery is zero.

Conditional on final quantities, gross production clears through the input matrix. The dual price equation allocates cost differences to buyers, other primary income, inputs or a scarcity payment. The quantity experiment changes neither the use of other final purchasers nor their investment decisions. Other final demands, their prices for income accounting, and household budgets are outside the measured order. No free increase in real capital is inferred. Factors can be supplied elastically except at a stated capacity constraint. The marginal buyer receives no assumed dividend rebate. All claims have counterparties. The results do not model reinvestment, the balance of payments, depreciation dynamics, exchange rates or general-equilibrium welfare.

In the foreign-pooling check, aggregate the foreign output, labor **subtotals**, purchases and supplying columns first. The implied foreign intensity per dollar of all foreign production can change relative to a separate-coefficients calculation, even with no change in the measured total. In the local-rounds check remove *all* input links across accounting areas, credit their original unit cost to outside suppliers at price one and keep the direct final origin choice. This deliberately truncates the measured indirect demand. In the local-only check fix all final expenditure on US E and leave international intermediate links in place. None of these closures allocates the same amounts twice.

## 2. Grouped continuous signs

[certify.py](certify.py) treats the printed integer cells as exact for this calculation. Use the supply-by-user convention $Z$, $A=Z\,\mathrm{diag}(X)^{-1}$, $L=(I-A)^{-1}$. Every grouped column sum of $A$ is below one. Consequently $L$ exists and is nonnegative. To enclose $L^\top l$, let $M=\mathrm{diag}(X)-Z^\top$ and $f=\mathrm{diag}(X)l$. Unit conversions into the common integer accounts give $f$ as payroll times 1,000 or persons in hundreds times 1,000,000. The compensation shock is exactly one fifth of an integer multiple of 1,000.

With scale $S=10^{34}$, propose an integer vector $z$ from a floating inverse and two residual refinements. For each solve compute the exact integer radius

$$
r=\max_i\left\lceil\frac{|(Sf-Mz)_i|}{(M\mathbf 1)_i}\right\rceil .
$$

Then $M(z-r\mathbf 1)\le Sf\le M(z+r\mathbf 1)$ and $M^{-1}$ is nonnegative. This proves the enclosure independently of the initial inverse's accuracy. Largest radii are 40 and 31 last units for 2022 and 2019. Use the same procedure on the numerator of unit cost saving to bound the full vector of E producer prices. Nonnegativity of the saving and the inverse permits clipping their upper ends at one. With old aggregate content $g_0$ and new physical content $u_j$, the spending denominator is positive. The numerator of the change is

$$
F(s)=\sum_j b_j(u_j-g_0p_j)\,(1/p_j)^s .
$$

For $s$ between zero and twelve, the inverse price power lies in $[1,p_j^{-12}]$. The logarithmic factor of its derivative lies between $1-p_j$ and $(1-p_j)/p_j$. Interval products use the least and greatest of all four endpoint products, then round outwards in units of $1/S$. Nonnegative purchase weights preserve order. All 132 reported derivative enclosures exclude zero. If endpoints differ in sign there is one crossing. Bisection stops at one tick of $2^{-23}$. For an integer price bound $v$ representing $v/S$, the scaled square root lies between $\lfloor\sqrt{Sv}\rfloor$ and that integer plus one. Form binary powers by successive directed roots and multiplication. Tangencies or overlapping derivative intervals halt this program. The proof would have to be changed for a different dataset where these checks fail. [The reviewer](review/review.md) took a separate route to logarithm and root enclosures.

For ROW pay assign each pooled node either zero or its VA per unit. Every interior point gives an affine combination of these eight changes at every fixed $s$. A coefficient must be held fixed across the two states. A reversal by unseen employment at fixed $\sigma$ requires an adverse production change there. If every coefficient lies in $[0,H]$ the adverse totals are $H\sum_i\min(0,\Delta x_i)$ and $H\sum_i\max(0,\Delta x_i)$. Add them to the covered interval. At 4,050 nodes we use a numeric solve for the six point comparisons. No uniform sign statement between those points is made for detailed production.

## 3. Allocation, equilibrium and switching tests

A nonnegative allocation puts group total $T$ across active sectors with shares $w_i$ summing to one. For per-person exposure $d_i$ the contribution $T\sum_i w_i d_i$ spans $[T\min d_i,T\max d_i]$. With a share band $s_i/2\le w_i\le2s_i$ around original gross-output shares, move from all lower limits to the least exposed sectors first, respecting each upper limit. If some dearer unit were used while a cheaper allowed slot remained, transferring it would weakly reduce the objective. For maximization reverse the order. The direct reduction applies to a singleton. Simultaneous missing coefficients and covered allocations can achieve their extrema on disjoint supports. An empty sector takes no allocation. The finer labor comparison rescales manufacturing other than C26 proportionally so its sum equals the broader reported remainder. Section 5 below deliberately avoids relying on this normalization.

A binding cap on producer output under the initial technology is cleared by an extra payment to the producer. In the article's notation $d_j$ is the expenditure share, $l_j=L_{Dj}$ and $w_j=l_j/p_j$. With net unit cut $z$, $d_j'=(\sigma-1)d_j(w_j-\bar w)$ and $w_j'=w_j^2$. Since $x_D=\bar w$, differentiating gives $x_D'=\bar w^2+\sigma\operatorname{Var}_d(w)>0$. The benchmark is feasible by construction. Bisection for 52 steps on the pass-through fraction suffices for a binding constraint. Check nonnegative slack and rent, their product and the price equations. No price response of additional orders or quota allocation is identified.

In the nested system normalize the foreign weights on positive foreign origins. Conditional import demand is cost minimizing with elasticity $\kappa$. Total US and foreign expenditure shares respond to the import price and US price with elasticity $s$. When $s=\kappa$ both the price index and vector reduce to the original system. Given a domestic budget share $d$ and imported cost per dollar $u_i$, let $w$ denote foreign expenditure proportions. An outcome change $g$ requires a reduction $g/(1-d)$ in $\sum_i u_iw_i$ to reach zero. For $g>0$ move mass from successive largest $u_i$ to a smallest $u_i$. For $g<0$ do the reverse. The moved mass equals half the sum of absolute weight changes. For any fixed mass no alternative movement can improve the signed change, by the same exchange argument. If all foreign sourcing at the extreme still falls short, the threshold is unavailable. There are no new origins, capacity costs or quality responses. The second band of half to twice each model weight excludes some extreme reallocations. The elasticity choices are contextual and were added after the primary results.

## 4. Identical customer outcomes

Let $e$ select the US electronics industry, $h$ be its direct unit compensation saving, $m$ the nonnegative unit-sum purchasing vector, $\mu=e^\top Lm$ and $\tau$ the passed fraction. For a fraction $\gamma$ spent on current inputs out of the unpassed savings, the physical increment in its column is

$$
\rho h m,\qquad \rho=\frac{\gamma(1-\tau)}{1-\tau h\mu}.
$$

At the original prices $m^\top p=1-\tau h\mu$. Reduce unit VA by $\tau h+\gamma(1-\tau)h$ and compensation by $h$. The extra input bill and change in other unit income add to $(1-\tau)h$. For $h\mu<1$ we have $0\le \rho\le1$ and $1-\rho h\mu>0$. The solution for each unit final order $b$ gives

$$
(I-A-\rho h m e^\top)^{-1}
=L+\frac{\rho h}{1-\rho h\mu}(Lm)(e^\top L).
$$

This can be checked by multiplication. The inverse is nonnegative, the price equation holds, and no switch of equilibrium is required. In the special case $\tau=0$ output at $D$ rises to $x_D^0/(1-\gamma h\mu)$. Subtract the old labor requirement and include the direct cut on this entire new output, including its supplier rounds. For a scope containing $D$,

$$
\Delta N_G=\frac{h x_D^0}{1-\gamma h\mu}
 \left(\gamma n_G^\top Lm-\frac{n_D}{c_D}\right).
$$

Thus any unobserved nonnegative labor coefficients outside the US can only increase the additional-order term. At positive pass-through those same activities can lose benchmark demand and this argument no longer settles their signs. [rivals.py](rivals.py) checks both technologies at five pass-through settings. [retained.py](retained.py) computes continuous share thresholds at zero pass-through. The band or unrestricted extrema are in the content term. A ratio greater than one is outside feasible expenditure.

## 5. Integer proof for 4,050 activities

The optional raw solve in [solve.cpp](solve.cpp) uses the nonzero entries of both annual printed matrices. Powers of $A^\top$ on the ones vector bound the induced 1-norm of powers of $A$. With nonnegative $A$ and $\|A^2\|_1<1$, the expansion in pairs $(I+A)\sum_{k\ge0}(A^2)^k$ proves convergence. From zero, iterate the dual price adjustment until successive differences in sup norm fall below $10^{-15}$. Iterate the quantities until the largest 1-norm difference over all orders falls below $10^{-14}$. Return the previous iterate, for which that difference is the fixed-point residual in machine arithmetic. A 500-step limit stops the solve. The runs stopped within that limit. A separate integer argument checks only the added bundles, not the full pricing experiment.

In [witness.py](witness.py) let $S=10^{38}$, $B_i$ be an input to US E selected into one bundle, $T=\sum_i B_i$, $m=B/T$, and $X_i$ in the same USD 100 units as $Z_{ij}$. For the supplied decimal proposal $\hat x$ take $z_i=\lfloor S\hat x_i/X_i\rfloor$ on active sectors and zero otherwise. The solution being certified is $Lm$. The integer proposal for $S Lm$ has entries $X_i z_i$. Compute

$$
a_j=\left\lceil S\frac{\sum_i Z_{ij}}{X_j}\right\rceil,\qquad
a_1^{\max}=\max_j a_j,\qquad
a_2^{\max}=\max_j\left\lceil\frac{\sum_i Z_{ij}a_i}{X_j}\right\rceil,
$$

with zero ratios for zero columns. Check $a_2^{\max}<S$. The actual raw residual in scaled coordinates has 1-norm $R/T$ with

$$
R=\sum_i \left|S B_i - T\left(X_i z_i-\sum_j Z_{ij}z_j\right)\right|.
$$

By the paired-power argument, each scaled coordinate differs from its proposed value by at most

$$
E=\left\lceil \frac{(S+a_1^{\max})R}{(S-a_2^{\max})T}\right\rceil.
$$

Thus $(L m)_i/X_i$ lies between $\max(0,z_i-\lceil E/X_i\rceil)/S$ and $(z_i+\lceil E/X_i\rceil)/S$. A group with $N$ people contributes $10^4 N$ times a convex combination of these rates. Use the smallest lower end and smallest permitted total in each group for the wider chain. Use the largest upper end and largest total for each US group. At an active singleton the rate is fixed up to that error. Ignore non-US employment with missing counts and all Moroccan counts for the lower bound. The 67 remaining economies include the US. A nonnegative omitted contribution cannot invalidate a strict increase.

With printed TiM people $N_D$ and US compensation $W_D$ in USD 100,000 units, the direct break-even rate is enclosed by $20(N_D-50)/(2W_D+1)$ and $20(N_D+50)/(2W_D-1)$ in persons per USD million. The bounds for the direct and extra terms relax dependence between these quantities. All single EMPN figures have a 50-person allowance, and differences of two figures 100. The finer test uses the reported manufacturing subtotals directly. No measurement uncertainty for $Z$ or $X$ is covered. Only [the external replay](README.md) recomputes $R$ and $a_2^{\max}$ from 32.8 million raw intermediate cells. The offline replay conditions on [these integer totals](detailed/raw_errors.csv).

## 6. A mixed-purchase frontier

This is a post-result test. Let $f,g$ be the fractions of the direct compensation saving used for extra foreign and US inputs. Before considering labor allocation, replace $\gamma m$ in the previous expressions by $f m_F+g m_U$. Since $f,g\ge0$, $f+g\le1$ and both pure feedback terms are below one, the mixed system is productive. Let $H$ be one fifth of the largest permitted direct payroll, measured in USD 100. If the largest multiple of old direct inputs per unit allowed in either block is $K$, require

$$
K\ge 1+ H\max\{f/B_F,g/B_U\}
$$

where $B_F,B_U$ are the annual block totals. This is a limit on the two **direct unit** input coefficients. It assumes whatever additional gross production is induced can be supplied at these coefficients.

For $f>0$ put $t=g/f$. For each measured group take the minimum lower exposure to $m_F+t m_U$ over its eligible sectors and adverse printed total. Sum to obtain $C(t)$. Similarly sum the group maxima for the US upper $U(t)$. Both are nondecreasing. The former is a minimum of affine functions, the latter a maximum. A sufficient pair is $f C(t)>d^+$ and $f U(t)<d^-$ where $d^-,d^+$ enclose $n_D/c_D$. To have some spending rate obeying these strict inequalities and the budget the necessary and sufficient conditions are

$$
C(t)-d^+(1+t)>0,\qquad d^-C(t)-d^+U(t)>0.
$$

For both years and partitions these inequalities hold at zero and fail at the old ratio $B_U/B_F$. The first also rules out the all-domestic limit using the pure domestic bound. Each is the minimum of finitely many affine functions and defines an interval. At a trial ratio evaluate the two active assignments. Each violated affine line intersects zero at an upper bound on feasible ratios, because it is strictly positive at zero. Move to the tighter such root. This step strictly decreases the trial ratio, never cuts a feasible point and removes a violated line. Finiteness gives termination. At the final weak boundary every smaller nonnegative ratio is strictly feasible by concavity. [mix.py](mix.py) uses rational arithmetic, two cuts per case.

On $[0,B_U/B_F]$ the infimum feasible cap at each ratio is $1+H d^+/(B_F C(t))$. It is nonincreasing in $t$. The final boundary therefore gives the infimum cap over all these ratios. A limiting point is not necessarily feasible under strict signs. The released examples use a cap less than 0.001 above this infimum. Each displayed spending pair is tested at its printed precision. The file also computes 90% foreign, 5% domestic and 5% retained.

An extra lower-bound check in [tests.py](tests.py) takes any pair of concrete extremizing assignments near the reported ratio. Their rates $(u,v)$ for US and $(c,d)$ for the 67-area sum imply $uf+vg<d^-$ and $cf+dg>d^+$. With $cv-ud>0$ and $c>d$, eliminating $g$ against the US and budget constraints requires

$$
f>\max\left(\frac{d^+v-d^-d}{cv-ud},\frac{d^+-d}{c-d}\right).
$$

Using the foreign bill alone converts this into a necessary cap. The resulting lower bound agrees with each reported infimum to nine decimals. The independently evaluated strict examples establish feasible upper bounds. The inference concerns the **chosen conservative tests**, not every possible technology or every jointly coherent assignment across rounded totals. In particular, failing one inequality does not imply a different true sign.
