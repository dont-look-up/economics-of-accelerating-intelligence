"""Compute primal and dual witnesses. Replay checks need no optimizer."""
from fractions import Fraction as Q

from simplex import Tableau
from polytope import coefficients, share, objective, verify_linear
from common import require


def solve(basis, constraints, floor, ids, direction):
    v = Q(1, 2)
    work = basis.clone()
    for _ in range(15):
        costs, offset = objective(v, ids, floor, direction)
        value = work.maximize(costs)
        vec = work.primal()
        x = share(vec, floor, ids)
        if value + offset == 0:
            require(x == v, 'incorrect fractional optimum')
            verify_linear(constraints, 2*len(floor), vec, work.dual(), (costs, offset))
            return x, vec, work.dual(), work.iterations
        v = x
    raise ValueError('no fractional optimum within 15 iterations')


def prepare(c, method, field='I', survey=None, slack=0, single=None):
    constraints, floor, codes = coefficients(c, method, field, survey, slack, single)
    n = len(floor) * (2 if field == 'I' else 1)
    tab = Tableau(n, constraints)
    conflict = tab.feasible()
    verify_linear(constraints, n, tab.primal() if conflict is None else None, conflict)
    return tab, conflict, constraints, floor, codes


if __name__ == '__main__':
    import sys
    import time
    from cohorts import Frame
    c = Frame()
    start = time.monotonic()
    method = sys.argv[1] if len(sys.argv)>1 else 'qualified'
    survey, slack = (sys.argv[2], int(sys.argv[3])) if len(sys.argv)>2 else (None, 0)
    tab, conflict, rs, floor, codes = prepare(c, method, 'I', survey, slack)
    print('feasibility', method, survey, slack, len(rs), tab.iterations, time.monotonic()-start,
          'infeasible' if conflict else 'feasible', flush=True)
    if not conflict:
        for mask in (c.main, c.main - {'IND'}):
            for direction in (-1, 1):
                x, p, d, steps = solve(tab, rs, floor, {j for j, k in enumerate(codes) if k in mask}, direction)
                print('bounds', len(mask), direction, steps, x, float(x), len(d), time.monotonic()-start,flush=True)
