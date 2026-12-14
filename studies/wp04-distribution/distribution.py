"""One-way WP05 to WP04 bridge. Standard library only."""
import csv
from itertools import product
from pathlib import Path
import sys
from statistics import median

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'wp05-trade'))
from synthetic import chain

WAGE = (.09, .16, .20, .25, .30)
DOWN = (0, 0, .03, .17, .80)
UP = (0, 0, 0, .05, .95)
BUDGET = (.45, .35, .25, .15, .10)
EQUAL = (.2,) * 5


def experiment(price=1., levy=0., equal=False, budget=BUDGET):
    if price <= 0 or not 0 <= levy <= 1 or len(budget)!=5 or any(not 0<=a<=1 for a in budget):
        raise ValueError("Check price, levy and consumption shares")
    down, up = (EQUAL, EQUAL) if equal else (DOWN, UP)
    b, f, m = .8, .25, .4
    accounts = chain(b=b, f=f, mu=m)
    extra_d = (1-b)*(accounts['downstream_profit']-m)
    extra_u = f*accounts['upstream_profit']
    gain = extra_d + extra_u
    assert min(extra_d,extra_u) > 0
    households = []
    for i, (w,d,u,a) in enumerate(zip(WAGE,down,up,budget),1):
        y0 = w + d*(1-b)*m
        labor = w*(accounts['wage_bill']-1)
        capital_d, capital_u = d*extra_d, u*extra_u
        pre = y0+labor+capital_d+capital_u
        tax = levy*(capital_d+capital_u)
        transfer = levy*gain/5
        nominal = pre-tax+transfer
        index = price**a
        real = nominal/index
        households.append(dict(type=i, baseline=y0, labor_change=labor,
                               downstream_change=capital_d, upstream_change=capital_u,
                               pre=pre, tax=tax, transfer=transfer, nominal=nominal,
                               price_index=index, price_effect=real-nominal, real=real,
                               real_change_pct=100*(real/y0-1), need=y0*index-pre))
    return accounts, households


def summarize(rows):
    need = sum(max(0,x['need']) for x in rows)
    surplus = sum(max(0,-x['need']) for x in rows)
    return dict(median_level_change_pct=100*(median(x['real'] for x in rows)/
                                             median(x['baseline'] for x in rows)-1),
                median_individual_pct=median(x['real_change_pct'] for x in rows),
                first_group_pct=rows[0]['real_change_pct'],
                losers=sum(x['real_change_pct'] < -1e-10 for x in rows),
                need=need, surplus=surplus, slack=surplus-need)


def write(name, rows):
    with (ROOT/name).open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:round(v,10) if isinstance(v,float) else v for k,v in row.items()})


if __name__ == '__main__':
    write("synthetic_households.csv",experiment()[1])
    runs=[]
    for p,t,flat in product((.75,1.,1.15),(0.,.5,1.),(False,True)):
        runs.append(dict(price=p,levy=t,ownership='equal' if flat else 'concentrated',
                         **summarize(experiment(p,t,flat)[1])))
    write('synthetic_scenarios.csv',runs)
