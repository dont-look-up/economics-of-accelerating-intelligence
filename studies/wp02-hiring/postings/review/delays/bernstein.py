"""Positive polynomial ratios bounded by coefficients on a simplex."""
from fractions import Fraction as F
from itertools import combinations
from math import prod


def ratio(v):
    n = len(v)//2
    return F(prod(v[:n]), prod(v[n:]))


def coefficients(vertices):
    # Expand one product of positive linear forms in barycentric coordinates.
    m = len(vertices)
    result = {(0,)*m: 1}
    for vec in zip(*vertices):
        updated = {}
        for index, c in result.items():
            for j, weight in enumerate(vec):
                key = index[:j]+(index[j]+1,)+index[j+1:]
                updated[key] = updated.get(key, 0)+c*weight
        result = updated
    return result


def upper(vertices):
    n = len(vertices[0])//2
    assert all(min(v) > 0 and len(v) == 2*n for v in vertices)
    if len(vertices) == 1:
        return ratio(vertices[0])
    p = coefficients([v[:n] for v in vertices])
    q = coefficients([v[n:] for v in vertices])
    assert p.keys() == q.keys()
    return max(F(p[k], q[k]) for k in p)


def bisect(simplex):
    """Bisect the longest edge in the observation space."""
    score = lambda pair: sum((x-y)**2 for x, y in zip(simplex[pair[0]], simplex[pair[1]]))
    i, j = max(combinations(range(len(simplex)), 2), key=score)
    assert score((i, j)) > 0
    mid = tuple(F(x+y, 2) for x, y in zip(simplex[i], simplex[j]))
    return [simplex[:h]+[mid]+simplex[h+1:] for h in (i, j)]


def certificate(pieces, eps=F(1, 10**11)):
    """Return a witnessed lower value, a proved upper and number of refinements."""
    lower, arg = max((ratio(v), v) for simplex in pieces for v in simplex)
    active = [(upper(simplex), simplex) for simplex in pieces]
    cuts = 0
    while active:
        k = max(range(len(active)), key=lambda j: active[j][0])
        limit, simplex = active.pop(k)
        assert limit >= lower
        if limit <= lower*(1+eps):
            return lower, limit, arg, cuts
        cuts += 1
        if cuts > 10000:
            raise ArithmeticError('Unresolved simplex')
        for part in bisect(simplex):
            lower, arg = max([(lower, arg)]+[(ratio(v), v) for v in part])
            active.append((upper(part), part))
    raise ArithmeticError('No candidate')


def test():
    # (1+x)(2-x), maximum at an interior mixture on [0,1].
    a, b = (1, 2, 1, 1), (2, 1, 1, 1)
    lo, hi, _, cuts = certificate([[a, b]])
    assert lo == hi == F(9, 4) and cuts == 1
    assert certificate([[a]])[:2] == (2, 2)
    for p in [[a, b], [a, b, (1, 1, 1, 1)]]:
        assert upper(p) >= max(map(ratio, p))
    x = (13, 19, 13, 19)
    assert certificate([[x, (3, 4, 3, 4)]])[:2] == (1, 1)
    assert certificate([[(17, 38, 17, 19), (34, 19, 17, 19)]])[:2] == (F(9,4), F(9,4))


if __name__ == '__main__':
    test()
