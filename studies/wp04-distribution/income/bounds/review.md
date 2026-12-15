# WP04 F2 · Referee note on fractional assignments and quantile bounds

**14 December 2026 · Internal AI mathematical check.** The advance [pre-reading note](prereading.md) treats ordered rows and columns. The manuscript proves a stronger result with only one commonly ordered axis. I find the proof correct under the global interpretation of the order. I recommend a small clarification of that quantifier and a sentence distinguishing the bottom-fifth mean from the minimum after splitting. No numerical correction is indicated.

## 1. Precise claim

Let one permutation of the columns, the same for every row and both dates, put each row of two fixed income arrays X and Y in weakly increasing order. Every cell is available. A single joint probability table gives each row and column mass $1/n$ at both dates. At any common $0<\tau\leq1$, both endpoints of the change in lower marginal quantiles are attained by permutations. For ratios, positive cell levels ensure the required coordinatewise monotonicity. For differences, positivity is unnecessary. A common stable ordering of rows instead of columns also suffices by transposition. Nothing requires a common ranking of total household incomes after matching.

The result holds for every function of the two lower quantiles weakly decreasing in the first argument and increasing in the second. In particular, positive common deflators can differ across dates. Order-preserving row-specific deflation is also permitted if it leaves one global portfolio order and all cell levels fixed independently of the chosen assignment. An equilibrium price or quantity that changes with the table requires a separate argument. The condition is sufficient, not a necessary description of every array pair that happens to have pure endpoints.

## 2. What the inequalities actually require

For an arbitrary fractional table, let $u=q_\tau(X)$, $v=q_\tau(Y)$, $t=n\tau$ and $k=\lceil t\rceil$. Scale all masses by $n$. Write $A$ for the hit count on $X\leq u$ and $B$ for the hit count on $Y\geq v$. The old weak lower-tail requirement is $A\geq t$. The new requirement is **strict**, $B>n-t$, because the mass on $Y<v$ is strictly below $t$. Both indicators include ties at their respective thresholds. Thus $A+B>n$.

Every scaled assignment is a convex combination of permutations. The individual integer maxima over permutations must obey

\[
 M_A\ge k,\qquad M_B\ge n+1-k,\qquad M_{A+B}\ge n+1.
\]

The second identity uses $\lfloor n-t\rfloor+1=n+1-\lceil t\rceil$, including integral $t$. No continuity of the quantile map is needed. A permutation with $A\geq k$ and $B\geq n+1-k$ has old quantile at most $u$ and new quantile at least $v$. The permutation may depend on the given table. Interchanging dates gives the other endpoint.

For $n=5$ the levels $1/2$ and $3/5$ have different fractional tests, respectively $(A\ge2.5,B>2.5)$ and $(A\ge3,B>2)$. Both give pure targets $(3,3)$. For $n=2m$ and $\tau=1/2$, the correct targets are $(m,m+1)$. At $\tau=1$ they are $(n,1)$. Zero quantile is excluded. A weak second test admits false positives. If $X=Y$ with exactly half the mass at each of 1 and 2, the pair $(u,v)=(1,2)$ passes both weak inequalities but the lower median equals 1 at both dates.

## 3. Independent proof with arbitrary row order

For a row-prefix indicator and any row-suffix indicator using the same column order, a stronger integer statement holds. Targets $r,s$ are simultaneously attainable by one permutation if and only if

\[
 r\le M_A,\qquad s\le M_B,\qquad r+s\le M_{A+B}.
\]

**Augmentation.** Keep only the current permutation's prefix hits. These form an ordinary matching on the prefix graph. Its largest matching size is $M_A$, since any partial matching extends to a permutation in the complete square. If the current matching is smaller, its symmetric difference with a larger matching has an alternating path from a free row to a free column with one more new edge than old edge. Call the smallest free column $v$. A path to $v$ exists by replacing any larger free terminal by $v$, which belongs to the same row's prefix. A free terminal cannot occur inside that path.

Take a shortest such path. Denote the columns to be assigned on it, in order, by $c_1,\ldots,c_d=v$. These **strictly increase**. If $c_{j+1}<c_j$, the row about to receive $c_j$ could instead take $c_{j+1}$, shortening the path by two edges. The first row moves left from its old, missed column $c_0$ to $c_1$. Every later path row moves right. If $c_0\ne v$, the row previously assigned $v$ was another miss. Give it $c_0\ge v$. It remains a miss. If $c_0=v$ the path already closes the permutation. This also covers the direct one-edge path. Exactly one prefix hit is gained, and at most the first row can lose a suffix hit.

Start with a sum-maximizing permutation. If either target is short, increase that count by one at a time, reflecting the column order and interchanging prefix and suffix for a suffix shortfall. Both cannot be short together. The sum never falls, and its maximality makes it constant along these steps. Reaching one target therefore leaves the other met. This proves the integer statement and, with Section 2, the paper's proposition.

**Check of the submitted chain.** Its backward construction chooses the smallest possible start $h$ reaching the first missed column. Every index below $h$ has cutoff below $h$, since otherwise it could prepend itself. If all missed rows also had cutoffs below $h$, all $h-1$ earlier rows plus every current miss would compete for $h-1$ columns. At least the existing number of misses would be unavoidable. This certifies maximality and contradicts the need to augment. Thus the appended miss exists. If it is the first miss itself it closes the chain directly. Otherwise the first miss receives an even larger column and remains a miss. The original proof does not assume the cutoffs are sorted by row. Its assignment changes work even when both arrays contain ties or entire empty and full prefixes.

## 4. What the lower-tail statement does and does not cover

A useful consequence concerns rank bands. For each fixed $k$, all $\tau$ in $((k-1)/n,k/n]$ have the same pure endpoint ratios $L_k,U_k$. For any split table one has $L_k q_\tau(X)\le q_\tau(Y)\le U_k q_\tau(X)$. Integrate these inequalities over that band and divide by its positive old income integral. Each endpoint remains sharp because a permutation realizing it does so throughout the band. This proves the same bounds for **ratios of rank-band means**, in particular the bottom fifth for five types. Taking $\tau$ down to zero also covers support minima.

Nevertheless the minimum, 20th percentile and bottom-fifth mean need not be equal at a split assignment. For $X_{ij}=i+j$ and $Y_{ij}=2i+j$ on five types, mix 12345 and 21345 equally. The three old levels are $2,3,5/2$ and the new levels $3,4,7/2$. Clarify that the manuscript's pointwise equivalence applies to the five indivisible slots. An average across two central ranks straddles two different bands and need not preserve the bounds.

A caution in my advance note merits refinement. A quantile of **individual** changes is indeed a different estimand, but by itself it also has pure extrema. One needs only a single threshold count on the cell-level change, hence a maximizing permutation achieves at least the fractional count by convex decomposition. No common order is needed for this single-array problem. This does not imply that its extremizers coincide with those for changes in quantile levels.

## 5. Counterexamples defining the scope

All witnesses below use one-based column labels in row order. A mixture assigns the stated fraction of every row to each indicated permutation. All cells have positive incomes. The [exact checks](check.py) enumerate the relevant pure alternatives.

* **A different common order inside each row is insufficient.** Put $X=2-A$ and $Y=1+B$ cellwise, where the binary rows of $A$ are 000, 100, 001 and of $B$ are 100, 010, 111. Each row can order X and Y together, for example 231, 132, 312 respectively. There is no single order for all rows. All pure median ratios are at most 1. Mix 123 at one third and 213 at two thirds. Both desired masses are $5/9$, giving medians 1 and 2. The manuscript's own binary counterexample also checks out, with masses $6/12,7/12$.
* **Additivity alone is insufficient if ranks on both axes may change.** For $i,j=1,2,3$ use $X_{ij}=2(i+j)$ and $Y_{ij}=3+(1,3,2)_i+(3,2,1)_j$. The largest pure ratio is 1, and the largest difference is 0. One third of 132 plus two thirds of 213 gives medians 6 and 7. The assignment stayed fixed while both sets of factor ranks changed.
* **Structural zeros can block augmentation.** Again take $X=2-A$, $Y=1+B$, now with rows 111, 110, 100 for $A$ and 000, 001, 111 for $B$. Both incomes increase along both axes. Allow only edges of 132 and 321, whose union is a single six-cycle. Those are the only feasible permutations. Their hit pairs are $(1,2)$ and $(3,1)$, so the best ratio is 1. The mixture with weights $3/4,1/4$ attains 2.
* **Averaging the central pair fails even for ordered additive arrays.** Set $X_{ij}=1+u_i+v_j$, $Y_{ij}=1+u_i+2v_j$, with $u=(0,0,0,2)$ and $v=(0,0,1,3)$. Under the midpoint convention the best pure ratio is $4/3$. An equal mixture of 1234 and 1342 has both central values equal to 2 initially and 3 finally, giving $3/2$. The largest pure difference is $1/2$ while this mixture yields 1. The lower-median proposition survives.
* **Different probabilities across dates are unsafe.** For $X=Y$ with entries $i+j$ at $n=2$, compare the old 25th percentile with the new lower median. Both permutations give ratio 1, while their equal mixture gives $3/2$.
* **Unequal type masses require a different comparison class.** Let row and column probabilities both be $(3/5,2/5)$, with rows $(1,2),(4,5)$ for X and $(1,3),(4,6)$ for Y. Only the identity preserves these type weights, giving ratio 1. The split table with rows $(1,2),(2,0)$ divided by 5 gives $3/2$. Rational masses can be subdivided into equal elementary units, but then permutations act on the units and may split an original type.
* **Five groups do not make the fractional lower median identical to the 60th percentile.** Put value 1 on row prefixes of lengths 5, 5, 1, 0, 0 and value 2 elsewhere. Mix 12345 and 23145 equally. Exactly five of the ten equal atoms take each level. The lower median is 1 while the 60th percentile is 2.

## 6. Numerical and implementation audit

The paper's split solver is explicitly specialized to five slots and the lower median at one half. Its exact segment calculation retains the largest B at each A, which is valid for this one-sided question. On a crossing of counts $a<5/2<c$ the weight at $a$ is $(2c-5)/(2(c-a))$. The strict comparison on the resulting B count in the submitted code is correct. Positive levels justify checking that the first feasible candidate ratio is attained at its stated pair of thresholds. Otherwise the same witness would give a strictly larger ratio already examined. The standalone test script in the paper imports its support routine, so the convex-hull portion shares an implementation with the solver. Its direct permutation and integer-count comparisons are useful but do not alone constitute an independent fractional solver.

**Independent continuous check.** For each pair of candidate thresholds in the six economic problems I optimized the high count under a low-count constraint via the scalar linear-program dual. For $t=n\tau$, discard the case $M_A<t$. Otherwise the upper B count is

\[
 \min_{\lambda\ge0}\ \max_{\pi}\left[b_\pi+\lambda(a_\pi-t)\right].
\]

This follows by maximizing a linear function of permutation mixture weights subject to one lower bound and their unit sum. The upper envelope can attain its minimum at zero or at a line crossing of slope parameter $i/j$, $0\le i\le n,\ 1\le j\le n$. The finite horizontal final segment case is included. Integer comparisons check whether this minimum strictly exceeds $n-t$. The implementation uses neither the manuscript's segment routine nor its integer income encoding. Across both dates' orderings and both probabilities, 13,000 threshold tests agree with permutation feasibility. The six listed upper fractions and witnesses, the lower ratio $21/40$ with 23145, the six separate-list endpoints from 7,200 combinations each, and all four sets of 54 sign classes agree. Sign checks raise both sides to the twentieth power and use only rational arithmetic.

**Independent all-rank check.** In each row specify the prefix length $r$ and the length $l$ of the complement of the suffix. There are $(n+1)^2$ row types. Enumerating multisets of n rows removes only simultaneous row relabeling. A subset dynamic program keeps the complete set of attainable integer count pairs for each set of occupied columns. For each unused column add the corresponding two binary hits and union the new points. This calculation does not use the augmentation lemma. Identical final point sets share the same hull check.

To test every real probability, fix rank $k$. A fractional point $(a,b)$ works for some $k-1<t\le k$ precisely when $a>k-1$, $b>n-k$ and $a+b>n$. Indeed these conditions make $(\max(k-1,n-b),\min(k,a)]$ nonempty. If any point in the hull works, moving northeast to its boundary preserves all three inequalities. Some segment between attainable points must then work. The program checks these three strict inequalities on all such segments by exact cross multiplication, including singleton points. A pure witness works throughout the rank interval. Thus equal yes/no answers exclude any extra fractional threshold pair, without discretizing probabilities. A separate direct check covers every pair of integer hit targets.

|n|One-axis row multisets|Distinct count supports|Two-axis pairs|
|---:|---:|---:|---:|
|1|4|4|4|
|2|45|29|36|
|3|816|183|400|
|4|20,475|1,075|4,900|
|5|658,008|5,327|63,504|
|6|25,827,165|22,804|853,776|
|7|1,198,774,720|88,426|11,778,624|

No discrepancy appeared. For the two-axis $n=5,k=3$ subset the count is 36,513 feasible and 26,991 infeasible. The [result file](hulls.csv) repeats the total number of row multisets for every rank, so do not sum it down the k column. The checks test all binary threshold pairs in this class. They are not a census of empirical economies or a substitute for the proof.

## 7. Recommended manuscript response

1. In the proposition write “There exists one relabeling of columns, common to all rows and both states, under which every row of both arrays is nondecreasing.” State that the feasible set contains every coupling of the two uniform lists. A single stable order on the other axis is equivalent by transposition.
2. After the integer bounds, state the rounding identity from Section 2. In the chain proof state that backward extension finds the smallest reachable start, and that a sum-maximizing starting point keeps its sum maximal. The submitted proof is sound. The alternative proof above is an optional replacement, not a required repair.
3. Specify that pointwise equivalence of the minimum and bottom-fifth mean is for the indivisible five-household calculation. If the extension is wanted, add the rank-band integration argument. Use “attainable endpoints” rather than implying every intermediate ratio occurs.
4. Keep the separation from fractional three-way assignments and from equating assignment counts with probabilities. If presenting median conventions beyond odd samples, include the four-type failure of averaging the central ranks.
