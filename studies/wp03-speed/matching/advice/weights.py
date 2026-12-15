"""Support of standardized intensity contrasts. All arithmetic here is rational."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import argparse

import examine

ARMS = examine.ARMS
ZERO = (0,0,0)


def rad(x):
    n = len(x.split('.')[1]) if '.' in x else 0
    return Q(1, 2*10**n)


def projection(table, band, p, q):
    # Each atom is used once, after collecting shared regressors.
    terms = [('control',band,1)]
    terms.extend((a,'low',r-l) for a,l,r in zip(ARMS,p,q,strict=True))
    terms.extend((a,band,r) for a,r in zip(ARMS,q,strict=True))
    center=error=outer=Q(0)
    for ad,key,wt in terms:
        r = table[ad]
        center += wt*Q(r[key])
        error += abs(wt)*rad(r[key])
        outer += abs(wt)*(Q(r[key+'_se'])+rad(r[key+'_se']))
    width = error+Q(49,25)*outer
    return center,center,center-error,center+error,center-width,center+width


def vectors(size, any_mix):
    if size == 0:
        return [ZERO]
    if any_mix:
        return [tuple(size if k==j else 0 for k in range(3)) for j in range(3)]
    return [(size/3,)*3]


def domain(limit,ordered,any_mix,grid):
    for j,k in product(range(grid+1),repeat=2):
        if ordered and j>k:
            continue
        yield from product(vectors(limit*j/grid,any_mix),vectors(limit*k/grid,any_mix))


def extrema(table,band,limit,ordered,any_mix):
    vals = [(projection(table,band,p,q), p,q)
            for p,q in domain(limit,ordered,any_mix,1)]
    ans = []
    for j in range(6):
        where = sorted(vals,key=lambda x:(x[0][j],x[1],x[2]))[-1 if j%2 else 0]
        tag = lambda v: ':'.join(map(str,v))
        ans.extend([float(where[0][j]),tag(where[1])+' -> '+tag(where[2])])
    return ans


def check(table,band,limit,ordered,any_mix,res):
    # Total shares on a lattice, pure arms at each positive total where allowed.
    # At any fixed totals, all other mixtures are convex combinations.
    for p,q in domain(limit,ordered,any_mix,5):
        here = projection(table,band,p,q)
        for j,v in enumerate(here):
            direction = -1 if j%2 else 1
            assert direction*(float(v)-res[2*j])>=-1e-10


def main(target):
    curves = {}
    for r in examine.load('inputs.csv'):
        curves.setdefault(r['estimand'],{})[r['arm']]=r
    n=0
    for r in examine.load('results/mixture.csv'):
        p,q = ((Q(r[key])/3,)*3 for key in ('share_low','share_here'))
        ans = projection(curves[r['outcome']], r['intensity'], p,q)
        for j,k in [(0,'contrast'),(4,'lower_outer'),(5,'upper_outer')]:
            assert abs(float(ans[j])-float(r[k]))<1e-9
        n+=1
    assert n==96
    out = []
    cases = product(curves,('medium','high'),(Q(1),Q(9,10)),(False,True),(False,True))
    for outcome,band,limit,ordered,mixed in cases:
        r = extrema(curves[outcome],band,limit,ordered,mixed)
        check(curves[outcome],band,limit,ordered,mixed,r)
        out.append([outcome,band,float(limit),int(ordered),int(mixed),*r])
    headings = ['outcome','intensity','max_assigned','ordered','free_mix']
    for metric in ['printed','rounded','wide']:
        for side in ['min','max']:
            headings.extend([metric+'_'+side,metric+'_'+side+'_at'])
    examine.save(target, 'weights', ' '.join(headings),out)
    assert len(out)==48
    print('Checked 96 mixtures and 48 policy weight sets')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    main(cli.parse_args().folder)
