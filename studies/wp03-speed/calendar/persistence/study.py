"""Grid, date composition and population diagnostics for C4."""
import csv
import sys
import statistics
import math
from pathlib import Path
from history_chain import (HERE, BASE, DATES, COUNTS, P, REFERENCES, ENTRY, GRID, LABELS,
                           HORIZONS, references, check_distribution, paths, window, surveys,
                           five, conditional, hazards, tv, share)
sys.path.insert(0, str(BASE/'validation'))
from validate import distance


def original():
    with (BASE/'results'/'primary.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert [r['start'] for r in rows] == list(DATES[:251])
    return rows


def targets():
    with (BASE/'historical'/'results.csv').open() as f:
        result = {r['wave']: float(r['tv_pp']) for r in csv.DictReader(f)
                  if r['lag'] == '0' and r['initial'] == 'U'}
    with (BASE/'validation'/'results.csv').open() as f:
        result['2024'] = float(next(csv.DictReader(f))['min_tv_pp'])
    assert len(result) == 13
    return result


def sgn(x):
    return (x > 1e-9)-(x < -1e-9)


def write(folder, name, rows):
    with (folder/name).open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerows([[round(a, 10) if type(a) == float else a for a in row] for row in rows])


def stats(z):
    return [min(z), statistics.median(z), max(z)]


def run(folder=HERE):
    first = original()
    dws = targets()
    endpoint = ['reference theta survey tv_pp'.split()]
    audit = ['reference theta row_recovery_1e15'.split()]
    baseline = {a: list(window(paths('linked', 0), a)) for a in HORIZONS}
    fields = ('slow', 'fast', 'gap')
    assert len(first) == 251
    for r, z in zip(first, baseline[60], strict=True):
        for k, q in enumerate(fields):
            for j, metric in enumerate(LABELS):
                assert abs(float(r[q+'_'+metric])-z[k][j]) < 1e-10
    # Collect the full signed grid for 60-month observed histories.
    detail = [['start', 'theta', 'slow', 'fast', 'gap', 'peak_gap', 'at60_gap', 'through60_gap']]
    linked = ['theta reversed new_opposite_over_tenth absolute_change_at_least_tenth'.split()]
    summary = ['reference entry theta age outcome min_slow med_slow max_slow min_fast med_fast max_fast min_gap med_gap max_gap positive zero negative reverse'.split()]
    stocks = ['date link_tv_pp mass_tv_pp recent_U_pct recent_N_pct local_U_pct local_N_pct'.split()]
    for d, a, b in zip(DATES, references('linked'), references('local'), strict=True):
        stocks.append([d, *[100*v for v in (a.link_error, a.stock_error, *a.recent, *b.recent)]])
    for ref in REFERENCES:
        for th in GRID:
            resid = check_distribution(ref, th)
            audit.append([ref, th, resid*1e15])
            mat = five(ref, th)
            for survey, begin, y in surveys():
                hypo = list(conditional(survey, begin, mat))
                value = 100*distance(y, hypo)
                if th == 0:
                    assert abs(dws[survey[:4]]-value) < 1e-8
                endpoint.append([ref, th, survey, value])
            for entry in ENTRY:
                w = paths(ref, th, entry)
                for age in HORIZONS:
                    series = list(window(w, age))
                    if th == 0:
                        assert all(abs(a-b) < 1e-10 for s, t in zip(baseline[age], series)
                                   for x, y in zip(s, t) for a, b in zip(x, y))
                    for i, lab in enumerate(LABELS):
                        lows, highs, delta = [[row[k][i] for row in series] for k in range(3)]
                        signs = [sgn(x) for x in delta]
                        flip = [sgn(x)*sgn(q[2][i]) == -1 for x, q in zip(delta, baseline[age])]
                        summary.append([ref, entry, th, age, lab, *stats(lows), *stats(highs),
                                        *stats(delta), *(signs.count(k) for k in (1, 0, -1)),
                                        sum(flip)])
                        if (ref, entry, age, lab) == ('linked', 'arrival', 60, 'wait'):
                            linked.append([th, sum(flip), sum(x and abs(y) > .1 for x, y in zip(flip, delta)),
                                           sum(abs(x-q[2][i]) >= .1 for x, q in zip(delta, baseline[age]))])
                            for d, row in zip(DATES, series):
                                detail.append([d, th, row[0][0], row[1][0], *row[2]])
    for name, rows in [('starts.csv', detail), ('grid.csv', summary), ('diagnostics.csv', stocks),
                       ('targets.csv', endpoint), ('checks.csv', audit), ('reversals.csv', linked)]:
        write(folder, name, rows)
    print('Recovered 3012 original printed cells and all 13 primary US survey distances.')
    print('Largest one-step conditioning or mass residual', max(r[-1] for r in audit[1:])*1e-15)


if __name__ == '__main__':
    run()
