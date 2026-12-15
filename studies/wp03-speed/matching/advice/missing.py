"""Aggregate support and selection on the odds of a missing outcome.

No estimation on individuals. Reconstruct aggregates solely under the
equal-denominator and rounding hypotheses in missing.md.
"""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import argparse
from math import ceil, floor

from examine import load, save
from weights import rad


def counts(means,n):
    cand=[]
    for s in means:
        lo,hi = ceil((Q(s)-rad(s))*n),floor((Q(s)+rad(s))*n)
        if lo>hi:
            return None
        # A cell with fewer digits can admit several outcomes. Keep these
        # as a contiguous integer interval and use exact Minkowski sums.
        cand.append((lo,hi))
    return cand


def possible(rows,base):
    by_wave = []
    for r in rows[:3]:
        ok = []
        for n in range(1,base+1):
            x = counts(r,n)
            if x:
                ok.append((n,x))
        by_wave.append(ok)
    feasible = []
    for trio in product(*by_wave):
        sizes = [n for n,_ in trio]
        total = sum(sizes)
        pooled = counts(rows[3],total)
        if not pooled:
            continue
        for j,(lo,hi) in enumerate(pooled):
            a=sum(i[j][0] for _,i in trio)
            b=sum(i[j][1] for _,i in trio)
            if max(lo,a)>min(hi,b):
                break
        else:
            assert all(m[0][0]==m[0][1] for _,m in trio)
            feasible.append([*sizes,*(m[0][0] for _,m in trio)])
    return feasible


def recover():
    data = load('summaries.csv')
    observed = []
    for arm in load('response.csv'):
        rows = [r for r in data if r['arm']==arm['arm']]
        assert [int(r['wave']) for r in rows]==[1,2,3,4]
        items = [[r[k] for k in ('employment','applications','interviews','offers')]
                 for r in rows]
        n = int(arm['n'])
        fits = possible(items,n)
        print('aggregate witnesses',arm['arm'],len(fits))
        assert len(fits)==1
        observed.append([arm['arm'],n,*fits[0]])
    assert [r[0] for r in observed]==['control','preference','AI','combined']
    return observed


def contrasts(data):
    c,p,a,b=[row[1] for row in data]
    return {
        'pool':[-Q(c,c+p),-Q(p,c+p),Q(a,a+b),Q(b,a+b)],
        'half':[-Q(1,2),-Q(1,2),Q(1,2),Q(1,2)],
        'AI_control':[-1,0,1,0],
        'both_control':[-1,0,0,1],
        'pref_control':[-1,1,0,0],
        'both_pref':[0,-1,0,1],
        'interaction':[1,-1,-1,1]
    }


def bounds(items,weights,g,in_cells=False):
    bottom=top=Q(0)
    for (base,n,y),w in zip(items,weights,strict=True):
        if w==0:
            continue
        assert 0<y<n<base
        m=base-n
        lo = 0 if g is None else m*y/(y+(n-y)*g)
        hi = m if g is None else m*y*g/(y*g+n-y)
        if in_cells:
            lo,hi=ceil(lo),floor(hi)
            if lo>hi:
                return None
        r,s=sorted([Q(w,base)*(y+x) for x in (lo,hi)])
        bottom+=r
        top+=s
    return bottom,top


def ambiguous(x):
    return x is not None and x[0]<=0<=x[1]


def root(items,w):
    left,right=Q(1),Q(1000)
    assert not ambiguous(bounds(items,w,left))
    assert ambiguous(bounds(items,w,right))
    while right-left>Q('1e-10'):
        mid=(left+right)/2
        if ambiguous(bounds(items,w,mid)):
            right=mid
        else:
            left=mid
    grid={Q(1)}
    for (base,n,y),a in zip(items,w,strict=True):
        if not a:
            continue
        for x in range(1,base-n):
            r=Q(x*(n-y),y*(base-n-x))
            grid.add(max(r,1/r))
    seq=sorted(grid)
    j=next(j for j,g in enumerate(seq) if ambiguous(bounds(items,w,g,True)))
    assert seq[j]>=left and not ambiguous(bounds(items,w,seq[j-1],True))
    return left,right,seq[j]


def times(x,y):
    v=[0]*(len(x)+len(y)-1)
    for j,a in enumerate(x):
        for k,b in enumerate(y):
            v[j+k]+=a*b
    return v


def common(items,weights):
    # Expand the difference over a common denominator in the odds
    # multiplier. Coefficient ratios enclose the answer on [0,infinity].
    top=[Q(0)]*(len(items)+1)
    bot=[1]
    for _,n,y in items:
        bot=times(bot,[n-y,y])
    for k,(base,n,y) in enumerate(items):
        arm=[y*(n-y),y*(y+base-n)]
        for j,(_,a,b) in enumerate(items):
            if k!=j:
                arm=times(arm,[a-b,b])
        top=[p+Q(weights[k],base)*q for p,q in zip(top,arm,strict=True)]
    ratios=[v/d for v,d in zip(top,bot,strict=True)]
    assert min(ratios)>0
    for g in (Q(0),Q(1,10),Q(1),Q(10),Q(1000)):
        v=sum(w*(y+Q(g*y*(base-n),n-y+g*y))/base
              for w,(base,n,y) in zip(weights,items))
        calc=sum(c*g**j for j,c in enumerate(top))/sum(c*g**j for j,c in enumerate(bot))
        assert v==calc and min(ratios)<=calc<=max(ratios)
    return [(j,str(t),d,float(q)) for j,(t,d,q) in enumerate(zip(top,bot,ratios))]


def run(dest):
    data = recover()
    save(dest,'support','arm enrolled n1 n2 n3 employed1 employed2 employed3',data)
    items=[(r[1],r[2],r[5]) for r in data]
    sums=[]
    critical=[]
    weights=contrasts(data)
    for name,w in weights.items():
        assert sum(w)==0
        left,right,cut=root(items,w)
        critical.append([name,str(left),str(right),float(right),str(cut),float(cut)])
        for g in [Q(1),Q(5,4),Q(3,2),Q(2),Q(3),Q(5),Q(10),None]:
            lo,hi=bounds(items,w,g)
            count=bounds(items,w,g,True)
            if count is not None:
                assert lo<=count[0]<=count[1]<=hi
            sums.append([name,float(g) if g else 'free',float(lo),float(hi),
                         *(['',''] if count is None else map(float,count))])
    save(dest,'odds','contrast gamma lower upper lower_grid upper_grid',sums)
    save(dest,'critical','contrast low_exact high_exact upper_root discrete_exact discrete',critical)
    report=[]
    for key in ('pool','half'):
        report.extend((key,*r) for r in common(items,weights[key]))
    save(dest,'common_odds','contrast power numerator denominator ratio',report)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    run(cli.parse_args().folder)
