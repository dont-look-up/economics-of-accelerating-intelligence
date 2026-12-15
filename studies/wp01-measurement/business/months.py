"""Pre-specified follow-up after the initial July comparison."""
import csv
from itertools import product
from math import log
from common import ROOT, close, mean
from timing import Data, slope


def rate(v, e):
    return 100*v/(e+v)


def split(v0, e0, v1, e1):
    """Two orders of changing the level of vacancies or the payroll count."""
    rates = [rate(v, e) for v, e in ((v0, e0), (v1, e0), (v0, e1), (v1, e1))]
    start, v_first, e_first, end = rates
    vac = (v_first-start+end-e_first)/2
    jobs = (e_first-start+end-v_first)/2
    close(vac+jobs, end-start)
    return vac, jobs


def previous(key):
    y, m = key.split('-')
    return f'{int(y)-1}-{m}'


def monthly_data():
    with (ROOT/'monthly'/'sector.csv').open(newline='', encoding='utf8') as f:
        data = {(r['naics'], r['month']): r for r in csv.DictReader(f)}
    for r in data.values():
        for key, flag in [('jvws_payroll_k', 'jvws_flag'), ('vacancies_k', 'vacancies_flag'),
                          ('vacancy_pct', 'rate_flag')]:
            assert r[flag] in ('', 'E', 'F')
            assert bool(r[key]) == (r[flag] != 'F')
        for key in ('prior_seph_k', 'seph_k', 'seph_yoy_pct',
                    'jvws_payroll_k', 'vacancies_k', 'vacancy_pct'):
            r[key] = float(r[key]) if r[key] else None
        r['quality'] = max(r['jvws_flag'], r['vacancies_flag'], r['rate_flag'])
    return data


class History:
    def __init__(self):
        self.base = Data()
        self.data = monthly_data()
        self.dates = sorted(set(t for _, t in self.data))
        assert len(self.dates)==39
        self.complete = {s for s in self.base.groups['broad']
                         if all(self.data[s, t]['quality'] != 'F' for t in self.dates)}
        self.ends = [t for t in self.dates if previous(t) in self.dates]
        self.exposure = self.base.plans

    def included(self, sectors, times, mask):
        if mask == 'history':
            return [s for s in sectors if s in self.complete]
        return [s for s in sectors if all(self.data[s, t]['quality'] < ('F' if mask=='available' else 'E')
                                          for t in times)]

    def compare(self, sectors, end, year, weights, measure):
        x = [self.exposure[s, year] for s in sectors]
        w = self.base.weight(sectors, weights)
        values = []
        for s in sectors:
            r = self.data[s, end]
            if measure == 'payroll':
                values.append((100*log(r['seph_k']/r['prior_seph_k']),))
                continue
            a = self.data[s, previous(end)]
            delta = r['vacancy_pct'] - a['vacancy_pct']
            vac, payroll = split(a['vacancies_k'], a['jvws_payroll_k'],
                                 r['vacancies_k'], r['jvws_payroll_k'])
            values.append((delta, vac, payroll, delta-vac-payroll))
        result = tuple(slope(x, column, w) for column in zip(*values))
        if measure == 'vacancy':
            close(result[0], sum(result[1:]))
        return result


def reconstruct(out):
    h = History()
    series = out.sheet('mo_history', 'group weight series screen plan_year end n omitted '
                       'slope vacancy_part payroll_part residual')
    counts = out.sheet('mo_quarters', 'group weight series screen plan_year quarter n min_n '
                       'positive negative mean_slope')
    checks = out.sheet('mo_grid', 'group weight series screen window n plan_year end_year '
                       'slope vacancy_part payroll_part residual')
    switches = out.sheet('mo_split', 'group weight series screen window n early late change '
                         'calendar profile')
    specifications = [('payroll', 'available'), ('vacancy', 'available'),
                      ('vacancy', 'clean'), ('vacancy', 'history')]
    windows = {'Jul': [7], 'Aug': [8], 'Sep': [9], 'AugSep': [8, 9], 'Q3': [7, 8, 9]}
    for group, w, (measure, mask) in product(('strict', 'broad'), ('equal', 'payroll'), specifications):
        eligible = h.base.groups[group]
        for origin in (2024, 2025):
            summary = {}
            for end in h.ends:
                use = eligible if measure == 'payroll' else h.included(eligible, [end, previous(end)], mask)
                coefs = h.compare(use, end, origin, w, measure)
                omitted = '+'.join(s for s in eligible if s not in use)
                padded = coefs if measure=='vacancy' else (*coefs, None, None, None)
                series(group, w, measure, mask, origin, end, len(use), omitted, *padded)
                key = end[:4] + 'Q' + str(1+(int(end[5:])-1)//3)
                summary.setdefault(key, []).append((len(use), coefs[0]))
            for q, seq in summary.items():
                nvalues, values = zip(*seq)
                counts(group, w, measure, mask, origin, q, len(values), min(nvalues),
                       sum(v>0 for v in values), sum(v<0 for v in values), mean(values))
        for name, months in windows.items():
            dates = [f'{year}-{month:02d}' for year in (2024, 2025, 2026) for month in months]
            use = eligible if measure == 'payroll' else h.included(eligible, dates, mask)
            cells = {}
            for origin in (2024, 2025):
                for year in (2025, 2026):
                    slopes = [h.compare(use, f'{year}-{month:02d}', origin, w, measure)
                              for month in months]
                    values = tuple(mean(column) for column in zip(*slopes))
                    cells[origin, year] = values[0]
                    padded = values if measure=='vacancy' else (*values, None, None, None)
                    checks(group, w, measure, mask, name, len(use), origin, year, *padded)
            a, b, c, d = (cells[s, t] for s, t in product((2024, 2025), (2025, 2026)))
            calendar = (b-a + d-c)/2
            profile = (c-a + d-b)/2
            close(calendar+profile, d-a)
            switches(group, w, measure, mask, name, len(use), a, d, d-a, calendar, profile)
