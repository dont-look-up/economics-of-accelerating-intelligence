"""An independent exact-arithmetic lower certificate for the two prospective spans.

All numbers below, including the derivative and the bound on the second
derivative, are rational. No floating-point comparisons choose an extremum.
"""
from fractions import Fraction as F
from processes import check, qstr, quarter
from surveys import src

ZERO = F(0)
ONE = F(1)


def exact_path():
    matrices = {}
    data = src("za-a1")
    for row in data:
        t = quarter(row["period"])
        if t < quarter("2016Q2") or row["origin"] == "E":
            continue
        z = tuple(F(row[s+"_pct"])/100 for s in "eudr")
        delta = (1-sum(z))/4
        center = tuple(x+delta for x in z)
        box = tuple((x-F(1,2000), x+F(1,2000)) for x in z)
        check(all(l <= u <= h for (l,h),u in zip(box,center)))
        entry = (center,box)
        p = matrices.setdefault(t,{})
        if row["origin"] in p:
            check(p[row["origin"]]==entry)
        p[row["origin"]] = entry
    return {t:tuple(p[k] for k in "UDR") for t,p in matrices.items()}


def exact_row(r):
    return r, tuple((x,x) for x in r)


def choose(row, value, maximize):
    """Unit-mass support. The E value is zero."""
    _, bx = row
    v = (ZERO,)+tuple(value)
    values = [l for l,h in bx]
    slack = 1-sum(values)
    for j in sorted(range(4),key=v.__getitem__,reverse=maximize):
        delta = min(slack,bx[j][1]-values[j])
        slack -= delta
        values[j] += delta
    check(slack==0)
    return tuple(values)


def ip(a,b):
    check(len(a)==len(b))
    return sum(x*y for x,y in zip(a,b))


def exact_scores(seq, w):
    """Backward evaluation of the central, age-flexible min and max."""
    vals = [ZERO]*3
    for i,c in enumerate(w):
        v = [(ONE,)*3]*3
        for a in reversed(seq[i:i+19]):
            v = [tuple(1+ip((r[0] if j==0 else choose(r,y,(j==2)==(c>0)))[1:],y)
                       for r in a) for j,y in enumerate(v)]
        vals = [x+c*y[0] for x,y in zip(vals,v)]
    return vals


def exact_bound(seq):
    w = [F(1 if 8<=i<=11 else 0,4)-F(1,20) for i in range(20)]
    center,relaxed_lo,relaxed_hi = exact_scores(seq,w)
    gradient = [[[ZERO]*3 for _ in range(3)] for __ in seq]
    eps = [max(sum(max(x-lo,hi-x) for x,(lo,hi) in zip(p[1:],box[1:]))
               for p,box in a) for a in seq]
    error = ZERO
    for i,c in enumerate(w):
        a = seq[i:i+19]
        cont = [(ONE,)*3]
        for p in reversed(a):
            cont.append(tuple(1+ip(r[0][1:],cont[-1]) for r in p))
        x = (ONE,ZERO,ZERO)
        total_eps = ZERO
        for j,p in enumerate(a):
            # At position j there are 19-j future observations through
            # which this and one earlier perturbation can interact.
            error += abs(c)*(19-j)*eps[i+j]*total_eps
            total_eps += eps[i+j]
            for r in range(3):
                for h in range(3):
                    gradient[i+j][r][h] += c*x[r]*cont[18-j][h]
            x = tuple(sum(x[r]*p[r][0][h] for r in range(3)) for h in (1,2,3))
    linear = center
    witness = []
    for rows,g in zip(seq,gradient):
        m = []
        for row,grad in zip(rows,g):
            new = choose(row,grad,False)
            linear += ip(new[1:],grad)-ip(row[0][1:],grad)
            m.append(exact_row(new))
        witness.append(m)
    # Centre-only backward pass on the admissible shared extremal direction.
    actual = ZERO
    for i,c in enumerate(w):
        v=(ONE,)*3
        for a in reversed(witness[i:i+19]):
            v=tuple(1+ip(r[0][1:],v) for r in a)
        actual+=c*v[0]
    lower = linear-error
    check(abs(actual-linear)<=error)
    check(relaxed_lo<0<lower<=actual<=center<=relaxed_hi)
    return dict(center=float(center),linear=float(linear),remainder=float(error),
                certified_lower=float(lower),attained=float(actual),
                flexible_low=float(relaxed_lo),flexible_high=float(relaxed_hi),
                lower_numer=lower.numerator,lower_denom=lower.denominator)


def certify(out):
    p = exact_path()
    # Last disputed R and every future row can survive with probability one.
    # All affected arrivals have negative release weights. This is an exact
    # reduction to the worst case, even under display perturbations elsewhere.
    last=quarter("2024Q4")
    stay=tuple(exact_row(tuple(F(i==j) for i in range(4))) for j in (1,2,3))
    p[last]=p[last][:2]+(stay[2],)
    for j in range(1,5):
        p[last+j]=stay
    for b in (quarter("2016Q1"),quarter("2016Q2")):
        vals=exact_bound([p[t] for t in range(b+1,b+39)])
        out["certificate"].append(dict(start=qstr(b),**vals))
