"""Small exact sparse simplex. Every reported optimum has a separate certificate.

Rows are a*x <= b for nonnegative x. Original variables precede slacks.
Dictionary convention: basic variable = rhs minus row times nonbasic variables.
"""
from fractions import Fraction as F
from common import require


def div(a, b):
    if b == 1:
        return a
    if b == -1:
        return -a
    if isinstance(a, int) and isinstance(b, int) and not a % b:
        return a // b
    return F(a) / b


def reduce_row(row, terms, scale):
    if not scale:
        return
    for k, v in terms.items():
        t = row.get(k, 0) - (v if scale == 1 else -v if scale == -1 else v * scale)
        if t:
            row[k] = t
        else:
            row.pop(k, None)


class Tableau:
    def __init__(self, n, constraints):
        self.n = n
        self.rows = {n+i: (rhs, a.copy()) for i, (a, rhs) in enumerate(constraints)}
        self.iterations = 0
        self.cost = {}
        self.value = 0

    def clone(self):
        new = Tableau(self.n, [])
        new.rows = {i: (b, a.copy()) for i, (b, a) in self.rows.items()}
        return new

    def primal(self):
        return [self.rows.get(k, (0,))[0] for k in range(self.n)]

    def dual(self):
        return {k-self.n: -v for k, v in self.cost.items() if k >= self.n and v}

    def pivot(self, leave, enter):
        b, row = self.rows.pop(leave)
        pivot = row.pop(enter)
        row[leave] = 1
        t = div(b, pivot)
        if pivot != 1:
            row = {k: div(v, pivot) for k, v in row.items()}
        for k, (rhs, old) in self.rows.items():
            value = old.pop(enter, 0)
            if value:
                reduce_row(old, row, value)
                if t:
                    self.rows[k] = (rhs - value*t, old)
        self.rows[enter] = t, row
        value = self.cost.pop(enter, 0)
        if value:
            self.value += value*t
            reduce_row(self.cost, row, value)
        self.iterations += 1
        require(self.iterations <= 20000, 'excessive simplex pivots')

    def feasible(self):
        # Dual simplex at zero objective. Bland rule on both sides.
        require(not self.cost, 'zero objective required')
        while True:
            leave = min((k for k, (b, row) in self.rows.items() if b < 0), default=None)
            if leave is None:
                return None
            b, row = self.rows[leave]
            enter = min((k for k, v in row.items() if v < 0), default=None)
            if enter is None:
                # A nonnegative combination of original inequalities with negative RHS.
                y = {k-self.n: v for k, v in row.items() if k >= self.n and v}
                if leave >= self.n:
                    y[leave-self.n] = 1
                return y
            self.pivot(leave, enter)

    def maximize(self, objective):
        self.cost = {k: v for k, v in objective.items() if v}
        self.value = 0
        for k in sorted(objective):
            if k in self.rows:
                scale = self.cost.pop(k, 0)
                b, row = self.rows[k]
                self.value += scale * b
                reduce_row(self.cost, row, scale)
        while True:
            enter = min((k for k, v in self.cost.items() if v > 0), default=None)
            if enter is None:
                return self.value
            limiting = min(((div(b, row[enter]), k) for k, (b, row) in self.rows.items()
                            if row.get(enter, 0) > 0), default=None)
            require(limiting is not None, 'unbounded objective')
            self.pivot(limiting[1], enter)
