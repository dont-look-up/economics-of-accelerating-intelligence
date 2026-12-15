"""Generate the manuscript's tables and plotting panels from the numeric results."""
import csv
from tables import parse, index, require, write


def read(path, name):
    with (path / (name + '.csv')).open(encoding='utf-8', newline='') as f:
        return [{k: parse(v) for k, v in row.items()} for row in csv.DictReader(f)]


def tex(out, name, lines):
    rows = [' & '.join(map(str, line)) + r' \\' for line in lines]
    (out / (name + '.tex')).write_text('\n'.join(rows) + '\n', encoding='ascii')


def delta(v, d=2):
    return f'${v:+.{d}f}$'


def run(results, out):
    korea = {r['may']: r for r in read(results, 'kr_levels') if str(r['age']).replace('_','') == '1529'}
    require(len(korea) == 10, 'incomplete age 15_29')
    raw = index('kr_15_29')
    tex(out, 'levels', [[y, raw[y]['P'], raw[y]['T'], r['G'], raw[y]['U'],
                         r['never_count'], r['experienced_out_count'],
                         *[f'{r[k]:.2f}' for k in ['nonemployment', 'never', 'experienced_out']]]
                        for y, r in korea.items()])
    tex(out, 'wage', [[y, raw[y]['W'], f"{r['first_wage_pct']:.2f}", raw[y]['mean_months'],
                       raw[y]['R'], f"{r['still_of_wage_pct']:.2f}",
                       f"{r['still_of_all_pct']:.2f}", r['other_employed_count']]
                      for y, r in korea.items() if y >= 2022])
    waits = read(results, 'kr_wait_changes')
    for cutoff in [3, 6, 12, 24, 36]:
        require(sum(r['end'] == 2026 and r['cutoff'] == cutoff for r in waits) == 2, cutoff)
    short = [r for r in waits if r['start'] == 2025]
    write(out, 'wait_plot', [dict(months=r['cutoff'], given=r['conditional_change'],
                                  all=r['all_change']) for r in short])
    long = {r['cutoff']: r for r in waits if r['start'] == 2022 and r['end'] == 2026}
    tex(out, 'waits', [[r['cutoff'], delta(r['reach_contribution'], 3),
                        delta(r['timing_contribution'], 3), delta(r['all_change'], 3),
                        delta(long[r['cutoff']]['conditional_change'], 3),
                        delta(long[r['cutoff']]['all_change'], 3)]
                       for r in short])
    g = read(results, 'jp_gaps')
    write(out, 'trend_plot', [dict(end=r['end'], starts=r['S_gap_pp'], attached=r['K_gap_pp'])
                              for r in g if r['vintage'] == 2026 and r['h'] == 1
                              and r['end'] - r['start'] == 2])
    jp = {(r['vintage'], r['march'], r['group']): r for r in read(results, 'jp_cohorts')
          if r['group'] != 'all' and r['h'] == 1}
    table = []
    for v, years in [(2025, range(2015, 2025)), (2026, range(2023, 2026))]:
        for y in years:
            row = [y, v]
            for sector in ('information', 'rest'):
                r = jp[v, y, sector]
                row.extend([f"{r[k]:,}" for k in ('S', 'K')] + [f"{r['K_pct']:.2f}"])
            table.append(row)
    tex(out, 'entrants', table)
