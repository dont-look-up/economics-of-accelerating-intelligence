"""T2.1 accounting in Python's standard library. No network or random numbers."""
import argparse
import csv
from io import StringIO
from itertools import product
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
P, Z, E, SHOCK = .90, .05, 1.5, .20
CELLS = [('IND', 'computer'), ('ISR', 'computer'),
         ('ISR', 'professional'), ('CRI', 'professional')]


def read(name):
    with (ROOT / name).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def validate():
    for filename, suffix in [('inputs.csv', ''), ('current.csv', '-N')]:
        cells = read(filename)
        if [(i['country'], i['sector']) for i in cells] != CELLS:
            raise ValueError('Unexpected country or industry order')
        if any(i['source'] != i['country']+suffix for i in cells):
            raise ValueError('Vintage mismatch')
        for item in cells:
            for D, F in corners(item):
                if F < Z*(D+F) or P*(D+F) <= F+Z*(D+F):
                    raise ValueError('Full scenario family infeasible')
    if [r['country'] for r in read('margins.csv')] != ['IND', 'ISR', 'CRI']:
        raise ValueError('Wrong destination margins')
    for file in ('jobs.csv', 'salary_checks.csv'):
        if [r['ownership'] for r in read(file)] != ['local', 'foreign']:
            raise ValueError('Wrong high-tech employer labels')


def close(a, b):
    if not math.isclose(a, b, abs_tol=1e-10, rel_tol=0):
        raise ArithmeticError((a, b))


def half(value):
    """Half the smallest displayed unit. Use strings to distinguish 21 from 21.0."""
    return .5 * 10**(-len(value.partition('.')[2]))


def corners(item):
    for i, j in product((-1, 1), repeat=2):
        yield (float(item['D'])+i*half(item['D']), float(item['F'])+j*half(item['F']))


def estimate(D, F, u=0., k=1., p=P, z=Z, e=E):
    """Initial national export units. u*z displaces foreign VA per initial revenue."""
    if not all(math.isfinite(x) for x in [D, F, u, k, p, z, e]):
        raise ValueError('Nonfinite input')
    if min(D, F, k, z, e) < 0 or not 0 < p <= 1 or not 0 <= u <= 1 or D <= 0:
        raise ValueError('Inputs outside model domain')
    X = D + F
    g = F/X
    if u*z > g or p <= g + z*(1-u):
        raise ValueError('Infeasible cost or offset')
    q = k*p**(-e)
    after = q*(p*X-F-(1-u)*z*X)
    old = q*(F-u*z*X)
    ai = q*z*X
    close(after+old+ai, p*q*X)
    close(after-D, (q-1)*D-q*X*(1-p+z*(1-u)))
    break_k = D*p**e/(p*X-F-(1-u)*z*X)
    break_u = (D/q-p*X+F+z*X)/(z*X) if q*z else None
    return dict(quantity=q, domestic_after=after, foreign_legacy=old,
                foreign_ai=ai, delta=after-D, break_k=break_k, break_u=break_u)


def resident(D, F, u, k, b0, b1, r0, r1, r_ai, p=P, z=Z, e=E):
    """Net change in resident factor receipts, excluding other chains and taxes."""
    if not all(0 <= v <= 1 for v in (b0, b1, r0, r1, r_ai)):
        raise ValueError('Invalid income share')
    t = estimate(D, F, u, k, p, z, e)
    before = (1-b0)*D+r0*F
    home = (1-b1)*t['domestic_after']+r1*t['foreign_legacy']+r_ai*t['foreign_ai']
    away = b1*t['domestic_after']+(1-r1)*t['foreign_legacy']+(1-r_ai)*t['foreign_ai']
    close(home+away, (D+F)*p*t['quantity'])
    close(before+b0*D+(1-r0)*F, D+F)
    return home-before


def calc(name='inputs.csv', demand=(1., .8)):
    for item in read(name):
        D, F = float(item['D']), float(item['F'])
        for k, u in product(demand, (0., 1.)):
            t = estimate(D, F, u, k)
            endpoints = [estimate(d, f, u, k)['delta'] for d, f in corners(item)]
            yield dict(country=item['country'], sector=item['sector'], k=k, u=u,
                       embedded_foreign_pct=100*F/(D+F), **t,
                       min_delta=min(endpoints), max_delta=max(endpoints),
                       break_r_if_b0=-t['delta']/t['foreign_ai'],
                       break_r_if_b20=-.8*t['delta']/t['foreign_ai'])


def thresholds():
    """Raw thresholds. Sensitivities only, no probability weights."""
    for name, release, year in [('current.csv', '2026-11', 2024), ('inputs.csv', '2026-02-cache', 2022)]:
        for item in read(name):
            D, F = float(item['D']), float(item['F'])
            basic = estimate(D, F)
            full = estimate(D, F, 1.)
            limits = [estimate(d, f)['break_u'] for d, f in corners(item)]
            cap = [resident(d, f, 0, 1, .2, .2, 0, 0, .2) for d, f in corners(item)]
            # b, r here refer to all domestic and all old foreign factor receipts.
            absent = resident(D, F, 0, 1, .8, .8, .5, .5, 0)
            displaced = resident(D, F, 1, 1, .8, .8, .5, .5, 0)
            close(displaced-absent, -.30*basic['foreign_ai'])
            yield dict(release=release, year=year, country=item['country'], sector=item['sector'],
                       X=D+F, g=F/(D+F), u_star=basic['break_u'], u_min=min(limits),
                       u_max=max(limits), k_add=basic['break_k'], k_offset=full['break_k'],
                       r_star_b20=.8*basic['break_u'], r_min=.8*min(limits), r_max=.8*max(limits),
                       cap_delta=resident(D, F, 0, 1, .2, .2, 0, 0, .2),
                       cap_min=min(cap), cap_max=max(cap),
                       legacy_add=absent, legacy_offset=displaced,
                       loss_best=resident(D, F, 1, .8, .2, .2, 0, 0, 1))


def vintages():
    for i in read('margins.csv'):
        a, b, c = [float(i[key]) for key in ('usd_mn_fva_2022_feb_cached',
                                             'usd_mn_fva_2022_nov', 'usd_mn_fva_2024_nov')]
        close(c-a, (b-a)+(c-b))
        yield dict(country=i['country'], same_year_vs_cache=b-a,
                   same_year_vs_cache_pct=100*(b/a-1), nov_2024_minus_2022=c-b,
                   nov_2024_minus_2022_pct=100*(c/b-1), cross_year_vs_cache=c-a)


def sector_orders():
    us = {row['country']: float(row['us_exgr_2024_pct']) for row in read('margins.csv')}
    for row in read('current.csv'):
        D, F = float(row['D']), float(row['F'])
        S, X = us[row['country']], D+F
        lo, hi = max(0., S+X-100)/X, min(S, X)/X
        t = estimate(D, F, 1)
        h = (1-t['break_k'])/SHOCK
        low, high = [estimate(D, F, 1, 1-SHOCK*v)['delta'] for v in (hi, lo)]
        prop = estimate(D, F, 1, 1-SHOCK*S/100)['delta']
        limits = [(1-estimate(d, f, 1)['break_k'])/SHOCK for d, f in corners(row)]
        yield dict(country=row['country'], sector=row['sector'], national_us=S,
                   h_low=lo, h_high=hi, h_star=h, hstar_min=min(limits),
                   hstar_max=max(limits), us_break=X*h, min_delta=low, max_delta=high,
                   proportional_delta=prop)


def joint(cells, S):
    """Worst allocation at full offset. Outside sectors have capacity 100-sum(X).
    Admits zero US sales in selected cells. Re-sort in each sensitivity draw.
    """
    if not 0 <= S <= 100 or not cells:
        raise ValueError('Invalid US share or empty selection')
    records = []
    for D, F in cells:
        t = estimate(D, F, 1)
        X = D+F
        records.append((P-F/X, X, t['delta']))
    selected = sum(x for _, x, _ in records)
    if selected+S > 100:
        raise ValueError('Unselected exports cannot absorb all US sales')
    B = sum(rate*X for rate, X, _ in records)
    remaining = S
    lost, allocated = 0., []
    for rate, X, _ in sorted(records, reverse=True):
        mass = min(X, remaining)
        lost += mass*rate
        remaining -= mass
        allocated.append(mass)
    maximum = sum(delta for _, _, delta in records)
    discount = SHOCK * P**(-E)
    # If intensity can vary across destinations, per US dollar retained VA <= p-z.
    flex = min(B, (P-Z)*S)
    if lost > flex+1e-12:
        raise ArithmeticError('Relaxation tighter than original')
    minimum = maximum-discount*lost
    return dict(selected_X=selected, max_us_selected=min(S, selected),
                min_delta=minimum, max_delta=maximum,
                min_delta_flexible=maximum-discount*flex,
                min_delta_unconstrained=maximum-discount*B,
                proportional_delta=maximum-discount*B*S/100,
                first_us=allocated[0], second_us=allocated[1] if len(cells)>1 else None)


def buyer_bounds():
    for margin in read('margins.csv'):
        c, s = margin['country'], margin['us_exgr_2024_pct']
        rows = [i for i in read('current.csv') if i['country'] == c]
        cells = [(float(i['D']), float(i['F'])) for i in rows]
        t = joint(cells, float(s))
        # Values at joint endpoints are diagnostics, not claimed extrema over all
        # points of the input rectangle for the non-affine fractional allocation.
        sensitivity = [joint(group, v) for v in (float(s)-half(s), float(s)+half(s))
                       for group in product(*(corners(i) for i in rows))]
        yield dict(country=c, **t, corner_runs=len(sensitivity),
                   corner_low=min(r['min_delta'] for r in sensitivity),
                   corner_high=max(r['min_delta'] for r in sensitivity))


def payroll():
    rows = read('jobs.csv')
    n0, n1 = [float(x['jobs_thousands']) for x in rows]
    w0, w1 = [float(x['monthly_nis']) for x in rows]
    t0, t1 = [float(x['monthly_tax_nis']) for x in rows]
    n = n0+n1
    tax = n0*t0+n1*t1
    total = n0*w0+n1*w1
    h = .1*n
    if min(n0, n1) < h:
        raise ValueError('Stated displacement endpoints no longer feasible')
    for displaced in (0., h*n1/n, h):
        loss = ((h-displaced)*w0+displaced*w1)/total
        receipt_loss = ((h-displaced)*t0+displaced*t1)/tax
        yield dict(foreign_tax_share=n1*t1/tax, tax_loss_share=receipt_loss,
                   net_pay_loss_share=(loss*total-receipt_loss*tax)/(total-tax),
                   foreign_job_share=n1/n, foreign_wage_bill_share=n1*w1/total,
                   jobs_lost_thousands=h, foreign_lost_thousands=displaced,
                   wage_bill_loss_share=loss, residual_if_80pct_replaced=.2*loss)


def reconcile():
    for row, check in zip(read('jobs.csv'), read('salary_checks.csv'), strict=True):
        n, w, t, a = [float(row[k]) for k in ('jobs_thousands', 'monthly_nis',
                                              'monthly_tax_nis', 'annual_tax_bn_nis')]
        reported_wage = float(check['annual_salary_bn_nis_d18'])
        printed = float(check['annual_tax_printed_d19'])
        # Diagram 19 says billions but labels use a scale consistent with millions.
        implied_n = printed*1000/(12*t)
        annual_tax = n*t*12/1e6
        annual_wage = n*w*12/1e6
        for calc, published in [(annual_tax, a), (annual_wage, reported_wage),
                                (printed/1000, a), (implied_n*w*12/1e6, reported_wage)]:
            if abs(calc-published) > .05:
                raise ArithmeticError('Displayed annual totals incompatible with rounding')
        if abs(implied_n-n) > .5:
            raise ArithmeticError('Implied job count outside half a thousand')
        yield dict(employer=row['ownership'], annual_pay_bn=annual_wage, annual_tax_bn=annual_tax,
                   tax_error_vs_d19_mn=annual_tax*1000-printed,
                   inferred_jobs_thousands=implied_n, inferred_pay_bn=implied_n*w*12/1e6)


def csv_text(rows):
    out = StringIO()
    rows = list(rows)
    w = csv.DictWriter(out, fieldnames=rows[0], lineterminator='\n')
    w.writeheader()
    for r in rows:
        w.writerow({key: round(v, 9) if isinstance(v, float) else v for key, v in r.items()})
    return out.getvalue()


def results():
    validate()
    data = {'scenario.csv': calc(), 'current_scenarios.csv': calc('current.csv', (1., .8, 1.03)),
            'incidence.csv': payroll(), 'thresholds.csv': thresholds(), 'vintages.csv': vintages(),
            'sector_orders.csv': sector_orders(), 'buyer_bounds.csv': buyer_bounds(),
            'reconciliation.csv': reconcile()}
    return {name: csv_text(rows) for name, rows in data.items()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Replace derived files after computation')
    args = parser.parse_args()
    for name, value in results().items():
        path = ROOT/name
        if args.write:
            path.write_bytes(value.encode('utf-8'))
        if value.encode('utf-8') != path.read_bytes():
            raise SystemExit('Mismatch in '+name)
        print(f'{name} checked ({len(value.splitlines())-1} rows)')
