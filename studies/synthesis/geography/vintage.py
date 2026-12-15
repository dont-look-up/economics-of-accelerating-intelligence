"""Alternative data issues for country information and support definitions."""
import argparse
import json
from pathlib import Path
from collections import defaultdict

from common import (BASE, RAW, INPUT, RESULTS, SDG1, SDG8, F, code, verify, read,
                    make, sha, require, compare, dec)
from cohorts import Frame, records
from certify import (PROOFS, document, pack, unpack, number, verify_linear, coefficients)

EXTRA = json.loads((BASE/'vintage.json').read_text(encoding='utf-8'))
SCENARIOS = ('previous', 'omit_MNG')
GATES = ('latest', 'strict')


def extract(src):
    keep, mng = [], []
    for item, meta in sorted({**EXTRA, SDG8:RAW[SDG8]}.items()):
        path = src/(item+'.csv')
        require(sha(path) == meta['sha256'], 'unexpected mirror file')
        key = item.replace('prior_', '')
        for r in read(path):
            k = code(r['ref_area'])
            t = int(r['time'])
            if r['ref_area'].startswith('x') or r['sex'] != 'sex_t' or not 2019 <= t <= 2024:
                continue
            group = r['classif1']
            if k == 'MNG' and key == SDG8 and t >= 2023 and group in (
                    'eco_sector_agr', 'eco_sector_nag', 'eco_sector_total'):
                mng.append(dict(issue=('old' if item in EXTRA else 'new'), year=t, indicator=group, pct=r[key]))
            if item in EXTRA and (key,group) in {(SDG1,'soc_contig_une'),(SDG8,'eco_sector_total')}:
                keep.append(dict(code=k, year=t, item='U' if key == SDG1 else 'informal', pct=r[key]))
    return dict(previous=make(keep), mongolia=make(mng))


def earlier():
    by = {'U': {}, 'informal': {}}
    for r in records('previous'):
        k, t, v = r['code'], int(r['year']), F(r['pct'])
        d = by[r['item']]
        if k not in d or d[k][0] < t:
            d[k] = t, v
    return by


def change(c):
    prior = earlier()
    aggregate = []
    for file, label in (('informality', 'informal'), ('benefits', 'U')):
        def group(source):
            return {(r['code'], r['year']): F(r['pct']) for r in records(source)
                    if r['item'] == label and r['code'] in c.codes}
        p, q = group('previous'), group(file)
        for year in range(2019,2025):
            s = {v for v in p if int(v[1])==year}
            t = {v for v in q if int(v[1])==year}
            diffs = [abs(p[k]-q[k]) for k in s&t]
            aggregate.append(dict(item=label, year=year, old=len(s), new=len(t), shared=len(diffs),
                                  old_only=len(s-t), new_only=len(t-s),
                                  changed=sum(x>0 for x in diffs),
                                  largest_pp=dec(max(diffs),4) if diffs else ''))
    replace = []
    for label in ('U','informal'):
        for floor in (2019,2020,2021,2022,2023,2024):
            for screen in (('all','positive') if label == 'U' else ('all',)):
                x = c.samples['AXT'] if label == 'U' else c.main
                def kept(rows):
                    return x & {k for k,(t,r) in rows.items() if t>=floor and (screen=='all' or r>0)}
                a,b = kept(prior[label]), kept(c.nat[label])
                replace.append(dict(item=label, sign=screen, year=floor, earlier=len(a), later=len(b),
                                    lost=' '.join(sorted(a-b)), added=' '.join(sorted(b-a))))
    return {'revision':make(aggregate),'vintage_support':make(replace)}


def modified(scenario):
    c = Frame()
    if scenario == 'previous':
        c.nat['informal'] = earlier()['informal']
    else:
        del c.nat['informal']['MNG']
    return c


def generate():
    from optimize import prepare
    out = {}
    for scenario in SCENARIOS:
        c = modified(scenario)
        for window in GATES:
            key = scenario + '_' + window
            lo, hi = -1, 100000
            low_proof, high_proof = None, None
            while hi-lo > 1:
                j = (hi+lo)//2
                tab, contradiction, _, _, _ = prepare(c, 'qualified', 'I', window, j)
                print(key, j, tab.iterations, bool(contradiction),flush=True)
                if contradiction:
                    lo, low_proof = j, pack(contradiction)
                else:
                    hi, high_proof = j, list(map(number,tab.primal()))
            require(high_proof is not None, 'unexpected minimum')
            out[key] = dict(minimum=hi, below=low_proof, matched=high_proof)
    return out


def validate(doc):
    comparison = []
    for scenario in SCENARIOS:
        c = modified(scenario)
        for window in GATES:
            trial = doc[scenario+'_'+window]
            b = int(trial['minimum'])
            require(0<=b<=100000, 'invalid slack')
            rules, floor, names = coefficients(c, 'qualified', 'I', window, b)
            verify_linear(rules, 2*len(floor), list(map(F,trial['matched'])))
            if b:
                rules, floor, names = coefficients(c, 'qualified', 'I', window, b-1)
                verify_linear(rules, 2*len(floor), None, unpack(trial['below']))
            obs = {k for k, (y, r) in c.nat['informal'].items()
                   if k in c.model and (window == 'latest' or y==2024)}
            comparison.append(dict(issue=scenario, window=window, named=len(obs),
                                   minimum_pp=dec(F(b,1000),3)))
    return make(comparison)


def output(c):
    return {**change(c), 'vintage_radius':validate(document('vintage'))}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw', type=Path)
    p.add_argument('--solve',action='store_true')
    p.add_argument('--write',action='store_true')
    a = p.parse_args()
    verify('VINTAGE.sha256')
    if a.raw:
        for k,v in extract(a.raw).items():
            compare(INPUT/(k+'.csv'),v,a.write)
    if a.solve:
        result = generate()
        validate(result)
        txt = (json.dumps(result,sort_keys=True,separators=(',', ':')) + '\n').encode('ascii')
        compare(PROOFS/'vintage.json',txt,a.write)
    for key,data in output(Frame()).items():
        compare(RESULTS/(key+'.csv'), data, a.write)
