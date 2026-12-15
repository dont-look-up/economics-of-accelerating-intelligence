"""Second implementation of T2.1 arithmetic. No imports from the study model.
The revision author saw the numerical results. This is not a blind review.
"""
from decimal import Decimal as N, getcontext
from itertools import product
from pathlib import Path
import csv

getcontext().prec = 48
ROOT = Path(__file__).resolve().parent
P = N('.90')
Z = N('.05')
Q = 1/(P * P.sqrt())
TOL = N('5.01e-10')
count = 0


def table(name):
    with (ROOT/name).open(encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def check(a, b):
    global count
    if abs(N(a)-N(b)) > TOL:
        raise ArithmeticError((a, b))
    count += 1


def delta(d, f, k, u):
    """Decompose into growth of initial content less unit concessions."""
    return (Q*k-1)*d - Q*k*(d+f)*(N('.15')-u*N('.05'))


def industry(rows, thresholds, orders, release, inputs):
    seen = 0
    for i in table(inputs):
        country, sector = i['country'], i['sector']
        d, f = N(i['D']), N(i['F'])
        half = N('.5') if (country, sector, inputs) == ('ISR', 'computer', 'current.csv') else N('.05')
        vertices = [(d+s*half, f+t*N('.05')) for s, t in product([-1,1], repeat=2)]
        x = d+f

        def matches(r):
            return r['country'] == country and r['sector'] == sector

        for row in filter(matches, rows):
            k, u = N(row['k']), N(row['u'])
            change = delta(d, f, k, u)
            new = delta(d, f, k, 1)-delta(d, f, k, 0)
            old = k*Q*P*x - new - d - change
            vv = [delta(a,b,k,u) for a,b in vertices]
            for key, target in {
                    'embedded_foreign_pct': 100*f/x, 'quantity': k*Q, 'delta': change,
                    'domestic_after': d+change, 'foreign_legacy': old, 'foreign_ai': new,
                    'break_k': d*k/(d+change), 'break_u': u-change/new,
                    'min_delta': min(vv), 'max_delta': max(vv),
                    'break_r_if_b0': -change/new, 'break_r_if_b20': -N('.8')*change/new
            }.items():
                check(row[key], target)
            seen += 1
        line, = [r for r in thresholds if matches(r) and r['release'] == release]
        root = lambda a,b: 1 + (1-P-(1-1/Q)*a/(a+b))/Z
        box = [root(*v) for v in vertices]
        zeros = [Q*(a+b)*Z*(N('.20') - N('.80')*root(a,b)) for a,b in vertices]
        for key, target in {
            'g':f/x, 'X':x, 'u_star':root(d,f), 'u_min':min(box), 'u_max':max(box),
            'k_add':d/(d+delta(d,f,1,0)), 'k_offset':d/(d+delta(d,f,1,1)),
            'r_star_b20':N('.8')*root(d,f), 'r_min':min(box)*N('.8'), 'r_max':max(box)*N('.8'),
            'cap_min':min(zeros), 'cap_max':max(zeros),
            'cap_delta':Q*x*Z*(N('.2') - N('.8')*root(d,f)),
            'legacy_add':N('.2')*delta(d,f,1,0)+N('.5')*(Q-1)*f,
            'legacy_offset':N('.2')*delta(d,f,1,1)+N('.5')*((Q-1)*f-Q*Z*x),
            'loss_best':N('.8')*(delta(d,f,N('.8'),1)+Q*Z*x)
        }.items():
            check(line[key], target)
        if inputs == 'current.csv':
            order, = filter(matches, orders)
            margin, = [r for r in table('margins.csv') if r['country'] == country]
            s = N(margin['us_exgr_2024_pct'])
            h = lambda a,b: 5*delta(a,b,1,1)/(a+delta(a,b,1,1))
            limits = [h(a,b) for a,b in vertices]
            for key,target in {
                'national_us': s, 'h_low':0, 'h_high':1, 'h_star':h(d,f),
                'hstar_min':min(limits), 'hstar_max':max(limits), 'us_break':h(d,f)*x,
                'min_delta':delta(d,f,N('.8'),1), 'max_delta':delta(d,f,1,1),
                'proportional_delta':delta(d,f,1-s/500,1)
            }.items():
                check(order[key], target)
    if seen != len(rows):
        raise ValueError('Unmatched rows')


def vertices(cells, us):
    """Enumerate the rectangle corners and all cuts by the destination budget."""
    others = 100-sum(d+f for d,f in cells)
    slots = [d+f for d,f in cells]+[others]
    outcomes = []
    for free in range(len(slots)):
        rest = [j for j in range(len(slots)) if j != free]
        for corner in product(*[(N(0),slots[j]) for j in rest]):
            allocation = dict(zip(rest,corner))
            allocation[free] = us-sum(corner)
            if 0 <= allocation[free] <= slots[free]:
                outcomes.append(sum(delta(d, f, 1-allocation[j]/slots[j]/5, 1)
                                    for j,(d,f) in enumerate(cells)))
    return min(outcomes), max(outcomes)


def markets():
    for margin, bounds in zip(table('margins.csv'), table('buyer_bounds.csv'), strict=True):
        c = margin['country']
        rows = [i for i in table('current.csv') if i['country'] == c]
        cells = [(N(i['D']),N(i['F'])) for i in rows]
        s = N(margin['us_exgr_2024_pct'])
        low, high = vertices(cells,s)
        check(bounds['min_delta'],low)
        check(bounds['max_delta'],high)
        independent = sum(delta(d,f,N('.8'),1) for d,f in cells)
        check(bounds['min_delta_unconstrained'],independent)
        # Feasible witness for the relaxed problem. At full displacement US sales
        # carry at least Z old foreign VA. Use the entire cell where capacity permits.
        if s >= sum(d+f for d,f in cells):
            check(bounds['min_delta_flexible'],independent)
        else:
            weights = [P*(d+f)-f for d,f in cells]
            allocation = [s*w/sum(weights) for w in weights]
            counterfactual = N(0)
            for (d,f),a in zip(cells,allocation):
                rest = d+f-a
                foreign_rest = f-Z*a
                if not Z*rest <= foreign_rest < P*rest:
                    raise ArithmeticError('Infeasible flexible witness')
                counterfactual += Q*(P*rest-foreign_rest)+Q*N('.8')*(P-Z)*a-d
            check(bounds['min_delta_flexible'],counterfactual)
        shifts = []
        for (d,f),row in zip(cells,rows):
            width = N('.5') if row['D'] == '21' else N('.05')
            shifts.append([(d+a*width,f+b*N('.05')) for a,b in product([-1,1],repeat=2)])
        values = [vertices(v,s+i*N('.05'))[0] for v in product(*shifts) for i in [-1,1]]
        check(bounds['corner_low'],min(values))
        check(bounds['corner_high'],max(values))
        check(bounds['corner_runs'],len(values))


def payments():
    first, second = table('jobs.csv')
    n = [N(i['jobs_thousands']) for i in (first,second)]
    gross = [N(i['monthly_nis']) for i in (first,second)]
    tax = [N(i['monthly_tax_nis']) for i in (first,second)]
    net = [w-t for w,t in zip(gross,tax)]
    for line in table('incidence.csv'):
        f = N(line['foreign_lost_thousands'])
        retained = [n[0]-(sum(n)/10-f),n[1]-f]
        for field,z in [('tax_loss_share',tax),('wage_bill_loss_share',gross),('net_pay_loss_share',net)]:
            total = sum(a*b for a,b in zip(z,n))
            remaining = sum(a*b for a,b in zip(z,retained))
            check(line[field],1-remaining/total)
        check(line['foreign_tax_share'],n[1]*tax[1]/sum(a*b for a,b in zip(n,tax)))
    for j,(line,raw) in enumerate(zip(table('reconciliation.csv'),table('salary_checks.csv'))):
        published = N(raw['annual_tax_printed_d19'])
        check(line['annual_pay_bn'],gross[j]*n[j]*12/10**6)
        check(line['annual_tax_bn'],tax[j]*n[j]*12/10**6)
        check(line['tax_error_vs_d19_mn'],tax[j]*n[j]*12/1000-published)
        check(line['inferred_jobs_thousands'],published*1000/tax[j]/12)
        check(line['inferred_pay_bn'],published/1000*gross[j]/tax[j])


if __name__ == '__main__':
    thresholds, orders = table('thresholds.csv'), table('sector_orders.csv')
    industry(table('scenario.csv'),thresholds,orders,'2026-02-cache','inputs.csv')
    industry(table('current_scenarios.csv'),thresholds,orders,'2026-11','current.csv')
    markets()
    payments()
    print(f'Passed {count} numerical checks against a 48-digit Decimal implementation.')
