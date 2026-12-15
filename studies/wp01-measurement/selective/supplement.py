"""Exploratory finite-sample checks. Read supplement-plan.md before interpretation."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from math import comb, sqrt

from analysis import SCREENS, TABLES, pooled, times, write
from bridge import ceildiv, splits
from trial import gate, rows


@lru_cache(None)
def ucount(m, h, d):
    """Number of binary label sequences with max_k(h*k-m*s_k) <= d."""
    if d < 0:
        return 0
    if d >= h*(m-h):
        return comb(m, h)
    a = [1]+[0]*h
    for k in range(1, m+1):
        lo = max(0, k+h-m, ceildiv(h*k-d, m))
        hi = min(h, k)
        # Shift: p_s becomes p_s+p_(s-1) over the admissible prefix.
        for s in range(hi, lo-1, -1):
            if s:
                a[s] += a[s-1]
        if lo:
            a[lo-1] = 0
    return a[h]


@lru_cache(None)
def uquantile(m, h, error):
    """Least d with P(U>d) at most error per thousand."""
    target = (1000-error)*comb(m, h)
    left, right = -1, h*(m-h)
    while right-left > 1:
        mid = (left+right)//2
        if 1000*ucount(m, h, mid) >= target:
            right = mid
        else:
            left = mid
    return right


def hyper_counts(m, h, r):
    """Count assignments with each possible number of treated failures."""
    r = min(m, r)
    w = [comb(r, k)*comb(m-r, h-k) for k in range(min(h, r)+1)]
    assert sum(w) == comb(m, h)
    return w


@lru_cache(None)
def directional_critical(m, h, r):
    """Return the smallest critical value on the locked Bonferroni grid.

    For each K quantile, U has its smallest critical value at the largest
    permissible U budget. Enumerating these breakpoints is equivalent to
    searching all 51 grid points and avoids redundant path calculations.
    """
    w, size = hyper_counts(m, h, r), comb(m, h)
    tail = 0
    candidates = []
    for k in range(len(w)-1, -1, -1):
        budget = 50-ceildiv(1000*tail, size)
        if budget < 0:
            break
        u = uquantile(m, h, budget)
        candidates.append((u+(m-h)*k, -budget, k, u))
        tail += w[k]
    bound, minus, k, u = min(candidates)
    return bound, -minus, k, u


def observed_score(x, y):
    """h times controls through t minus l times permissions through t, ties grouped."""
    count = Counter()
    for value in x:
        count[value] += len(y)
    for value in y:
        count[value] -= len(x)
    current = top = 0
    for value in sorted(count):
        current += count[value]
        top = max(top, current)
    assert current == 0
    return top


def score_floor(x, y, b, g):
    """Remove b-g smallest controls and g largest allowed observations."""
    remove0 = b-g
    if not (0 <= remove0 < len(x) and 0 <= g < len(y)):
        raise ValueError("arbitrary rows leave no contrast")
    return observed_score(sorted(x)[remove0:], sorted(y)[:len(y)-g])


def invert(m, h, score):
    d = uquantile(m, h, 50)
    simple = max(0, ceildiv(score-d, m-h))
    r = simple
    while directional_critical(m, h, r)[0] < score:
        r += 1
        assert r <= m
    q, a, k, u = directional_critical(m, h, r)
    return dict(score=score, max_control_minus_allowed=F(score, h*(m-h)),
                u950=d, simple_min_failures=simple, min_failures=r,
                previous_bound=directional_critical(m, h, r-1)[0] if r else "",
                critical_at_r=q, u_error_per_1000=a, k_quantile=k, u_quantile=u)


def directional(data):
    all_cases, summary = [], []
    n = len(data)
    for review in ("unbounded", "arm_mean"):
        lo, hi = times(data, review)
        x = [4*v for r, v in zip(data, hi) if not r.a]
        y = [5*v for r, v in zip(data, lo) if r.a]
        for b in (25, 0):
            current = []
            for g in splits(n, len(y), b):
                row = dict(review=review, arbitrary=b, arbitrary_allowed=g,
                           **invert(n-b, len(y)-g, score_floor(x, y, b, g)))
                current.append(row)
            all_cases.extend(current)
            nr = min(row["min_failures"] for row in current)
            simple = min(row["simple_min_failures"] for row in current)
            summary.append(dict(review=review, arbitrary=b, n=n,
                                at_least_below_threshold=nr,
                                at_most_meeting_threshold=n-nr,
                                incidence_upper=F(n-nr, n),
                                deterministic_k_upper=F(n-simple, n)))
    write("directional_splits", all_cases)
    write("directional", summary)


def null_peaks(v, h):
    """All conditional labelings, exact histogram of minimum empirical share.

    At 5*t an already known permission contributes n0. At 4*t a control
    contributes -n1. The former comes first on ties. The queue contains
    labels whose second event has not arrived, in sorted order of time.
    """
    m, l = len(v), len(v)-h
    assert 0 < h < m and min(v) > 0
    events = sorted([(4*t, 1) for t in v]+[(5*t, 0) for t in v])
    hist = {(0, 0, 0): 1}
    seen = active = 0
    for _, first in events:
        new = defaultdict(int)
        if first:
            seen += 1
            active += 1
            for (used, queue, peak), weight in hist.items():
                for label in (0, 1):
                    if seen-l <= used+label <= h:
                        new[used+label, (queue << 1)+label, peak] += weight
        else:
            active -= 1
            mask = (1 << active)-1
            for (used, queue, peak), weight in hist.items():
                pending = queue & mask
                now = l*(used-pending.bit_count())-h*(seen-used)
                new[used, pending, max(peak, now)] += weight
        hist = new
    assert active == 0 and sum(hist.values()) == comb(m, h)
    assert all(a == h and q == 0 for a, q, _ in hist)
    return {F(peak, l*h): w for (_, _, peak), w in hist.items()}


def calibration(data):
    result = []
    lo, hi = times(data, "initial")
    for key in ("developer", "developer_rule"):
        groups = defaultdict(list)
        for i, row in enumerate(data):
            groups[SCREENS[key](row)].append(i)
        e, v, actual, n, cells = F(0), F(0), F(0), 0, 0
        for ix in groups.values():
            h = sum(data[i].a for i in ix)
            size = len(ix)
            if not 0 < h < size:
                continue
            support = null_peaks([lo[i] for i in ix], h)
            mu = sum(t*w for t, w in support.items())/comb(size, h)
            var = sum((t-mu)**2*w for t, w in support.items())/comb(size, h)
            actual += pooled(data, lo, hi, ix=ix)["share_lo"]*size
            e += size*mu
            v += size*size*var
            n += size
            cells += 1
        result.append(dict(by=key, overlap_n=n, groups=cells, true_under_null=0,
                           empirical=actual/n, mean_under_null=e/n,
                           sd_under_null=sqrt(v)/n))
    write("null_calibration", result)


if __name__ == "__main__":
    sample = rows()
    gate(sample)
    directional(sample)
    calibration(sample)
    print("Finished the two exploratory checks.")
