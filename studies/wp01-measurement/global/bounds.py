"""Sharp support bounds for a linear contrast of changes within a pool.

All internal arithmetic is rational. Observations are expressed in percentage
points, not fractions. See the paper for the projection and optimality proof.
"""
from fractions import Fraction as F

ZERO, FULL = F(0), F(100)


def distribute(order, capacity, amount):
    """Merit order for a linear objective, in population-weighted units."""
    allocation = [ZERO] * len(capacity)
    for i in order:
        allocation[i] = min(capacity[i], amount)
        amount -= allocation[i]
    if amount != 0:
        raise ValueError("infeasible mass")
    return allocation


def optimize(coef, mass, q0, q1, maximize=True, monotone=False, radius=200):
    """Return extremum, feasible starting shares and feasible ending shares.

    coef[i] is the signed objective weight. mass[i] gives the weight in each
    published mean. mass=None removes conservation for the entire pool.
    Monotonicity means movement in the direction of the displayed change.
    A nonnegative radius limits the deviation from that displayed change.
    """
    f = list(map(F,coef))
    q0, q1, radius = map(F,(q0,q1,radius))
    if not f or min(q0,q1) < 0 or max(q0,q1) > 100 or radius < 0:
        raise ValueError("invalid input")
    d = q1 - q0
    a, b = max(-FULL,d-radius), min(FULL,d+radius)
    if monotone:
        if d >= 0:
            a = max(a,ZERO)
        if d <= 0:
            b = min(b,ZERO)
    target = f if maximize else [-v for v in f]
    if mass is None:
        change = [b if v > 0 else a if v < 0 else d for v in target]
        x = [max(-v, min(q0,FULL-v)) for v in change]
    else:
        if len(f) != len(mass) or min(mass) <= 0:
            raise ValueError("a positive denominator is needed for every member")
        mass = list(map(F, mass))
        total = sum(mass)
        w = [m/total for m in mass]
        order = sorted(range(len(w)),key=lambda i: target[i]/w[i], reverse=True)
        excess = distribute(order, [(b-a)*t for t in w],d-a)
        y = [a*t+e for t,e in zip(w,excess)]  # weighted signed changes
        limit = min(q1,FULL-q0)
        if sum(max(ZERO,v) for v in y) > limit:
            # The positive-mass budget binds. Trim both ends of the sorted
            # solution, without changing its order, to meet that budget.
            pos = distribute(order,[b*t for t in w],limit)
            neg = distribute(reversed(order),[-a*t for t in w],limit-d)
            if any(p*n for p,n in zip(pos,neg)):
                raise ArithmeticError("binding allocations overlap")
            y = [p-n for p,n in zip(pos,neg)]
        change = [v/t for v,t in zip(y,w)]
        # For a given feasible change, choose starting shares in the remaining
        # boxes. This is a constructive witness for sharpness, not a forecast.
        base = [max(ZERO,-v) for v in y]
        slack = distribute(range(len(w)),[FULL*t-abs(v) for t,v in zip(w,y)],q0-sum(base))
        x = [(u+s)/t for u,s,t in zip(base,slack,w)]
        if sum(t*v for t,v in zip(w,x)) != q0 or sum(y) != d:
            raise ArithmeticError("conservation")
    z = [u+v for u,v in zip(x,change)]
    if not (min(x+z) >= 0 and max(x+z) <= FULL and min(change) >= a and max(change) <= b):
        raise ArithmeticError("support")
    return sum(c*v for c,v in zip(f,change)),x,z


def breakpoint(fun, ceiling=200, steps=42):
    """Smallest radius where a continuous nonincreasing margin reaches zero.

    Return None if the sign cannot change within the support. Otherwise
    return a feasible upper endpoint, accurate to ceiling / 2**steps.
    """
    lo, hi = F(0), F(ceiling)
    if fun(lo) <= 0:
        return lo
    if fun(hi) > 0:
        return None
    for _ in range(steps):
        mid = (lo+hi)/2
        if fun(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return hi
