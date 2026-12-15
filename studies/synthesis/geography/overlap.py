"""Independent checks of overlapping aggregate loading hypotheses."""
from collections import defaultdict
from types import SimpleNamespace
from clubs import Frame, POLITICAL, G19, EU, members, check, income
from common import read, INPUT, F, make, dec, require

FIELDS = ('E', 'Unemployed', 'youthE')


def candidate_sets(c):
    a = members(c, 'FY25V')
    out = {
        'G20-AU': ('X83', G19 | EU | a['X06']),
        'G20-no-ESH': ('X83', G19 | EU | (a['X06'] - {'ESH'})),
        'MENA-plus-IRN': ('X89', a['X89'] | {'IRN'}),
        'MENA-no-ESH': ('X89', (a['X89'] | {'IRN'}) - {'ESH'}),
        'X87-no-CAF': ('X87', a['X87'] - {'CAF'})}
    return out


def base(c, method):
    a = members(c, 'FY25V')
    if method == 'partition':
        return {k: v for k, v in a.items() if k in c.roster or k in {'X01', 'X03', 'X04', 'X99', 'XA1', 'X98'}}
    if method == 'regional':
        return {k: v for k, v in a.items() if k not in POLITICAL}
    if method == 'clubs':
        return {k: v for k, v in a.items() if (':' not in c.model[k]['name'] and k not in {'X83', 'X87', 'X89'})
                or k in {'X03', 'X04', 'X99', 'XA1'}}
    extra = candidate_sets(c)
    require(method in ('qualified', 'geographic', 'arithmetic'), 'unknown LP method')
    for key, d in (('G20-no-ESH', 'X83'), ('MENA-no-ESH', 'X89'), ('X87-no-CAF', 'X87')):
        if method == 'arithmetic' or (method == 'geographic' and d != 'X87'):
            a[d] = extra[key][1]
        else:
            a.pop(d)
    return a


def summary(c):
    rows = []
    for t in ('live', 'modern', 'FY25', 'FY25V', 'larger'):
        a = members(c, 'FY25V', True, True) if t == 'larger' else members(c, t)
        for d, subset in a.items():
            if t == 'larger' and d not in {'X83', 'X85', 'X87'}:
                continue
            r = dict(variant=t, area=d, n=len(subset))
            ok = True
            for col in FIELDS:
                diff, tol, state = check(c, subset, d, col)
                r[col + '_gap'] = diff
                r[col + '_tolerance'] = dec(tol, 1)
                ok &= state
            rows.append(dict(**r, matched=int(ok)))
    extras = candidate_sets(c)
    annual = defaultdict(dict)
    for r in read(INPUT/'annual.csv'):
        annual[int(r['year'])][r['code']] = r
    require(set(annual) == set(range(2004, 2027)), 'annual support')
    basic = members(c, 'FY25V')
    for d in ['X83','X85','X87','X89']:
        extras[d] = (d, basic[d])
    diagnostics, identities = [], []
    for year, levels in sorted(annual.items()):
        t = SimpleNamespace(model=levels, roster=c.roster)
        if year == 2024:
            require(set(levels) == set(c.model) and all(levels[k][col] == c.model[k][col]
                    for k in c.model for col in FIELDS), 'annual comparison')
        item = {'year':year}
        for f in FIELDS:
            v = lambda k: int(levels[k][f])
            item[f + '_residual'] = v('X01')-v('X85')-v('X87')
            item[f + '_CAF_gap'] = item[f + '_residual']-v('CAF')
        identities.append(item)
        for trial, (d, group) in extras.items():
            r = dict(year=year, trial=trial, area=d)
            ok = True
            for field in FIELDS:
                diff, tol, state = check(t, group, d, field)
                r[field+'_gap'] = diff
                r[field+'_tol'] = dec(tol, 1)
                ok &= state
            diagnostics.append(dict(**r, matched=int(ok)))
    sets = []
    for d, group in base(c, 'arithmetic').items():
        sets.append(dict(area=d, description=c.model[d]['name'],
                         hypothesis=('arithmetic' if d == 'X87' else 'geographic' if d in ('X83', 'X89') else 'qualified'),
                         members=' '.join(sorted(group))))
    codes = sorted(c.detail)
    labels = {k:income(c, k) for k in ('live', 'modern', 'FY25', 'FY25V')}
    countries = [dict(code=k, **{t: col[k] for t, col in labels.items()}) for k in codes]
    return dict(roster_trials=make(rows), annual_trials=make(diagnostics),
                hypotheses=make(sets), reversions=make(countries), complements=make(identities))


if __name__ == '__main__':
    from common import RESULTS
    for k, v in summary(Frame()).items():
        print(k, len(v))
        (RESULTS / (k+'.csv')).write_bytes(v)
