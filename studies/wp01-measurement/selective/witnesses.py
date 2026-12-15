"""Aggregate certificates for the original endpoints, not new tests."""
from bisect import bisect_left, bisect_right
from fractions import Fraction as F

from analysis import METHODS, pooled, times, write
from trial import gate, rows


def counts(x, y):
    """Upper endpoint witness, break ties by earliest minute."""
    points = set(x)
    return max(((F(bisect_right(x, t), len(x))-F(bisect_right(y, 4*t/5), len(y)),
                 -t, bisect_right(x, t), bisect_right(y, 4*t/5)) for t in points))


def opposite(x, y):
    """Every permitted value contributes at most its remaining control mass."""
    return max([F(0)]+[F(bisect_right(y, t), len(y)) -
                       F(bisect_left(x, 5*t/4), len(x)) for t in y])


def integral(x, y, l, r, high):
    """Integrate the upper or lower event bound P(T1 <= u < T0)."""
    breaks = sorted({l, r}|{v for v in x+y if l < v < r})
    result = F(0)
    for t, u in zip(breaks, breaks[1:]):
        fx = F(bisect_right(x, t), len(x))
        fy = F(bisect_right(y, t), len(y))
        result += (u-t)*(min(fy, 1-fx) if high else max(0, fy-fx))
    return result


def certificates(data):
    cuts, bands = [], []
    for method in METHODS:
        lo, hi = times(data, method)
        xlo, xhi, ylo, yhi = [sorted(v for aa, v in zip(data, endpoint)
                                    if aa.a == z)
                             for z in (0, 1) for endpoint in (lo, hi)]
        check = pooled(data, lo, hi)
        gap, minus_t, x_count, y_count = counts(xhi, ylo)
        assert 1-gap == check["share_hi"]
        assert opposite(xlo, yhi) == check["share_lo"]
        cuts.append(dict(review=method, control_cut=-minus_t, permission_cut=-4*minus_t/5,
                         control_at_most=x_count, control_n=len(xhi),
                         permission_at_most=y_count, permission_n=len(ylo),
                         unmatched=gap, incidence_upper=1-gap))
        rows_here = []
        for l in range(0, 240, 60):
            rows_here.append(dict(review=method, from_minutes=l, to_minutes=l+60,
                                  low_contribution=integral(xlo, yhi, l, l+60, False),
                                  high_contribution=integral(xhi, ylo, l, l+60, True)))
        assert sum(u["low_contribution"] for u in rows_here) == check["gain_lo"]
        assert sum(u["high_contribution"] for u in rows_here) == check["gain_hi"]
        bands.extend(rows_here)
    write("witness_cuts", cuts)
    write("witness_areas", bands)


if __name__ == "__main__":
    sample = rows()
    gate(sample)
    certificates(sample)
