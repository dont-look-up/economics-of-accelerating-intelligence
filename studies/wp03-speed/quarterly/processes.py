"""Chronological first-observation accounting. All matrices act on row vectors."""
from itertools import product
from math import fsum
from statistics import mean
from typing import NamedTuple

TOL = 1e-10
DESIGNS = ((20, 4, 20), (10, 2, 10), (5, 1, 5), (20, 4, 4))


def add_terms(terms):
    """Force the same sequential additions across Python 3.9 to 3.14."""
    z=0
    for t in terms:
        z+=t
    return z


def check(ok, message="check failed"):
    if not ok:
        raise ArithmeticError(message)


def same(a, b, tol=TOL):
    check(abs(a - b) <= tol, f"discrepancy {a} versus {b}")


def quarter(s):
    y, q = map(int, s.split("Q"))
    check(1 <= q <= 4)
    return y * 4 + q - 1


def qstr(t):
    return f"{t//4}Q{1+t%4}"


def mstr(t):
    return f"{t//12}-{1+t%12:02d}"


def direction(x):
    return int(x > TOL) - int(x < -TOL)


def norm(row):
    check(min(row) >= 0 and add_terms(row) > 0, "empty row")
    return tuple(v / add_terms(row) for v in row)


def project(row):
    """Percentages with a shared half unit of 0.05 percentage points."""
    d = (100 - add_terms(row)) / len(row)
    check(abs(d) <= .05 + TOL and min(row) + d >= -TOL, "infeasible display")
    return tuple((x + d) / 100 for x in row)


def check_rows(p, complete=True):
    check(len(p) and all(len(r) == len(p) and min(r) >= -TOL for r in p))
    for r in p:
        if complete:
            same(add_terms(r), 1)
        check(add_terms(r) <= 1 + TOL)
    return p


def block(p):
    return tuple(r[1:] for r in p[1:])


def dot(x, y):
    check(len(x)==len(y))
    return add_terms(a*b for a, b in zip(x, y))


def step(x, a):
    return tuple(dot(x, c) for c in zip(*a))


def mul(a, b):
    return tuple(step(r, b) for r in a)


def quarterly(monthly, kill):
    """Three monthly destinations January–March, etc., ordered in calendar time."""
    q = {}
    for m in sorted(monthly):
        if m % 3 == 2 and m - 2 in monthly and m - 1 in monthly:
            a, b, c = (monthly[t] for t in range(m - 2, m + 1))
            if kill:
                a, b, c = map(block, (a, b, c))
            q[m // 3] = check_rows(mul(mul(a, b), c), not kill)
    return q


def mixture_row(rows):
    return tuple(mean(col) for col in zip(*rows))


def pool(p, h):
    """E,U,D,R to E,U,N. h is the D share at every N origin, including survivors."""
    e, u, d, r = p
    check(0 <= h <= 1)
    n = tuple(h*x + (1-h)*y for x, y in zip(d, r))
    return check_rows(tuple((v[0], v[1], add_terms(v[2:])) for v in (e, u, n)))


def clock(p, dur, threshold, restart):
    """Transient ages 0..threshold-1, long unemployment, D, R."""
    n = threshold + 1
    check(threshold > 0 and restart in (0, 1))

    def row(x, pos):
        return tuple(x[1] if j == pos else 0 for j in range(n)) + x[2:]

    out = [row(dur["S"], a+1) for a in range(threshold)]
    out.append(row(dur["L"], threshold))
    out.extend(row(r, 0 if restart else threshold) for r in p[2:])
    return check_rows(tuple(out), False)


def valid(path, b, length):
    return all(t in path for t in range(b+1, b+length))


def starts(path, design):
    """Destination keys only. Entry needs no row, earliest entry precedes first key."""
    d, f, k = design
    return [b for b in range(min(path)-1, max(path)-d-k+3)
            if valid(path, b, d+k-1)]


def weights(d, f, offset=None):
    if offset is None:
        offset = (d-f)//2
    check(0 <= offset <= d-f and f > 0)
    return tuple(int(offset <= i < offset + f)/f - 1/d for i in range(d))


def backward(seq):
    """Expected waiting to the horizon from each initial state."""
    v = (1.,) * len(seq[0]) if seq else (1.,)
    for a in reversed(seq):
        v = tuple(1 + dot(row, v) for row in a)
    return v


class Life(NamedTuple):
    surv: tuple
    wait: float
    u: float
    n: float
    last: float
    exit: float


def life(path, b, k, nu=1):
    """A person in U at b, K entries including b, stops at first subsequent E."""
    if k == 1:
        return Life((1.,), 1., 1., 0., 1., 1.)
    a = tuple(path[t] for t in range(b+1, b+k))
    dim = len(a[0])
    check(0 < nu <= dim)
    x = (1.,) + (0.,)*(dim - 1)
    cens = x[:nu]
    surv = [1.]
    u, n, exit_ = 1., 0., 1.
    for p in a:
        x = step(x, p)
        cens = step(cens, tuple(r[:nu] for r in p[:nu]))
        check(-TOL <= add_terms(cens) <= add_terms(x) + TOL and add_terms(x) <= surv[-1]+TOL)
        surv.append(add_terms(x))
        u += add_terms(x[:nu])
        n += add_terms(x[nu:])
        exit_ += add_terms(cens)
    same(fsum(surv), u+n)
    same(fsum(surv), backward(a)[0])
    return Life(tuple(surv), fsum(surv), u, n, surv[-1], exit_)


class Stats(NamedTuple):
    wait: float
    u: float
    n: float
    last: float
    exit: float
    peak: float
    at: float
    through: float


def ramp(lives, lo, width, step_size=1):
    """Indices of lives are release positions. step_size=3 for delayed monthly releases."""
    chosen = lives[lo:lo+width]
    check(len(chosen) == width)
    lastdate = (len(lives)-1)*step_size
    stock = [0.] * (lastdate + len(chosen[0].surv))
    for b, entry in enumerate(chosen, lo):
        for j, val in enumerate(entry.surv):
            stock[b*step_size + j] += val/width
    w, u, n, end, censor = (fsum(col)/width for col in list(zip(*chosen))[1:])
    same(w, fsum(stock))
    same(w, u+n)
    check(0 < max(stock) <= 1+TOL)
    return Stats(w, u, n, end, censor, max(stock), stock[lastdate],
                 fsum(stock[:lastdate+1]))


def contrasts(lives, f, step_size=1, increment=1):
    d = len(lives)
    check(d % f == 0 and (d-f) % 2 == 0)
    slow = ramp(lives, 0, d, step_size)
    choice = {i: ramp(lives, i, f, step_size) for i in range(0, d-f+1, increment)}
    fast = choice[(d-f)//2]
    diff = Stats(*(x-y for x, y in zip(fast, slow)))
    for k, s in enumerate(slow):
        av = mean(choice[i][k] for i in range(0, d, f))
        if Stats._fields[k] == "peak":
            check(av + TOL >= s)
        else:
            same(s, av)
    same(diff.wait, dot(weights(d, f), [v.wait for v in lives]))
    return slow, fast, diff, choice


def wtblocks(seq, k=4):
    return tuple(backward(seq[i:i+k-1])[0] for i in range(len(seq)-k+2))


def gap(seq, coeff, k):
    return dot(wtblocks(seq, k), coeff)


def table_stats(slow, fast, diff):
    return {pref+"_"+name: v for pref, z in zip(("slow","fast","gap"), (slow,fast,diff))
            for name, v in z._asdict().items()}


def release_shift(lives, f, coeff_scale=1):
    """All possible compression positions, including shifts smaller than a quarter."""
    d = len(lives)
    w = [x.wait*coeff_scale for x in lives]
    baseline = mean(w)
    return tuple(fsum(w[j:j+f])/f-baseline for j in range(d-f+1))


def hidden(lives, coeff, eta):
    """Exact flexible monthly range, plus two common timing constructions."""
    lo, hi = [], []
    for v in lives:
        lo.append(1 + 3*fsum((1-eta)**j*z for j, z in enumerate(v.surv) if j))
        hi.append(3*v.wait)
    low = fsum(a*(x if a >= 0 else y) for a, x, y in zip(coeff, lo, hi))
    high = fsum(a*(y if a >= 0 else x) for a, x, y in zip(coeff, lo, hi))
    common = dot(coeff, lo), dot(coeff, hi)
    check(low - TOL <= min(common) and max(common) <= high + TOL)
    return low, high, *common


def deterministic(n):
    """All deterministic rows allowing absorption, as transient blocks."""
    return tuple(tuple(tuple(int(k+1 == j) for k in range(n)) for j in row)
                 for row in product(range(n+1), repeat=n))
