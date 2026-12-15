"""Exact partial identification with shared status and geographic totals."""
from dataclasses import dataclass
from fractions import Fraction as Q
from common import require

ZERO = Q(0)
ONE = Q(1)
P = Q(4, 5)
QPORT = Q(1, 2)
PAY_F = Q(40, 105)
PAY_P = Q(1, 3)
SPLIT = {'X45': ('CHN', 'X04', 'XA1'), 'X56': ('IND', 'X03', 'X99')}


def ratio(a, b):
    return Q(a) / b if b else None


@dataclass
class Row:
    name: str
    E: int
    I: int
    known: dict
    missing: frozenset
    residual: Q

    @property
    def F(self):
        return self.E - self.I

    @classmethod
    def build(cls, name, E, I, members, levels):
        amounts = {k: Q(levels[k]) for k in sorted(members) if k in levels}
        missing = frozenset(members - amounts.keys())
        unassigned = E - sum(amounts.values())
        require(E > 0 and 0 <= I <= E and all(v > 0 for v in amounts.values()), name + ' capacity')
        if missing:
            require(unassigned >= 0, name + ' negative residual')
        else:
            # In split rows the printed total is itself a difference of two levels.
            tolerance = (len(amounts) + (2 if name.endswith('_rest') else 1)) / Q(2)
            require(abs(unassigned) <= tolerance, name + ' inconsistent levels')
            amounts = {k: v * E / (E - unassigned) for k, v in amounts.items()}
            unassigned = ZERO
        require(sum(amounts.values()) + unassigned == E, 'row does not close')
        return cls(name, E, I, amounts, missing, unassigned)

    def available(self, selected):
        named = sum((v for k, v in self.known.items() if k in selected), ZERO)
        lo = named + (self.residual if self.missing <= selected else 0)
        hi = named + (self.residual if self.missing & selected else 0)
        require(0 <= lo <= hi <= self.E, 'geographic capacity')
        return lo, hi

    def locked(self, rates, grid):
        # National rate in percent, grid in thousandths of a percentage point.
        d = Q(grid, 100000)
        f, i = {}, {}
        for k, v in self.known.items():
            if k in rates:
                r = rates[k] / 100
                f[k] = v * max(ZERO, 1 - r - d)
                i[k] = v * max(ZERO, r - d)
        return f, i

    def violations(self, locked):
        f, i = locked
        return max(ZERO, sum(f.values()) - self.F), max(ZERO, sum(i.values()) - self.I)

    def endpoints(self, selected, locked=None):
        # Endpoints are (formal,informal) pairs. Each is jointly attainable.
        lo, hi = self.available(selected)
        known_f, known_i = locked if locked is not None else ({}, {})
        f0 = sum((v for k, v in known_f.items() if k in selected), ZERO)
        i0 = sum((v for k, v in known_i.items() if k in selected), ZERO)
        f, i = self.F - sum(known_f.values()), self.I - sum(known_i.values())
        a, b = lo - f0 - i0, hi - f0 - i0
        require(f >= 0 and i >= 0 and 0 <= a <= b <= f + i <= self.E, 'infeasible locks')
        low = (f0 + max(ZERO, a - i), i0 + min(b, i))
        high = (f0 + min(b, f), i0 + max(ZERO, a - f))
        for x, y in (low, high):
            require(lo <= x + y <= hi and f0 <= x <= f0 + f and i0 <= y <= i0 + i,
                    'infeasible support endpoint')
        return low, high


def pair_sum(endpoints):
    return tuple(tuple(sum((v[j][k] for v in endpoints), ZERO) for k in range(2)) for j in range(2))


def totals(rows, selected, locks=None):
    pairs = [r.endpoints(selected, None if locks is None else locks[r.name]) for r in rows]
    return pair_sum(pairs)


def quantities(rows, selected):
    a, b = zip(*(r.available(selected) for r in rows))
    return sum(a, ZERO), sum(b, ZERO)


def check_geography(frame):
    m = frame.model
    named = {k for k in m if not m[k]['I']}
    require(named <= set(frame.detail), 'unassigned individual ILO geography')
    rates = []
    for code, row in sorted(m.items()):
        if row['I']:
            gap = Q(row['pct']) - Q(100 * int(row['I']), int(row['E']))
            require(abs(gap) <= Q(1, 2000), 'printed employment rate mismatch ' + code)
            rates.append((code, gap))
    audits = []
    for d, members in frame.roster.items():
        missing = sorted(members - named)
        for field in ('E', 'Unemployed', 'youthE', 'modern'):
            by = frame.modern if field == 'modern' else {k: int(r[field]) for k, r in m.items()}
            absent = sorted(members - by.keys()) if field == 'modern' else missing
            known = sum(by[k] for k in members if k in by)
            diff = by[d] - known
            tolerance = Q(1 + len(members) - len(absent), 2)
            require(diff >= 0 if absent else abs(diff) <= tolerance, 'roster failure ' + d + field)
            audits.append((d, field, by[d], known, diff, tolerance, ' '.join(absent)))
    extra = []
    for field in ('E', 'Unemployed', 'youthE', 'I', 'modern'):
        by = frame.modern if field == 'modern' else {k: int(r[field]) for k, r in m.items() if r[field]}
        diff = by['X01'] - sum(by[d] for d in frame.roster)
        require(2 * abs(diff) <= len(frame.roster)+1, 'world closure ' + field)
        extra.append(('world', field, diff, Q(1 + len(frame.roster), 2)))
        if field == 'modern':
            continue
        both = 0
        for k, inc, exc in SPLIT.values():
            x = by[inc] - by[exc]
            both += x
            if field != 'I':
                require(2 * abs(x - by[k]) <= 3, 'subtraction ' + k + field)
                extra.append((k, field, x - by[k], Q(3, 2)))
        diff = by['X01'] - by['X98'] - both
        require(abs(diff) <= 3, 'joint subtraction ' + field)
        extra.append(('both', field, diff, Q(3)))
    return audits, rates, extra


def model_rows(frame, scheme='split'):
    require(scheme in ('world', 'regional', 'split', 'modern'), 'row system')
    modern = scheme == 'modern'
    m = frame.model
    roster = {'X01': frozenset(frame.detail)} if scheme == 'world' else frame.roster
    E = frame.modern if modern else {k: int(v['E']) for k, v in m.items()}
    I = {k: 0 if modern else int(v['I']) for k, v in m.items() if v['I']}
    rows = []
    for d, group in roster.items():
        if scheme == 'split' and d in SPLIT:
            k, inc, exc = SPLIT[d]
            ik = I[inc] - I[exc]
            rows.append(Row.build(k, E[k], ik, {k}, E))
            rows.append(Row.build(d + '_rest', E[d] - E[k], I[d] - ik, group - {k}, E))
        else:
            rows.append(Row.build(d, E[d], I[d], group, E))
    require(sum(r.E for r in rows) == sum(E[d] for d in roster), 'split employment closure')
    require(sum(r.I for r in rows) == sum(I[d] for d in roster), 'split informal closure')
    return rows


def policy(f, i, risk=ONE):
    """Formal share, paid-person difference, equal-envelope relief difference."""
    x = ratio(f * risk, f * risk + i)
    if x is None:
        return None, None, None
    return x, P*x - QPORT, min(P*x, PAY_F) - PAY_P


def crossing(f, i, share):
    return ratio(share * i, (1-share) * f)


def calibrate(row, rates):
    def feasible(j):
        return not any(row.violations(row.locked(rates, j)))
    lo, hi = -1, 100000
    while hi > lo + 1:
        mid = (lo + hi)//2
        if feasible(mid):
            hi = mid
        else:
            lo = mid
    require(feasible(hi) and not (hi and feasible(hi - 1)), 'minimum SDG slack')
    return hi
