"""Finite-population simultaneous CDF bands with an unlabelled block component.

All path counts and critical values are integers. The true number assigned
in the fair part is conditioned on, never estimated. A union of confidence
sets over feasible unobserved splits includes that true conditional set.
"""
from functools import lru_cache
from math import comb, inf

from pairing import capped_mean, envelope


def ceildiv(a, b):
    return -(-a//b)


def paths(m, h, d):
    """Count length-m strings with h ones and |m*s_k-h*k| <= d at every prefix."""
    if not 0 <= h <= m:
        raise ValueError("count outside support")
    if d < 0:
        return 0
    p = [1]+[0]*h
    for k in range(1, m+1):
        lo = max(0, k-(m-h), ceildiv(h*k-d, m))
        hi = min(k, h, (h*k+d)//m)
        q = [0]*(h+1)
        for r in range(lo, hi+1):
            q[r] = p[r]+(p[r-1] if r else 0)
        p = q
    return p[h]


@lru_cache(None)
def critical(m, h, inv_alpha=120):
    """1/inv_alpha is the allowed two-sided path crossing probability."""
    if not 0 <= h <= m or inv_alpha <= 1:
        raise ValueError("critical value")
    if h > m-h:
        return critical(m, m-h, inv_alpha)
    space = comb(m, h)
    goal = (inv_alpha-1)*space
    lo, hi = -1, h*(m-h)
    while hi-lo > 1:
        mid = (lo+hi)//2
        if paths(m, h, mid)*inv_alpha >= goal:
            hi = mid
        else:
            lo = mid
    assert paths(m, h, lo)*inv_alpha < goal <= paths(m, h, hi)*inv_alpha
    return hi


def splits(n, a, b):
    """Possible numbers in this arm among b arbitrary rows."""
    return range(max(0, a-(n-b)), min(a, b)+1)


@lru_cache(None)
def maps(n, a, b=25, inv_alpha=120, arbitrary_in_arm=None):
    """Count envelopes indexed by the observed arm count s at a cut.

    n released, a released in this arm, b arbitrary assignments, g arbitrary
    in this arm, m fair, h fair in this arm. At most b-g additional unknown
    arbitrary outcomes can be below the cut. The true rank k among m has
    r=s-j observed hits when j arbitrary observed outcomes are below the cut.
    """
    if not (0 <= a <= n and 0 <= b < n):
        raise ValueError("arm/block sizes")
    low, high = [n]*(a+1), [0]*(a+1)
    m = n-b
    possible = splits(n, a, b)
    if arbitrary_in_arm is not None:
        if arbitrary_in_arm not in possible:
            raise ValueError("infeasible treatment split")
        possible = [arbitrary_in_arm]
    for g in possible:
        h = a-g
        d = critical(m, h, inv_alpha)
        for s in range(a+1):
            for j in range(max(0, s-h), min(g, s)+1):
                r = s-j
                kmin = max(r, ceildiv(m*r-d, h)) if h else 0
                kmax = min(m-h+r, (m*r+d)//h) if h else m
                if kmin <= kmax:
                    low[s] = min(low[s], kmin+j)
                    high[s] = max(high[s], kmax+j+b-g)
    assert low == sorted(low) and high == sorted(high)
    assert all(s <= low[s] <= high[s] <= n-a+s for s in range(a+1))
    return low, high


def quantiles(n, b, lower, upper, cap=inf, zeros=0, inv_alpha=120,
              arbitrary_in_arm=None, all_zeros=False):
    """Invert the count bands to lower and upper order statistics.

    Unknown support is in [0,cap]. The lower endpoint 0 relaxes strict
    positivity of times. For policy products the number of mandatory zeros
    is known from preassignment forecasts across both arms.
    """
    if len(lower) != len(upper) or not 0 <= zeros <= n:
        raise ValueError("support")
    lcount, ucount = maps(n, len(lower), b, inv_alpha, arbitrary_in_arm)
    if all_zeros and zeros:
        j = upper.count(0)
        if j > zeros or lower.count(0) != j:
            raise ValueError("ambiguous structural zeros")
        # At every positive observed rank s all K structural zeros and s-j
        # assigned positives are known. Never mutate the memoized sequence.
        lcount = [max(q, zeros+i-j) if i >= j else q
                  for i, q in enumerate(lcount)]

    qlow = [0]*ucount[0]
    for s, x in enumerate(sorted(lower), 1):
        qlow.extend([x]*(ucount[s]-ucount[s-1]))
    qhigh = [0]*lcount[0]
    for s, x in enumerate(sorted(upper), 1):
        qhigh.extend([x]*(lcount[s]-lcount[s-1]))
    qhigh.extend([cap]*(n-lcount[-1]))
    assert len(qlow) == len(qhigh) == n
    qlow[:zeros] = [0]*zeros
    qhigh[:zeros] = [0]*zeros
    if any(x > y for x, y in zip(qlow, qhigh)):
        raise ValueError("empty order-statistic confidence set")
    return qlow, qhigh


def project(data, lower, upper, b, cap=240, pct=20, split=None, all_zeros=False):
    """Six marginal orderings with a 95% simultaneous coverage guarantee."""
    n = len(data)
    groups = [[i for i, row in enumerate(data) if row.a == a] for a in (0, 1)]
    support = []
    possible = (None, None) if split is None else (b-split, split)
    for g, inds in zip(possible, groups):
        support.extend(quantiles(n, b, [lower[i] for i in inds],
                                 [upper[i] for i in inds], arbitrary_in_arm=g))
    result = envelope(*support, pct, cap)

    for p, key in [(True, "vs_never"), (False, "vs_always")]:
        keep = [r.eligible(pct) == p for r in data]
        products = []
        for g, inds in zip(possible, groups):
            lo = [min(lower[i], cap) if keep[i] else 0 for i in inds]
            hi = [min(upper[i], cap) if keep[i] else 0 for i in inds]
            qlo, qhi = quantiles(n, b, lo, hi, cap, zeros=keep.count(False),
                                  arbitrary_in_arm=g, all_zeros=all_zeros)
            products.append((capped_mean(qlo, cap), capped_mean(qhi, cap)))
        left, right = products if p else products[::-1]
        result[key+"_lo"] = left[0]-right[1]
        result[key+"_hi"] = left[1]-right[0]
    return result
