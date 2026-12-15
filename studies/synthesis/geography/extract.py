"""Create or check single-source extracts. No joining across gates here."""
import argparse
from collections import defaultdict
from pathlib import Path

from common import (BASE, INPUT, RAW, OLD, JOBLESS, INFORMAL, RATE, SDG1, SDG8,
                    SIGMAS, Decimal, F, code, compare, dec, exact_quantity, index,
                    make, read, require, sha, verify)


def select(names, row):
    return {s: row[s] for s in names.split()}


def inherited(root):
    for name in ('inherited', 'history'):
        verify(name + '.sha256', root)
    g = root / 'wp01-measurement' / 'global'
    a = read(g / 'data' / 'frame.csv')
    fields = 'code wdi label region wdi_income_group population employment gdp'
    yield 'areas', make([dict(**select(fields, r), A=int(bool(r['q2_26'])),
                              shared_earlier=int(bool(r['repeated']))) for r in a])
    weights = [dict(mass=r['mass'], world=r['world'])
               for r in read(g / 'results' / 'coverage.csv')
               if r['sample'] == 'all_labels' and r['mass'] != 'age']
    require(len(index(weights, 'mass')) == 3, 'world weights')
    yield 'world', make(weights)
    levels = read(g / 'employment' / 'levels.csv')
    detail = {r['detail']: r['code'] for r in levels if r['detail']}
    m = read(g / 'employment' / 'roster.csv')
    require(set(detail) == set(index(m, 'region')), 'roster mismatch')
    yield 'roster', make([dict(region=r['region'], area=detail[r['region']],
                               members=' '.join(code(k) for k in r['members'].split())) for r in m])
    yield 'modern', make([dict(code=code(r['code']), persons=r['persons']) for r in levels])
    x = read(root / 'wp01-measurement' / 'exposure' / 'data' / 'exposure.csv')
    X = []
    for r in x:
        require(r['quality'] in ('low', 'medium', 'high') and r['x'], 'exposure category')
        require((r['quality'] != 'low') == bool(r['wc']), 'core status')
        X.append(dict(code=code(r['code']), raw=r['code'], year=r['year'], quality=r['quality']))
    require(len(index(X)) == 147, 'exposure rows')
    yield 'exposure', make(X)
    h = root / 'synthesis' / 'history' / 'tables'
    H = [dict(code=code(r['code']), first=r['pc_year'])
         for r in read(h / 'windows.csv') if r['older'] == 'tractor' and r['sample'] == 'date']
    hyears = {r['code']: r['first'] for r in H}
    require(len(index(H)) == 100, 'history rows')
    for r in read(h / 'geography.csv'):
        require(hyears.get(r['code'], '') == r['year'], 'probe disagreement')
    yield 'history', make(H)
    rows = []
    for year in (2019, 2022):
        old = root / 'wp05-trade' / 'input-output' / 'results' / f'nodes_{year}.csv'
        vals = defaultdict(dict)
        for r in read(old):
            k, sector = r['node'].split('_')
            by = vals[code(k), int(r['sigma'])]
            require(sector not in by and int(r['year']) == year, 'duplicate sector or wrong year')
            by[sector] = r
        require(len(vals) == 81*len(SIGMAS), 'producer keys')
        for (k, s), by in sorted(vals.items()):
            require(s in SIGMAS and set(by) == set('EMR'), 'origin data')
            out = dict(year=year, sigma=s, code=k)
            for field in ('emp', 'pay'):
                v = [r[field] for r in by.values() if r[field]]
                require(len(v) in (0, 3), 'partial origin ' + k)
                out[field] = dec(sum(map(Decimal, v)), 12) if v else ''
            rows.append(out)
    yield 'origins', make(rows)


def ilo(src):
    def raw(n):
        f = src / (n + '.csv')
        require(sha(f) == RAW[n]['sha256'], 'raw ILO digest ' + n)
        return read(f)

    old = index(raw('base_continuous'), 'concept')
    now = index(raw('ilo_continuous'), 'concept')
    metadata = []
    for name in (OLD, JOBLESS, INFORMAL, RATE, SDG8, SDG1):
        row = (old if name in (OLD, JOBLESS) else now)[name]
        if name not in (SDG8, SDG1):
            require('Nov. 2024' in row['concept_label'], 'ILO vintage')
        metadata.append(select('concept concept_label last_update collection', row))
    yield 'releases', make(metadata)
    labels = index(raw('base_ref_area'), 'ref_area')
    labels2 = index(raw('ilo_ref_area'), 'ref_area')
    cl1 = index(raw('base_classif1'), 'classif1')
    cl2 = index(raw('ilo_classif1'), 'classif1')
    require(all(c in cl1 for c in ('age_ythadult_yge15', 'age_ythadult_y15_24')), 'ILO age')
    require(all(c in cl2 for c in ('soc_contig_une', 'soc_contig_inj', 'eco_sector_total')), 'ILO SDG')
    index(raw('ilo_sex'), 'sex')['sex_t']
    levels = defaultdict(dict)
    for n in (OLD, JOBLESS, INFORMAL, RATE):
        for r in raw(n):
            if r['sex'] != 'sex_t' or r['time'] != '2024':
                continue
            item = {OLD: 'E', JOBLESS: 'Unemployed', INFORMAL: 'I', RATE: 'pct'}.get(n)
            if n == OLD and r['classif1'] == 'age_ythadult_y15_24':
                item = 'youthE'
            elif n in (OLD, JOBLESS) and r['classif1'] != 'age_ythadult_yge15':
                continue
            k = r['ref_area']
            require(k in labels and item not in levels[k], 'duplicate or alien area ' + k)
            if n in (INFORMAL, RATE):
                require(labels[k] == labels2[k], 'ILO label change ' + k)
            levels[k][item] = r[n] if item == 'pct' else exact_quantity(r[n])
    m = []
    for k, r in sorted(levels.items()):
        require('E' in r and 'Unemployed' in r and 'youthE' in r, 'model coverage')
        require(('pct' in r) == ('I' in r) == k.startswith('x'), 'ILO bulk scope')
        m.append(dict(code=code(k), raw=k, name=labels[k]['ref_area_label'],
                      E=r['E'], youthE=r['youthE'], Unemployed=r['Unemployed'],
                      I=r.get('I', ''), pct=r.get('pct', '')))
    index(m)
    yield 'model', make(m)
    for n in (SDG1, SDG8):
        selected = []
        keys = set()
        for r in raw(n):
            k = r['ref_area']
            if k.startswith('x') or r['sex'] != 'sex_t' or not 2019 <= int(r['time']) <= 2024:
                continue
            item = {SDG1: {'soc_contig_une': 'U', 'soc_contig_inj': 'injury'},
                    SDG8: {'eco_sector_total': 'informal'}}[n].get(r['classif1'])
            if item is None:
                continue
            t = (code(k), item, r['time'])
            require(t not in keys, 'duplicate SDG value')
            keys.add(t)
            selected.append(dict(code=code(k), raw=k, name=labels2[k]['ref_area_label'],
                                 item=item, year=r['time'], pct=r[n]))
        yield ('benefits' if n == SDG1 else 'informality'), make(selected)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--studies', type=Path, help='Directory containing wp01-measurement, etc.')
    p.add_argument('--raw', type=Path, help='Path to pinned raw source files')
    p.add_argument('--write', action='store_true')
    args = p.parse_args()
    verify('DESIGN.sha256')
    verify('CLARIFY.sha256')
    if not args.studies and not args.raw:
        p.error('Supply --studies and/or --raw')
    for stream in (inherited(args.studies) if args.studies else [],
                   ilo(args.raw) if args.raw else []):
        for name, data in stream:
            compare(INPUT / (name + '.csv'), data, args.write)
            print(name, len(data))


if __name__ == '__main__':
    main()
