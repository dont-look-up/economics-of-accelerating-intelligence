"""Additional checks against Shariati, CSLS Report 2026-04 §§4B, 8A and 8B."""
from math import sqrt, fsum
from common import mean, rows, close
from timing import Data


def ranks(x):
    return [1 + sum(b<a for b in x) + (x.count(a)-1)/2 for a in x]


def corr(x,y):
    a = [v-mean(x) for v in x]
    b = [v-mean(y) for v in y]
    return fsum(u*v for u, v in zip(a,b))/sqrt(fsum(u*u for u in a)*fsum(v*v for v in b))


def reconstruct(out):
    data = Data()
    sectors = data.groups['sector']
    check = out.sheet('ca_csls', 'order origin spearman quoted_spearman initial_delta '
                      'quoted_initial_delta midpoint_delta plan_delta span_next quoted_span_next')
    for order in ('direct', 'reversed'):
        for t, rho, r, width in [(2024,0.86,0.66,34.1), (2025,0.79,-0.09,37.8)]:
            x = [data.actual(k,t,order) for k in sectors]
            y = [data.actual(k,t+1,order) for k in sectors]
            growth = [v-u for u,v in zip(x,y)]
            midpoint = [(v+u)/2 for u,v in zip(x,y)]
            p = [data.plans[k,t] for k in sectors]
            check(order,t,corr(ranks(x), ranks(y)),rho,corr(x,growth),r,
                  corr(midpoint,growth),corr(p,growth),max(y)-min(y),width)
    plans = out.sheet('ca_expectations', 'year source planner_pct up down same unknown '
                      'balance_pp hire train workflow')
    for r in rows('ca_responses'):
        if r['quarter'] != '3':
            continue
        t = int(r['year'])
        v = {k: float(x) for k,x in r.items() if x}
        plans(t,'CA25P',data.plans['all',t],v['up'],v['down'],v['same'],v['unknown'],
              v['up']-v['down'],v['hire'],v['train'],v['workflow'])
    x,y,z,k = 9.8,10.8,68.1,11.3
    close(x+y+z+k,100)
    plans(2026,'CSLS',data.plans['all',2026],x,y,z,k,x-y,12.1,48.7,47.5)
