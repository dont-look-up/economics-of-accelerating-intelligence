"""Construct and check exact optimization certificates for the exploratory extension."""
import argparse
import json
from pathlib import Path
from cohorts import Frame
from common import F, INPUT, RESULTS, require, make, compare, dec
from margins import policy
from polytope import coefficients, objective, verify_linear, share, ROW_METHODS

PROOFS = INPUT.parent / 'certificates'
METHODS = ROW_METHODS + ('latest', 'strict')
FIXED = (0, 5000, 10000, 20000)


def number(v):
    return int(v) if v.denominator == 1 else str(v)


def pack(y):
    return {str(k): number(v) for k, v in sorted(y.items())}


def unpack(w):
    return {int(k): F(v) for k, v in w.items()}


def support(c, label):
    return {'all': c.codes, 'AXTU': c.main, 'outside': c.codes - c.main,
            'minusIND': c.main - {'IND'}, 'strict': c.alternatives['strict'],
            'AX': c.samples['AX'], 'AXT': c.samples['AXT'],
            'AXTUH': c.samples['AXTUH']}[label]


def labels(method):
    if method in ('latest', 'strict'):
        return ['AXTU']
    if method == 'qualified':
        return ['all', 'AXTU', 'outside', 'minusIND', 'strict', 'AX', 'AXT', 'AXTUH']
    return ['AXTU', 'outside', 'minusIND']


def indexes(c, codes, label):
    chosen = support(c, label)
    return [i for i, k in enumerate(codes) if k in chosen]


def generate(c, method):
    from optimize import prepare, solve
    survey = method if method not in ROW_METHODS else None
    target = method if survey is None else 'qualified'
    doc = {'method': method, 'constraints': target, 'cases': {}}
    store = {}
    def setup(grid):
        if grid not in store:
            store[grid] = prepare(c, target, 'I', survey, grid)
            tab, conflict = store[grid][:2]
            print(method, grid, 'incompatible' if conflict else 'compatible', tab.iterations, flush=True)
        return store[grid]
    if survey is not None:
        lo, hi = -1, 100000
        require(not setup(hi)[1], 'no unconstrained solution')
        while hi > lo + 1:
            mid = (hi + lo) // 2
            if setup(mid)[1]:
                lo = mid
            else:
                hi = mid
        doc['minimum'] = hi
        grid_values = sorted(set(FIXED) | {hi, max(0, lo)})
    else:
        grid_values = [0]
    for grid in grid_values:
        tab, conflict, rs, floor, codes = setup(grid)
        trials = {}
        doc['cases'][str(grid)] = trials
        if conflict:
            trials['Farkas'] = pack(conflict)
            continue
        for label in labels(method):
            ids = indexes(c, codes, label)
            for sign in (-1, 1):
                x, vec, y, _ = solve(tab, rs, floor, ids, sign)
                trials[label + ('_lo' if sign < 0 else '_hi')] = {
                    'x': str(x), 'v': list(map(number, vec)), 'y': pack(y)}
    if method == 'arithmetic':
        doc['auxiliary'] = {}
        for field in ('Unemployed', 'youthE'):
            tab, conflict, rs, floor, codes = prepare(c, method, field=field)
            require(not conflict, 'auxiliary system infeasible')
            doc['auxiliary'][field] = list(map(number, tab.primal()))
    return doc


def validate(c, method, doc):
    survey = method if method in ('latest', 'strict') else None
    target = method if survey is None else 'qualified'
    require(doc['method'] == method and doc['constraints'] == target, 'wrong LP metadata')
    expected = {0}
    if survey:
        minimum = doc['minimum']
        require(0 <= minimum <= 100000, 'bad compliance radius')
        expected = set(FIXED) | {minimum, max(0, minimum-1)}
    require({str(j) for j in expected} == set(doc['cases']), 'case coverage')
    rows = []
    if method == 'arithmetic':
        for field in ('Unemployed', 'youthE'):
            rs, _, codes = coefficients(c, method, field)
            verify_linear(rs, len(codes), list(map(F, doc['auxiliary'][field])))
    for grid in sorted(expected):
        rs, floor, codes = coefficients(c, target, 'I', survey, grid)
        trials = doc['cases'][str(grid)]
        pre = dict(method=method, n_rules=len(rs), slack_pp=dec(F(grid, 1000), 3) if survey else '',
                   minimum_pp=dec(F(minimum, 1000), 3) if survey else '')
        if survey and grid < minimum:
            require(set(trials) == {'Farkas'}, 'missing infeasibility proof')
            y = unpack(trials['Farkas'])
            verify_linear(rs, 2*len(floor), None, y)
            rows.append(dict(**pre, status='infeasible', sample='', endpoint='', n_dual=len(y),
                             formal_share='', reach_pp='', relief_pp='', exact=''))
            continue
        require(set(trials) == {k+s for k in labels(method) for s in ('_lo', '_hi')}, 'bound coverage')
        for k in labels(method):
            ids = indexes(c, codes, k)
            require(sum(floor[j] for j in ids) > 0, 'potential zero sample mass')
            for name, sign in (('lo', -1), ('hi', 1)):
                t = trials[k+'_'+name]
                x, vec, y = F(t['x']), list(map(F, t['v'])), unpack(t['y'])
                verify_linear(rs, 2*len(floor), vec, y, objective(x, ids, floor, sign))
                require(share(vec, floor, ids) == x, 'ratio witness disagreement')
                _, paid, relief = policy(x, 1-x)
                rows.append(dict(**pre, status='sharp', sample=k, endpoint=name, n_dual=len(y),
                                 formal_share=dec(100*x), reach_pp=dec(100*paid),
                                 relief_pp=dec(100*relief), exact=str(x)))
    return rows


def document(method):
    return json.loads((PROOFS / (method+'.json')).read_text(encoding='utf-8'))


def all_cases(c):
    return make([r for m in METHODS for r in validate(c, m, document(m))])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--solve', action='store_true')
    p.add_argument('--write', action='store_true')
    p.add_argument('--only', choices=METHODS)
    a = p.parse_args()
    frame = Frame()
    out = []
    for kind in ([a.only] if a.only else METHODS):
        if a.solve:
            result = generate(frame, kind)
            out += validate(frame, kind, result)
            raw = (json.dumps(result, sort_keys=True, separators=(',', ':')) + '\n').encode('ascii')
            compare(PROOFS / (kind+'.json'), raw, a.write)
        else:
            out += validate(frame, kind, document(kind))
        print('verified', kind, flush=True)
    if not a.only:
        compare(RESULTS / 'certified.csv', make(out), a.write)
