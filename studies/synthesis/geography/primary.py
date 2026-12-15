"""Pre-comparison results. Keep these distinct from subsequent sensitivity tests."""
from common import BASE, RESULTS, F, SIGMAS, require, compare, verify, make, dec
from cohorts import Frame, PRIMARY, MASSES
from margins import (check_geography, model_rows, totals, quantities, policy,
                     crossing, ratio, calibrate, QPORT, P, PAY_P)


def percent(v):
    return dec(100*v) if v is not None else ''


def payroll_sample(c, year, sigma, field):
    return {k: row[field] for k, row in c.io[year, sigma].items() if row[field] is not None}


def effect(by, selected):
    return sum((v for k, v in by.items() if k in selected), F())


def headline(c):
    check_geography(c)
    rows = model_rows(c)
    recent = model_rows(c, 'modern')
    SW = sum(r.E for r in rows)
    FW, IW = sum(r.F for r in rows), sum(r.I for r in rows)
    require(SW == FW + IW, 'world status accounting')
    samples = c.masks()
    observed = {k: c.amount(c.codes, k) for k in MASSES}
    coverage, bands, chains, alternative, slack = [], [], [], [], []
    for s, selected in samples.items():
        out = dict(mask=s, labels=len(selected))
        for m in MASSES:
            amount = c.amount(selected, m)
            out[m+'_n'] = len(selected & set(c.mass[m]))
            out[m] = dec(amount, 7 if m == 'gdp' else 0)
            out[m+'_world'] = percent(amount/c.world[m])
            out[m+'_named'] = percent(amount/observed[m])
        out['old_n'] = sum(k in c.model for k in selected)
        direct = sum(int(c.model[k]['E']) for k in selected if k in c.model)
        out['old_direct'] = direct
        out['old_world'] = percent(F(direct, SW))
        for label, by in [('old', rows), ('modern', recent)]:
            a, b = quantities(by, selected)
            out[label+'_lo'], out[label+'_hi'] = dec(a, 5), dec(b, 5)
        coverage.append(out)
        for endpoint, (f, i) in zip(('low', 'high'), totals(rows, selected)):
            x, diff, relief = policy(f, i)
            bands.append(dict(mask=s, endpoint=endpoint, F=dec(f, 5), I=dec(i, 5),
                              formal_retained=percent(f/FW), informal_retained=percent(i/IW),
                              formal_share=percent(x), reach_pp=percent(diff), relief_pp=percent(relief),
                              reach_risk=dec(crossing(f, i, QPORT/P)),
                              relief_risk=dec(crossing(f, i, PAY_P/P))))
        for y in (2019, 2022):
            for sigma in SIGMAS:
                emp = payroll_sample(c, y, sigma, 'emp')
                pay = payroll_sample(c, y, sigma, 'pay')
                chains.append(dict(mask=s, year=y, sigma=sigma,
                                   n_emp=len(set(emp) & selected), emp=dec(effect(emp, selected), 12),
                                   n_pay=len(set(pay) & selected), pay=dec(effect(pay, selected), 12)))
    for case in ('world', 'regional', 'split'):
        rs = model_rows(c, case)
        for key in ('all', 'A', 'AX', 'AXT', PRIMARY, PRIMARY+'H', 'omit_IND', 'strict'):
            for endpoint, (f, i) in zip(('low', 'high'), totals(rs, samples[key])):
                x, diff, relief = policy(f, i)
                alternative.append(dict(scheme=case, mask=key, endpoint=endpoint, F=dec(f, 5), I=dec(i, 5),
                                        formal_share=percent(x), reach_pp=percent(diff), relief_pp=percent(relief)))
    for version in ('latest', 'strict'):
        rates = {k: r for k, (t, r) in c.nat['informal'].items() if version == 'latest' or t == 2024}
        for row in rows:
            n = len(set(rates) & set(row.known))
            slack.append(dict(version=version, area=row.name, n=n, slack_pp=dec(F(calibrate(row, rates), 1000), 3)))
    return dict(coverage=make(coverage), status=make(bands), reporting=make(chains),
                partitions=make(alternative), compatibility=make(slack))


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    args = p.parse_args()
    for file in ('PRIMARY.lock', 'PRIMARY.sha256', 'CLARIFY.sha256', 'DESIGN.sha256'):
        verify(file)
    for name, data in headline(Frame()).items():
        compare(RESULTS / (name + '.csv'), data, args.write)
        print(name, len(data))
