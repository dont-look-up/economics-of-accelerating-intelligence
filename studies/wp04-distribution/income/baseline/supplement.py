"""Post-design sensitivity, arithmetic and plot data. Standard library only."""
import argparse
import csv
from fractions import Fraction
from functools import lru_cache
from io import StringIO
from itertools import permutations, product
from statistics import median

from income import BASE, SETTINGS, LAB, DIRECT, PENSION, market, evaluate, change
from split import ORDERS, arrays, at_order, names, exact, SLOTS
from theorem_check import report as theorem_report

BENCH = (1.25, 1.5, .4, .15)


def kind(lo, hi):
    if hi < -1e-10:
        return 'negative'
    if lo > 1e-10:
        return 'positive'
    if lo < -1e-10 and hi > 1e-10:
        return 'both'
    return 'boundary'


def who(x, k):
    return {i+1 for i,v in enumerate(x) if v == sorted(x)[k]}


def assignment(s, order):
    m,e,l,b = s
    x,y = [at_order(t,order) for t in arrays(m,l)]
    scale = (.55*m)**(-e-b)
    growth = [change(u,scale*v) for u,v in zip(x,y)]
    old, new = who(x,2), who(y,2)
    low, last = who(x,0), who(y,0)
    if len(low) != 1:
        raise ArithmeticError("Initial minimum is not unique")
    label = lambda a: '+'.join(map(str,sorted(a)))
    return dict(order=names(order), median0=median(x)/1e6, median1=scale*median(y)/1e6,
                ranked_pct=change(median(x),scale*median(y)), individual_pct=median(growth),
                median_slot0=label(old), median_slot1=label(new),
                median_switch=int(old.isdisjoint(new)), median_tie0=int(len(old)>1),
                min_switch=int(low.isdisjoint(last)), bottom_pct=change(min(x),scale*min(y)),
                initial_min_pct=growth[next(iter(low))-1],
                losses=sum(g < -1e-10 for g in growth))


def unpaired(m, l):
    """Direct and pension claims have their own fixed order across states."""
    d = sorted(set(permutations((0,0,3,7,90))))
    p = tuple(permutations((0,5,15,30,50)))
    if (len(d),len(p)) != (60,120):
        raise ArithmeticError("Invalid rank set")
    def ratio(da, pa):
        claims = [10*v+round(10*l)*w for v,w in zip(da,pa)]
        x = sorted(8000*i+80*h for i,h in zip(SLOTS,claims))[2]
        y = sorted(4200*i+(55 if m==1.25 else 110)*h for i,h in zip(SLOTS,claims))[2]
        return Fraction(y,x), da, pa
    all_values = [ratio(da,pa) for da,pa in product(d,p)]
    return min(all_values),max(all_values)


@lru_cache(None)
def evidence(m, l):
    pure_lo, pure_hi, lo, hi, _, witness = exact(m,l)
    if (lo,hi) != (pure_lo,pure_hi):
        raise ArithmeticError("Check the common order theorem")
    (ulo,_,_),(uhi,d,p) = unpaired(m,l)
    return dict(markup=m,payout=l,paired_min=str(lo),paired_max=str(hi),
                paired_max_order=witness[0],free_min=str(ulo),free_max=str(uhi),
                free_max_direct=' '.join(map(str,d)), free_max_pension=' '.join(map(str,p)))


def demands(s):
    """A single autonomous foreign quantity schedule p**(-e) for all payouts."""
    m,e,l,b = s
    p = .55*m
    alpha0 = .8 + .4*(1+l)*.2
    alpha1 = .42 + .4*(1+l)*(p-.55)
    q0 = 1/(1-b*alpha0)
    q1 = p**(-e)/(1-b*alpha1/p)
    return p, alpha0, alpha1, q0, q1, (q1/q0)*p**e


def sensitivity(s):
    m,e,l,b = s
    p, a0, a1, q0, q1, rho = demands(s)
    base = evaluate(s)
    stats = [assignment(s,o) for o in ORDERS]
    lo,hi = base['median_min'],base['median_max']
    adj = lambda x: 100*(rho*(1+x/100)-1)
    free = evidence(m,l)
    ulo,uhi = [change(1,float(Fraction(free['free_'+key]))*p**(-e-b)) for key in ('min','max')]
    first = lambda k: sum(o[k] for o in stats)
    return dict(markup=m,elasticity=e,payout=l,budget=b,paired_class=kind(lo,hi),
                median_min=lo,median_max=hi,individual_min=min(o['individual_pct'] for o in stats),
                individual_max=max(o['individual_pct'] for o in stats),
                switch_median=first('median_switch'),tie0=first('median_tie0'),
                switch_bottom=first('min_switch'),
                opposite_sign=sum(o['ranked_pct']*o['individual_pct']<0 for o in stats),
                free_min=ulo,free_max=uhi,free_class=kind(ulo,uhi),
                free_wider=int(uhi-hi>1e-9 or lo-ulo>1e-9),ref_price_limit=(1-p**e)/.13,
                foreign_q0=q0,foreign_q1=q1,rho=rho,foreign_real_gdp_pct=change(q0,.87*q1),
                foreign_cash_pct=change(q0*a0,q1*a1*p**(-b)),
                foreign_median_min=adj(lo),foreign_median_max=adj(hi),
                foreign_sorted=adj(base['median_sorted']),foreign_class=kind(adj(lo),adj(hi)),
                foreign_free_class=kind(adj(ulo),adj(uhi)))


def decomposition(s,order):
    m,e,l,b = s
    pre,post = market(s,False),market(s)
    P = post['index']
    dr = post['rent']-pre['rent']
    for i,j in enumerate(order):
        x = LAB[i]*pre['wages'] + .4*(DIRECT[j]+l*PENSION[j])*pre['rent']
        hours = LAB[i]*(post['wages']-pre['wages'])
        shares = .4*DIRECT[j]*dr
        pension = .4*l*PENSION[j]*dr
        nominal = x + hours + shares + pension
        price = nominal*(1/P-1)
        real = nominal+price
        # Post-hoc balanced uniform rebate of incremental distributed claims.
        tax = shares+pension
        rebate = .4*(1+l)*dr/5
        yield dict(markup=m,elasticity=e,payout=l,budget=b,order=names(order),slot=i+1,
                   portfolio=j+1,pre=x,hours=hours,direct=shares,pension=pension,price=price,
                   real=real,pct=change(x,real),tax=tax,rebate=rebate,real_rebate=(nominal-tax+rebate)/P,
                   gap=P*x-nominal)


def plotdata():
    for j in range(101):
        s=BENCH[:3]+(j/200,)
        r=evaluate(s)
        rho=demands(s)[-1]
        yield dict(budget_pct=j/2, low=r['median_min'], high=r['median_max'],
                   together=r['median_sorted'], foreign_low=100*(rho*(1+r['median_min']/100)-1),
                   foreign_high=100*(rho*(1+r['median_max']/100)-1))


def sources():
    with (BASE/'observed.csv').open() as f:
        data=list(csv.DictReader(f))
    with (BASE/'observed_direct.csv').open() as f:
        direct,=csv.DictReader(f)
    cases=[r for r in data if r['source']=='HFCS21' and r['group']!='all']
    lines=['HFCS aggregate lower bound (percentage points of all households)',
           'Equal 10% exposure in each group. Shift every holding rate by k standard errors.']
    for k in (-2,0,2):
        total=sum(float(r['weight'])*max(0,10-float(r['participation_pct'])-k*float(r['se_pp']))
                  for r in cases)
        lines.append(f'k={k} gives {total:.4f} pp')
    all_stocks = float(data[3]['participation_pct']) * float(data[3]['conditional_mean_thousand'])/100
    direct_stocks = float(direct['participation_pct']) * float(direct['conditional_mean_thousand'])/100
    lines += [f'SCF aggregate direct holdings ({direct_stocks:.4f} thousand USD per family)',
              f'SCF implied indirect-only participation {float(data[3]["participation_pct"])-float(direct["participation_pct"]):.1f} pp',
              f'SCF direct amount as share of all stock {100*direct_stocks/all_stocks:.4f} percent']
    components=[]
    for r in data[:3]:
        components.append([float(r['weight'])*(float(r['participation_pct'])+sign*.5)/100*
                           (float(r['conditional_mean_thousand'])+sign*.05) for sign in (-1,1)])
    portions=[100*v[2]/sum(v) for v in product(*components)]
    lines += [f'SCF top decile reconstructed share at display corners {min(portions):.4f} to {max(portions):.4f} percent',
              'SCF lower bound on uncompensated within bottom half (percentage points)']
    for h in (33.5,34,34.5):
        lower = max(0,25-h/2)
        lines.append(f'h={h:.1f} gives {lower:.2f} pp of the bin and {4*lower:.2f} percent of its exposed families')
    return '\n'.join(lines)+'\n'


def to_csv(rows):
    data=list(rows)
    f=StringIO(newline='')
    out=csv.DictWriter(f,fieldnames=data[0],lineterminator='\n')
    out.writeheader()
    for r in data:
        out.writerow({k:f'{v:.10f}' if isinstance(v,float) else v for k,v in r.items()})
    return f.getvalue()


def files():
    grid = [sensitivity(s) for s in SETTINGS]
    panels = [(BENCH,'12345'),(BENCH,'51234'),(BENCH,'52134'),((1.5,1.5,1,.15),'41235')]
    rows = [r for s,t in panels for r in decomposition(s,tuple(int(i)-1 for i in t))]
    return {'sensitivity.csv':to_csv(grid), 'exact_bounds.csv':to_csv(evidence(m,l)
            for m,l in product((1.25,1.5),(0,.4,1))),
            'rankings.csv':to_csv(assignment(BENCH,o) for o in ORDERS),
            'decomposition.csv':to_csv(rows), 'prices.csv':to_csv(plotdata()),
            'source_checks.txt':sources(), 'theorem_checks.txt':theorem_report()}


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='Replace derived supplement files')
    options=parser.parse_args()
    for name,body in files().items():
        target=BASE/name
        if options.write:
            target.write_text(body,encoding='utf-8')
        elif body != target.read_text(encoding='utf-8'):
            raise ArithmeticError(f'Archive mismatch in {name}')
        print('generated' if options.write else 'matched',name)
