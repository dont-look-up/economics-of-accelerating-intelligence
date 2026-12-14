"""Finite cohorts. Stocks are shares of the initial population. Synthetic inputs only."""
from itertools import product
from pathlib import Path
import math
import csv

HERE = Path(__file__).parent
SCALE = .02
DURATIONS = (6, 12, 24, 60, 120, 240)
DATES = (6, 12, 24, 60, 120, 240)


def rate(x, p, b):
    return p * (1 + b*x/(SCALE+x))


def simulate(n, D, p, b, delay=0, special=None):
    if not (0 < D <= 1 and 0 < p <= .5 and abs(b) <= .8 and
            n >= 1 and delay >= 0 and n + delay <= 240):
        raise ValueError('outside declared domain')
    if special is not None and not (1 <= special[0] <= 240 and 0 <= special[1] <= 1):
        raise ValueError('invalid common-date hazard')
    x = 0.
    stocks = [x]
    matched = []
    floor = p * (1 + min(b, 0))
    for t in range(1, 20001):
        h = special[1] if special and t == special[0] else rate(x, p, b)
        matched.append(x*h)
        x = x - matched[-1] + (D/n if delay < t <= delay+n else 0)
        if not (0 <= x <= D + 1e-12):
            raise ArithmeticError('population invariant failed')
        stocks.append(x)
        if t >= 240 and x/floor < 1e-11:
            break
    else:
        raise ArithmeticError('tail did not converge')
    if abs(math.fsum(matched) + x - D) > 1e-12:
        raise ArithmeticError('flow identity failed')
    return stocks


def write(name, columns, rows):
    with (HERE/name).open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(columns.split())
        out.writerows(rows)


def main():
    rows, focus, calendar = [], [], []
    for D,p,b in product((.01,.1,.3), (.05,.1,.2), (-.8,-.4,0,.4,.8)):
        for n in DURATIONS:
            for align,offset in [('start',0),('center',(240-n)//2),('end',240-n)]:
                x = simulate(n,D,p,b,offset)
                rows.append([D,p,b,n,align,offset,max(x),x.index(max(x)),math.fsum(x),
                             *[x[t] for t in DATES]])
    for b in (-.8,-.4,0,.4,.8):
        f,s = (simulate(n,.1,.1,b,(60-n)//2) for n in (12,60))
        focus.append([b,max(f)*100,max(s)*100,math.fsum(f),math.fsum(s),
                      math.fsum(f)-math.fsum(s),sum(f[:61])-sum(s[:61])])
    for q in (.05,.1,.15):
        for t in range(1,121):
            f,s = (simulate(n,.1,.1,0,(60-n)//2,(t,q)) for n in (12,60))
            calendar.append([t,q,math.fsum(f)-math.fsum(s)])
    write('synthetic_grid.csv','D p b n alignment offset peak_share peak_month stock_months x6 x12 x24 x60 x120 x240',rows)
    write('synthetic_focus.csv','b fast_peak_pct slow_peak_pct fast_months slow_months gap gap_through_60',focus)
    write('synthetic_calendar.csv','shock_month q gap',calendar)


if __name__ == '__main__':
    main()
