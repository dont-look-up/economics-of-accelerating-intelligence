"""Finite-sample identification exercises. No sampling distribution is assumed."""
from functools import lru_cache
from itertools import product
from math import comb, fsum, inf
from processes import add_terms
from processes import (TOL, backward, block, check, dot, gap, same, step,
                       weights)


def vertices(values, agg=None):
    """.05 percentage-point lattice. Optional aggregate of final two columns."""
    center = tuple(round(x*20) for x in values)
    for v in product(*(range(max(0, a-1), min(2000, a+1)+1) for a in center)):
        if add_terms(v) != 2000:
            continue
        if agg is not None and abs(v[-1]+v[-2] - round(20*agg)) > 1:
            continue
        yield tuple(x/2000 for x in v)


def cap(a, b, interval):
    """Intersect interval with a*x + b <= 0."""
    lo, hi = interval
    if abs(a) <= 1e-14:
        return (lo, hi) if b <= 1e-14 else (inf, -inf)
    return (lo, min(hi, -b/a)) if a > 0 else (max(lo, -b/a), hi)


def levels(rate, count, full, precision=.05, cprec=.05):
    """Range of possible common denominators for rounded count/rate pairs.

    Cells c satisfy max(Lc,x*Lp)<=c<=min(Hc,x*Hp), sum c=x for complete
    reports. For partial reports, the sum of displayed counts may be smaller.
    """
    check(len(rate)==len(count))
    interval = 0., inf
    lower = []
    upper = []
    for r, c in zip(rate, count):
        p = ((float(r)-precision)/100, (float(r)+precision)/100)
        v = (float(c)-cprec, float(c)+cprec)
        interval = cap(-p[1], v[0], interval)
        interval = cap(p[0], -v[1], interval)
        lower.append(((0., v[0]), (p[0], 0.)))
        upper.append(((0., v[1]), (p[1], 0.)))
    for z in product(*lower):
        interval = cap(add_terms(x for x, _ in z)-1, add_terms(y for _, y in z), interval)
    if full:
        for z in product(*upper):
            interval = cap(1-add_terms(x for x, _ in z), -add_terms(y for _, y in z), interval)
    return interval


def mix_interval(a, b, pooled):
    """Sharp mixture weight, with simultaneous row rounding, in percentage points.

    Each cell of each argument is a (lower,upper) pair. For fixed x the
    problem is a circulation. The four capacities in an edge below are
    the slope and intercept of lower and upper bounds. Every cut requires
    total incoming lowers <= total outgoing uppers. Intersect the resulting
    linear inequalities with [0,1]. No closure error is distributed here.
    """
    n = len(pooled)
    check(len(a) == len(b) == n)
    # source 0, rows 1,2, column nodes 3..n+2, sink n+3
    end = n+3
    edges = [(0, 1, 100, 0, 100, 0), (0, 2, -100, 100, -100, 100),
             (end, 0, 0, 100, 0, 100)]
    for j, ((l,h), (u,v), (c,d)) in enumerate(zip(a,b,pooled), 3):
        edges.extend(((1, j, l, 0, h, 0), (2, j, -u, u, -v, v),
                      (j, end, 0, c, 0, d)))
    rg = 0., 1.
    for z in product((0, 1), repeat=end+1):
        slope = intercept = 0.
        for i, j, x, y, u, v in edges:
            if z[i] < z[j]:
                slope += x
                intercept += y
            elif z[i] > z[j]:
                slope -= u
                intercept -= v
        rg = cap(slope, intercept, rg)
        if rg[0] > rg[1] + TOL:
            return None
    return rg


def boxes(row, delta=.05):
    return tuple((max(0,x-delta), min(100,x+delta)) for x in row)


def best(row, coeff, high):
    """Linear support on a box intersected with the simplex."""
    lo, hi = zip(*row)
    x = list(lo)
    resid = 1-add_terms(x)
    check(resid >= -TOL)
    for j in sorted(range(len(x)), key=coeff.__getitem__, reverse=high):
        t = min(resid, hi[j]-x[j])
        resid -= t
        x[j] += t
    same(resid, 0)
    check(min(x) >= -TOL)
    return tuple(x)


def extreme_wait(boxseq, high):
    """Exact for rectangular age-specific row sets, by backward induction."""
    if not boxseq:
        return 1.
    w = (1.,)*len(boxseq[0])
    for rows in reversed(boxseq):
        w = tuple(1+dot(best(r, (0.,)+w, high)[1:], w) for r in rows)
    return w[0]


def rounding(seq, boxseq, d, f, k):
    """One admissible row per date and state, versus separate cohort rows.

    Returns two *outer* Taylor limits, two attained nonlinear values, and
    the exact extrema if independent choices across cohorts are allowed.
    """
    n = len(seq[0])
    # Intersect each coordinate bound with the exact residual unit simplex.
    # In particular a complemented EU diagonal is far tighter than [0,1].
    def tighten(r):
        a=add_terms(x for x,y in r)
        b=add_terms(y for x,y in r)
        return tuple((max(x,1-b+y),min(y,1-a+x)) for x,y in r)
    boxseq=tuple(tuple(map(tighten,rows)) for rows in boxseq)
    coeff = weights(d, f)
    F = gap(seq, coeff, k)
    g = [[[0.]*n for _ in range(n)] for __ in range(len(seq))]
    relaxed = [0., 0.]
    for i, c in enumerate(coeff):
        a = seq[i:i+k-1]
        x = (1.,)+(0.,)*(n-1)
        w = [(1.,)*n]
        for p in reversed(a):
            w.append(tuple(1+dot(row, w[-1]) for row in p))
        for j, p in enumerate(a):
            for r in range(n):
                for h in range(n):
                    g[i+j][r][h] += c*x[r]*w[k-j-2][h]
            x = step(x, p)
        for j in range(2):
            relaxed[j] += c*extreme_wait(boxseq[i:i+k-1], (c > 0) == bool(j))
    eps = max(add_terms(max(u-l, h-u) for u, (l,h) in zip(v, bx[1:]))
              for p, rows in zip(seq, boxseq) for v, bx in zip(p, rows))
    err = fsum(abs(x) for x in coeff) * comb(k, 3)*eps*eps
    result = dict(gap=F, eps=eps, remainder=err)
    slopes=envelope(boxseq,d,f,k)
    for j, tag in enumerate(["low", "high"]):
        wit = []
        first = F
        for a, rows, grad in zip(seq, boxseq, g):
            q = tuple(best(r, (0.,)+tuple(h), bool(j))[1:]
                      for r, h in zip(rows, grad))
            wit.append(q)
            for u, v, z in zip(a, q, grad):
                first += dot(v,z) - dot(u,z)
        actual = gap(wit, coeff, k)
        check(abs(first-actual) <= err+TOL, "remainder violated")
        result["taylor_"+tag] = first + (1 if j else -1)*err
        result["witness_"+tag] = actual
        result["separate_"+tag] = relaxed[j]
        result["slope_"+tag] = actual+check_witness(wit,boxseq,slopes,bool(j))
        check((result["slope_"+tag]-actual)*(1 if j else -1)>=-TOL)
    check(relaxed[0] <= result["witness_low"]+TOL)
    check(relaxed[1]+TOL >= result["witness_high"])
    return result


def mask(matrices, observed, library, d=20, f=4, max_changes=None):
    """Exact extrema on a discrete alphabet when K=4.

    matrices: chronological tuple of d+2 transient matrices or None
    observed: True at mandatory dates, where matrices must be given
    library: admissible transient matrices at missing dates
    Output paths give only the labels assigned at missing dates.
    """
    check(len(matrices) == len(observed) == d+2)
    coeff = weights(d, f)
    fixed = list(library)
    choices = []
    for i, flag in enumerate(observed):
        if flag:
            check(matrices[i] is not None)
            if matrices[i] not in fixed:
                fixed.append(matrices[i])
            choices.append((fixed.index(matrices[i]),))
        else:
            choices.append(range(len(library)))
    survive = tuple(tuple(map(sum, a)) for a in fixed)
    one = tuple(x[0] for x in survive)

    @lru_cache(None)
    def two(i, j):
        return step(fixed[i][0], fixed[j])

    @lru_cache(None)
    def cost(i, j, k):
        v = two(i, j)
        return 1 + one[i] + add_terms(v) + dot(v, survive[k])

    # state -> value/path at min and max. Last missing label is required
    # only if changes are capped. No append to the trace at observed dates.
    frontier = {((), -1, 0): (0., (), 0., ())}
    for t, labels in enumerate(choices):
        reached = {}
        for (history, prev, used), (lv, lp, hv, hp) in frontier.items():
            for h in labels:
                newprev, jumps = prev, used
                if max_changes is not None and not observed[t]:
                    jumps += int(prev >= 0 and h != prev)
                    if jumps > max_changes:
                        continue
                    newprev = h
                key = (history[-1:]+(h,), newprev, jumps)
                delta = 0 if t < 2 else coeff[t-2]*cost(history[0], history[1], h)
                extension = () if observed[t] else (h,)
                newlo, newhi = lv+delta, hv+delta
                if key in reached:
                    lo, pathlo, hi, pathhi = reached[key]
                    if newlo >= lo and newhi <= hi:
                        continue
                    if newlo < lo:
                        lo, pathlo = newlo, lp+extension
                    if newhi > hi:
                        hi, pathhi = newhi, hp+extension
                    reached[key] = lo, pathlo, hi, pathhi
                else:
                    reached[key] = newlo, lp+extension, newhi, hp+extension
        frontier = reached

    def extract(limit):
        l, a = min((lo, pathlo) for (_, _, c), (lo, pathlo, _, _) in frontier.items()
                   if c <= limit)
        h, b = max((hi, pathhi) for (_, _, c), (_, _, hi, pathhi) in frontier.items()
                   if c <= limit)
        for v, z in ((l,a), (h,b)):
            j = iter(z)
            w = tuple(p if flag else library[next(j)] for flag, p
                      in zip(observed, matrices))
            same(gap(w, coeff, 4), v)
            check(max_changes is None or add_terms(i != j for i,j in zip(z,z[1:])) <= limit)
        return l, a, h, b

    out = {j: extract(j) for j in range((max_changes or 0)+1)}
    cost.cache_clear()
    two.cache_clear()
    return out if max_changes is not None else out[0]


def argentina(row):
    """Exact lattice extrema for origin-conditioned three-wave percentages."""
    v = {k:round(float(x)*20) for k,x in row.items() if k != "origin"}
    states = "eun"
    joint = [v[a+b] for a in states for b in states]
    target = [v["mid_"+a] for a in states]+[v["last_"+a] for a in states]
    admissible = []
    for z in product(*(range(max(x-1, 0), x+2) for x in joint)):
        if add_terms(z) != 2000:
            continue
        m = [add_terms(z[j:j+3]) for j in (0,3,6)]
        c = [add_terms(z[j::3]) for j in (0,1,2)]
        if any(abs(a-b) > 1 for a,b in zip(m+c,target)):
            continue
        values = ((z[1]+z[2])/20, 100*(z[1]+z[2])/(2000-c[0]),
                  *(100*z[3*i]/m[i] for i in range(3)),
                  100*z[1]/c[1],100*z[2]/c[2])
        admissible.append(values)
    check(admissible, "rounding incompatibility in CABA")
    out = dict(origin=row["origin"], lattice=len(admissible))
    for field, values in zip(("miss","given_final_nonE","via_E","via_U","via_N",
                               "given_final_U","given_final_N"),
                             zip(*admissible)):
        out[field+"_lo"] = min(values)
        out[field+"_hi"] = max(values)
    return out

def envelope(boxseq,d,f,k):
    """Refine a feasible witness via full-path gradient enclosures.

    Signed derivative intervals at all points of the feasible product. Entrywise
    corners need not have unit row mass. They bound nonnegative products.
    """
    n=len(boxseq[0])
    g=[[[[0.,0.] for _ in range(n+1)] for _ in range(n)] for _ in boxseq]
    paths=[tuple(tuple(tuple(v[side] for v in row[1:]) for row in a)
                 for a in boxseq) for side in (0,1)]
    for i,c in enumerate(weights(d,f)):
        for side,seq in enumerate(paths):
            cont=[(1.,)*n]
            for a in reversed(seq[i:i+k-1]):
                cont.append(tuple(1+dot(r,cont[-1]) for r in a))
            x=(1.,)+(0.,)*(n-1)
            for j,a in enumerate(seq[i:i+k-1]):
                for r in range(n):
                    for h in range(n):
                        g[i+j][r][h+1][side if c>0 else 1-side]+=c*x[r]*cont[k-j-2][h]
                x=step(x,a)
    return g


def check_witness(wit,boxseq,slopes,high):
    """A product of independent boxes over gradient coordinates is an outer set."""
    func=max if high else min
    correction=0.
    for a,box,grad in zip(wit,boxseq,slopes):
        for row,limits,g in zip(a,box,grad):
            v=(1-add_terms(row),)+tuple(row)
            # A linear function of gradient attains its extreme at a corner,
            # conditional on the feasible row. Swap the two extrema.
            def change(c):
                x=best(limits,c,high)
                return dot(x,c)-dot(v,c)
            correction+=func(map(change,product(*g)))
    return correction
