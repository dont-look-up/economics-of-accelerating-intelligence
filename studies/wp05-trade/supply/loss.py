"""Reviewer extension. Optimize over category revenues after eliminating margins.

This implementation was written after reading the blinded reviewer's proof.
The algebra differs. Run from the study with python3 -B loss.py.
"""
import argparse
from fractions import Fraction as F
from math import isqrt
from supply import BANDS, calculate, csv_outputs, load, publish


def selection(lo, hi, cost, d):
    """Maximize x*m - y*n, m,n <= 1 and sales times (1-margin) <= cost.

    lo and hi are the two revenue intervals for x and y respectively.
    The shortcuts apply only where the checked inequalities hold.
    """
    a, A = lo
    b, B = hi
    cx, cy = cost
    if not (0 < a <= A <= cx and 0 < b <= B and 2*B <= cy and 0 <= d <= 1):
        raise ValueError("cost or interval assumptions violated")
    candidates = []
    if A >= b:
        candidates.append(("x>=y", A-(1-d)*b, A, b, F(1), 1-d, F(0)))
    if B >= a:
        # For x<=y the objective is bounded by C-y+x(1+d-C/y).
        # It decreases in x, then has one peak at sqrt(a*C) in y.
        floor = max(a, b)
        if a*cy >= B*B:
            y, gap, loc = B, F(0), "upper"
        elif a*cy <= floor*floor:
            y, gap, loc = floor, F(0), "lower"
        else:
            scale = 10**15
            y = F(isqrt(int(a*cy*scale*scale)), scale)
            if not floor <= y < B or not y*y <= a*cy < (y+F(1, scale))**2:
                raise ArithmeticError("square root enclosure")
            # At the stationary point the objective is C+a(1+d)-2sqrt(aC).
            gap = a*cy/y - y
            if not 0 <= gap < F(1, 10**9):
                raise ArithmeticError("stationary approximation outside tolerance")
            loc = "interior"
        n = 1-cy/y
        m = n+d
        if m > 1 or a*(1-m) > cx:
            raise ArithmeticError("relaxation not attainable")
        candidates.append((loc, a*m-y*n, a, y, m, n, gap))
    winner = max(candidates, key=lambda z: z[1])
    if any(z[0] != winner[0] and z[1]+z[6] > winner[1] for z in candidates):
        raise ArithmeticError("cannot certify winner")
    return winner


def compute():
    g = load("groups")
    base = calculate()
    levels = [g[i]["tsmc_net_revenue_twdm"] for i in (2024, 2025)]
    costs = [t-g[i]["tsmc_operating_income_twdm"] for t, i in zip(levels, (2024, 2025))]
    losses, regional = [], []
    for name, bands in BANDS.items():
        r0, r1 = [(a*t, b*t) for t, (a, b) in zip(levels, bands)]
        for direction, (x, y, c) in enumerate(((r1, r0, costs[::-1]), (r0, r1, costs))):
            # Each feasible branch is affine in d. Dominance at both endpoints
            # certifies the same branch on the entire interval.
            left = selection(x, y, c, F(0))
            right = selection(x, y, c, F(1))
            if left[0] != right[0]:
                raise ArithmeticError("requires interior breakpoint analysis")
            for d in (F(0), F(".10"), F(".25"), F(1)):
                loc, obj, rx, ry, mx, my, gap = selection(x, y, c, d)
                if obj != (1-d)*left[1]+d*right[1]:
                    raise ArithmeticError("interpolation")
                row, = [r for r in base["frontier"] if r["scope"] == name
                        and r["max_margin_drift"] == d]
                if direction == 0 and not (loc == "x>=y" and obj == row["upper_twdm"]):
                    raise ArithmeticError("upper bound now differs")
                if direction == 1 and -obj > row["lower_twdm"]:
                    raise ArithmeticError("wrong nesting of intervals")
                losses.append(dict(scope=name, max_margin_drift=d,
                                   bound="upper" if direction == 0 else "lower",
                                   change_twdm=obj if direction == 0 else -obj,
                                   start_sales_twdm=ry if direction == 0 else rx,
                                   end_sales_twdm=rx if direction == 0 else ry,
                                   start_margin=my if direction == 0 else mx,
                                   end_margin=mx if direction == 0 else my,
                                   branch=loc, witness_max_gap_before_display=(
                                       "under 1e-9" if gap else "0")))
    for row in base["geography"]:
        if row["region"] not in ("Taiwan + South Korea", "China"):
            continue
        total, region = row["global_change_eurm"], row["block_change_eurm"]
        regional.append(dict(region=row["region"], start=row["start"], end=row["end"],
                             end_year_threshold=row["fraction_erasing_growth"],
                             common_fraction_needed=total/region if region >= total else None,
                             feasible_common=int(region >= total)))
    return {"loss": losses, "persistent": regional}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    publish(csv_outputs(compute()), p.parse_args().write)
    print("Sales optimization and paired regional stress complete")
