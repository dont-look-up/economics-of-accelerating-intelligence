"""Post-review display diagnostics. Exact arithmetic on closed rounding boxes."""
from fractions import Fraction as F
from tables import index, write, require
from korea import CUTS, BINS

HALF = F(1, 2)


def box(center, terms=1):
    return center - terms*HALF, center + terms*HALF


def sum_box(a, b):
    return a[0] + b[0], a[1] + b[1]


def overlap(a, b):
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    require(lo <= hi, (a, b))
    return lo, hi


def compatible(total, part, rest):
    """Feasible extrema of part and part/total subject to part+rest=total.

    At fixed total, part lies in [max(part.lo,total-rest.hi),
    min(part.hi,total-rest.lo)]. Each active endpoint divided by total
    is monotone between kinks.
    """
    lo, hi = overlap(total, sum_box(part, rest))
    require(lo > 0, (lo, hi))
    levels, ratios = [], []
    for t in [lo, hi, part[0]+rest[1], part[1]+rest[0]]:
        if lo <= t <= hi:
            for p in overlap(part, (t-rest[1], t-rest[0])):
                levels.append(p)
                ratios.append(100*p/t)
    return (min(levels), max(levels)), (min(ratios), max(ratios))


def rate(r):
    g = overlap(box(r['G']), sum_box(box(r['N']), box(r['H'])))
    return compatible(g, box(r['U']), box(r['E']))[1]


def timing(r, i):
    bins = [r[k] for k in BINS]
    b = box(sum(bins[:i]), i)
    c = box(sum(bins[i:]), len(bins)-i)
    possible, cond = compatible(box(r['W']), b, c)
    g = box(r['G'])
    return cond, (100*possible[0]/g[1], 100*possible[1]/g[0])


def diff(a, b):
    return float(b[0]-a[1]), float(b[1]-a[0])


def run(out):
    data = index('kr_15_29')
    changes = []
    for s in [2022, 2025]:
        lo, hi = diff(rate(data[s]), rate(data[2026]))
        changes.append(dict(start=s, end=2026, measure='U_over_G',
                            months=None, low_pp=lo, high_pp=hi))
        for i, c in enumerate(CUTS, 1):
            b0 = timing(data[s], i)
            b1 = timing(data[2026], i)
            for name, before, after in zip(['B_over_W', 'B_over_G'], b0, b1):
                lo, hi = diff(before, after)
                changes.append(dict(start=s, end=2026, measure=name,
                                    months=c, low_pp=lo, high_pp=hi))
    write(out, 'display', changes)
