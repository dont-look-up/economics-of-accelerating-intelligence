"""Overlapping membership constraints. Variables and margins in half persons."""
from common import F, require
from overlap import base

ROW_METHODS = ('partition', 'regional', 'clubs', 'qualified', 'geographic', 'arithmetic')


def coefficients(c, method, field='I', survey=None, slack=0, single=None):
    """Return Ax<=b, original country lower bounds and corresponding country order."""
    require(field in ('I', 'Unemployed', 'youthE') and method in ROW_METHODS, 'LP scenario')
    support = base(c, method)
    extra = field != 'I'
    if single is not None:
        require(method == 'partition' and single not in support, 'invalid extra constraint')
        support[single] = base(c, 'qualified')[single]
    countries = sorted(c.detail)
    n = len(countries)
    loc = {k: j for j, k in enumerate(countries)}
    # In the single-measure audits, represent the reported levels by x plus a floor.
    floor = [2*int(c.model[k][field if extra else 'E']) - 1 if k in c.model else 0 for k in countries]
    rules = []
    for j, k in enumerate(countries):
        if k in c.model:
            rules.append(({j: 1}, 2))
        if not extra:
            rules.append(({j: -1, j+n: 1}, floor[j]))
    for d, group in sorted(support.items()):
        ids = sorted(loc[k] for k in group)
        targets = [(field, 0)] if extra else [('E', 0), ('I', n)]
        for var, offset in targets:
            total = 2*int(c.model[d][var])
            if not offset:
                total -= sum(floor[j] for j in ids)
            for s in (1, -1):
                rules.append(({j+offset: s for j in ids}, 1 + s * total))
    if survey is not None:
        require(not extra and survey in ('latest', 'strict'), 'auxiliary survey metadata')
        for k, (year, rate) in sorted(c.nat['informal'].items()):
            if k not in loc or k not in c.model or (survey == 'strict' and year != 2024):
                continue
            j = loc[k]
            for sign in (1, -1):
                bound = F(rate)/100 + sign*F(slack, 100000)
                if not 0 < bound < 1:
                    continue
                p, q = bound.numerator*sign, bound.denominator*sign
                rules.append(({j: -p, j+n: q}, p*floor[j]))
    return rules, floor, countries


def share(vec, floor, ids):
    e = sum(vec[j] + floor[j] for j in ids)
    i = sum(vec[j + len(floor)] for j in ids)
    require(e > 0 and 0 <= i <= e, 'invalid candidate share')
    return F(e - i) / e


def objective(x, ids, floor, direction):
    # Maximize sign times (denominator * F - numerator * E).
    require(direction in (-1, 1), 'direction')
    d, v = x.denominator, x.numerator
    a = {j: direction*(d-v) for j in ids}
    a.update({j + len(floor): -direction*d for j in ids})
    return a, sum(floor[j]*a[j] for j in ids)


def verify_linear(rules, n, primal, dual=None, target=None):
    """Proof by substitution only. No pivot, tolerance or numerical rank decision."""
    if primal is not None:
        require(len(primal) == n and min(primal) >= 0, 'negative or wrong dimension')
        for a, b in rules:
            require(sum(value*primal[j] for j, value in a.items()) <= b, 'constraint failure')
        if dual is None:
            return
    require(dual is not None and all(0 <= j < len(rules) and v >= 0 for j, v in dual.items()),
            'invalid certificate multiplier')
    combined = [0] * n
    cap = 0
    for key, value in dual.items():
        a, b = rules[key]
        cap += b * value
        for j, entry in a.items():
            combined[j] += value * entry
    if primal is None:
        require(min(combined) >= 0 and cap < 0, 'no contradiction in certificate')
        return
    costs, offset = target
    require(all(v >= costs.get(j, 0) for j, v in enumerate(combined)), 'invalid dual dominance')
    require(cap + offset == 0 and sum(v*primal[j] for j, v in costs.items()) + offset == 0,
            'nonzero certified gap')
