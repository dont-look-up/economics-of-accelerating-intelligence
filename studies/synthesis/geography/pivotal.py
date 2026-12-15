"""Post-result screening of each additional margin and record-age tests."""
import argparse
import json
from cohorts import Frame
from certify import (PROOFS, number, pack, unpack, objective, share, verify_linear,
                     coefficients, document)
from common import F, RESULTS, require, compare, make, dec
from overlap import base
from margins import policy


def variants(c):
    strict = c.alternatives['strict']
    for method in ('partition', 'regional', 'clubs', 'geographic', 'arithmetic'):
        yield method, None, [('strict', strict, sign) for sign in (-1, 1)]
    alt = {}
    for year in range(2019, 2025):
        alt['since'+str(year)] = {k for k in c.main if c.nat['U'][k][0] >= year}
    require(alt['since2022'] == strict, 'other screens bind')
    alt.update(positive={k for k in c.main if c.nat['U'][k][1] > 0},
               positive22={k for k in strict if c.nat['U'][k][1] > 0},
               strict_noIND=strict-{'IND'}, age_removed=c.main-strict)
    for name in ('Xwide', 'informal', 'informal24'):
        alt[name] = c.alternatives[name]
    yield 'qualified', None, [(lab, group, sign) for lab, group in alt.items()
                              for sign in (-1, 1)]
    for d in sorted(base(c, 'qualified').keys() - base(c, 'partition').keys()):
        yield 'partition', d, [('AXTU', c.main, -1), ('strict', strict, 1)]


def generate(c):
    from optimize import prepare, solve
    data = {}
    for method, d, queries in variants(c):
        key = d or method
        data[key] = {}
        tab, conflict, rs, floor, codes = prepare(c, method, single=d)
        require(conflict is None, 'additional margin blocks feasibility')
        for lab, group, sign in queries:
            ids = [j for j, k in enumerate(codes) if k in group]
            if not ids:
                continue
            x, v, y, _ = solve(tab, rs, floor, ids, sign)
            data[key][lab+str(sign)] = [str(x), list(map(number, v)), pack(y)]
        print('certified', key, len(data[key]), flush=True)
    return data


def validate(c, data):
    groups, tests = [], []
    for method, d, queries in variants(c):
        key = d or method
        rs, floor, codes = coefficients(c, method, single=d)
        for lab, group, sign in queries:
            ids = [j for j, k in enumerate(codes) if k in group]
            if ids:
                require(sum(floor[j] for j in ids) > 0, 'potential zero denominator')
                a, v, y = data[key][lab+str(sign)]
                x, vec, dual = F(a), list(map(F, v)), unpack(y)
                verify_linear(rs, len(floor)*2, vec, dual, objective(x, ids, floor, sign))
                require(share(vec, floor, ids) == x, 'wrong share')
                _, reach, relief = policy(x, 1-x)
                if d is not None:
                    if sign < 0:
                        row = dict(extra=d, name=c.model[d]['name'], core_lower=dec(100*x),
                                   core_relief_pp=dec(100*relief), core_positive=int(relief > 0))
                    else:
                        tests.append(dict(**row, strict_upper=dec(100*x),
                                          strict_relief_pp=dec(100*relief), strict_negative=int(relief < 0)))
                    continue
            else:
                require(not group, 'unnamed coverage')
                x = reach = relief = None
            groups.append(dict(method=method, sample=lab, n=len(group), endpoint='lo' if sign < 0 else 'hi',
                               formal_share=dec(100*x) if x is not None else '',
                               reach_pp=dec(100*reach) if reach is not None else '',
                               relief_pp=dec(100*relief) if relief is not None else ''))
    require(len(tests) == len(base(c,'qualified')) - len(base(c,'partition')), 'incomplete screening')
    return {'single': make(tests), 'dates': make(groups)}


def computed(c):
    return validate(c, document('pivots'))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--solve', action='store_true')
    p.add_argument('--write', action='store_true')
    args = p.parse_args()
    frame = Frame()
    if args.solve:
        item = generate(frame)
        out = validate(frame, item)
        raw = (json.dumps(item, sort_keys=True, separators=(',', ':')) + '\n').encode('ascii')
        compare(PROOFS / 'pivots.json', raw, args.write)
    else:
        out = computed(frame)
    for name, data in out.items():
        compare(RESULTS/(name+'.csv'), data, args.write)
