"""Independent raw-file attribution and arithmetic for supplementary contexts."""
import argparse
from collections import defaultdict
from pathlib import Path

from common import (INPUT, BASE, RAW, OLD, JOBLESS, F, code, read, index, make, compare,
                    exact_quantity, require, sha, verify)


def raw(src, key):
    file = src / (key+'.csv')
    require(sha(file) == RAW[key]['sha256'], 'unexpected source ' + key)
    return read(file)


def annual(src):
    rows = defaultdict(dict)
    for key in (OLD, JOBLESS):
        for r in raw(src, key):
            if r['sex'] != 'sex_t' or not 2004 <= int(r['time']) <= 2026:
                continue
            if r['classif1'] == 'age_ythadult_yge15':
                field = 'E' if key == OLD else 'Unemployed'
            elif r['classif1'] == 'age_ythadult_y15_24' and key == OLD:
                field = 'youthE'
            else:
                continue
            v = rows[r['time'], code(r['ref_area'])]
            require(field not in v, 'duplicate annual margin')
            v[field] = exact_quantity(r[key])
    return make([dict(year=t, code=k, **v) for (t, k), v in sorted(rows.items())],
                'year code E youthE Unemployed')


def bank(src):
    """Restrict every series to 2024 except for the two survey comparators."""
    lookup = index(raw(src, 'wdi_country'), 'country')
    records = {}
    for name in sorted(k for k in RAW if k != 'wdi_country' and RAW[k]['repo'].endswith('indicators')):
        early = name in ('ic_elc_outg_zs', 'per_si_allsi_cov_pop_tot')
        for r in raw(src, name):
            if not (2019 if early else 2024) <= int(r['time']) <= 2024:
                continue
            k = r['geo']
            area = {'chanisl': 'CHI', 'kos': 'XKX'}.get(k, lookup[k]['iso3166_1_alpha3'])
            require(lookup[k]['is--country'] == 'TRUE' and len(area) == 3, 'unmapped WDI ' + k)
            require((name, area, r['time']) not in records, 'duplicate WDI')
            records[name, area, r['time']] = dict(item=name, code=area, raw=k,
                                                    year=r['time'], value=r[name])
    return make([r for _, r in sorted(records.items())])


def fdi(src):
    """Classify the two 2024 columns without publishing either source series."""
    def parse(t):
        flag = t.translate(str.maketrans('ᵇᶜᵈ', 'bcd')).strip()
        letters = ''.join(v for v in flag if v in 'bcd')
        number = flag.rstrip('bcd').replace(' ', '')
        return (None if number in ('', '.', '..', '-') else int(number)), letters
    out = []
    notes = index(read(src))
    for k, row in sorted(notes.items()):
        a, left = parse(row['inward'])
        b, right = parse(row['outward'])
        if a is None or b is None:
            group = 'incomplete'
        elif abs(a-b) <= 1:
            group = 'tie'
        else:
            group = 'inward' if a > b else 'outward'
        out.append(dict(code=k, sheet=row['sheet'], category=group,
                        inward_flags=left, outward_flags=right))
    return make(out)


def check_live(src):
    rows = index(read(src))
    require(len(rows) == 234, 'live roster length')
    detail = {k: r['region'] for r in read(INPUT/'roster.csv') for k in r['members'].split()}
    names = []
    for k, r in rows.items():
        use = 'Yes' in r['include']
        require((code(k) in detail) == use, k+' roster eligibility')
        if use:
            require(r['detail'] == detail[code(k)], k+' detail geography')
            names.append(dict(code=code(k), income=r['income'].replace(' income', '').replace('-', ' ')))
    return make(sorted(names, key=lambda r: r['code']))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--studies', type=Path)
    p.add_argument('--raw', type=Path)
    p.add_argument('--live', type=Path)
    p.add_argument('--fdi', type=Path)
    p.add_argument('--write', action='store_true')
    a = p.parse_args()
    files = {}
    if a.studies:
        verify('historical-context.sha256', a.studies)
        rows = [r for r in read(a.studies / 'synthesis/history/tables/window_coverage.csv')
                if r['older'] == 'tractor']
        files['historical'] = make([{k:r[k] for k in ('code','pc_starts','old_starts','joint_starts')}
                                    for r in rows])
    if a.raw:
        files.update(annual=annual(a.raw), bank=bank(a.raw))
    if a.live:
        files['live'] = check_live(a.live)
    if a.fdi:
        files['fdi'] = fdi(a.fdi)
    if not files:
        p.error('Supply --raw, --live or --fdi')
    for k, b in files.items():
        compare(INPUT / (k+'.csv'), b, a.write and k != 'live')
        print(k, len(b))


if __name__ == '__main__':
    main()
