"""Exact transport of two empirical marginals. No study-specific data or imports."""
from fractions import Fraction as F
from math import inf, lcm


def _inputs(x, y):
    """Common integer mass per support point. Avoid actual LCM-sized arrays."""
    if not x or not y:
        raise ValueError("comparable arms required")
    total = lcm(len(x), len(y))
    return total, total // len(x), total // len(y)


def favorable(x, y, pct):
    """Control x, permission y. Zero threshold means strict improvement."""
    if not 0 <= pct < 100:
        raise ValueError("threshold")
    if x == y == inf:
        raise ValueError("two infinite endpoints")
    if pct:
        return x > 0 and 100*y <= (100-pct)*x
    return y < x


def max_event(control, allowed, pct, yes):
    """Match favorable pairs upwards, unfavorable pairs downwards.

    The hardest unmatched x is first. If its easiest remaining y cannot
    serve it, discard that x. Otherwise matching the two is optimal by
    exchanging partners without making the other x harder to serve.
    """
    total, wx, wy = _inputs(control, allowed)
    x = sorted(control, reverse=not yes)
    y = sorted(allowed, reverse=not yes)
    i = j = mass = 0
    a, b = wx, wy
    while i < len(x) and j < len(y):
        if favorable(x[i], y[j], pct) == yes:
            d = min(a, b)
            mass += d
            a -= d
            b -= d
        else:
            a = 0
        if not a:
            i += 1
            a = wx
        if not b:
            j += 1
            b = wy
    return F(mass, total)


def rank_gain(control, allowed, cap, reverse):
    """Gross savings. Opposite ranks maximize the positive part."""
    total, wx, wy = _inputs(control, allowed)
    x, y = sorted(control), sorted(allowed, reverse=reverse)
    i = j = 0
    mass = F(0)
    a, b = wx, wy
    while i < len(x) and j < len(y):
        d = min(a, b)
        c, t = min(x[i], cap), min(y[j], cap)
        if c == t == inf:
            raise ValueError("two infinite endpoints")
        mass += d * max(0, c-t)
        a -= d
        b -= d
        if not a:
            i += 1
            a = wx
        if not b:
            j += 1
            b = wy
    assert i == len(x) and j == len(y)
    return mass/total


def capped_mean(values, cap):
    return sum((min(v, cap) for v in values), F(0))/len(values)


def envelope(xlo, xhi, ylo, yhi, pct=20, cap=240):
    """Sharp point-marginal endpoints, or outer projections of marginal bands.

    Each input vector is an empirical distribution, not matched pairs.
    Endpoint movements are monotone in each arm. The loss reverses the arms.
    """
    if len(xlo) != len(xhi) or len(ylo) != len(yhi) or cap <= 0:
        raise ValueError("incompatible marginal support")
    for lower, upper in [(xlo, xhi), (ylo, yhi)]:
        if any(not 0 <= a <= b or a == inf
               for a, b in zip(sorted(lower), sorted(upper))):
            raise ValueError("unordered endpoints")
    result = dict(
        share_lo=1-max_event(xlo, yhi, pct, False),
        share_hi=max_event(xhi, ylo, pct, True),
        gain_lo=rank_gain(xlo, yhi, cap, False),
        gain_hi=rank_gain(xhi, ylo, cap, True),
        loss_lo=rank_gain(ylo, xhi, cap, False),
        loss_hi=rank_gain(yhi, xlo, cap, True),
        net_lo=capped_mean(xlo, cap)-capped_mean(yhi, cap),
        net_hi=capped_mean(xhi, cap)-capped_mean(ylo, cap),
    )
    for key in ("share", "gain", "loss", "net"):
        assert result[key+"_lo"] <= result[key+"_hi"]
    assert 0 <= result["share_lo"] <= result["share_hi"] <= 1
    assert 0 <= result["gain_lo"] <= result["gain_hi"] <= cap
    assert 0 <= result["loss_lo"] <= result["loss_hi"] <= cap
    if xlo == xhi and ylo == yhi:
        for end in ("lo", "hi"):
            assert result["gain_"+end]-result["loss_"+end] == result["net_"+end]
    return result
