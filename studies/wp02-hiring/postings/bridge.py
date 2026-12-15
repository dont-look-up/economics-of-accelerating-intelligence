"""P4. Keep the monthly outcome, or constrain the two occupations' timing."""
from fractions import Fraction as Q
from heapq import heappush, heappop
from itertools import combinations, product
from math import prod, log, expm1
from pathlib import Path
import argparse

from distributed import add, mul, read_signal, HERE, output, MARKETS, S, I
from cohorts import window, WINDOWS, VARY, WEIGHTS, index_amounts

RTOL = Q(1, 10**8)
MAXCELLS = 50000


def subsets(items):
    for n in range(1, len(items)+1):
        for sub in combinations(sorted(items), n):
            yield frozenset(sub)


def fill(base, supplies):
    """Solve geometric-mean maximization on a fractional assignment graph.

    supplies is a list of (amount, eligible set) pairs. Identify the set
    with the lowest capacity per month. All mass that can reach it must
    go there in the proposed allocation. Remove it and its suppliers.
    """
    assert min(base)>0 and all(x>=0 and s for x,s in supplies)
    if not supplies:
        return base
    result = [None]*len(base)
    remaining, active = set(range(len(base))), supplies
    while remaining:
        def capacity(sub):
            resources = sum(x for x,s in active if s & sub)
            return Q(sum(base[i] for i in sub)+resources, len(sub))
        z, _, _, chosen = min((capacity(sub),-len(sub),tuple(sorted(sub)),sub)
                              for sub in subsets(remaining))
        for i in chosen:
            result[i] = z
        remaining -= chosen
        active = [(x,s) for x,s in active if not chosen & s]
    out = tuple(result)
    # The inequalities are necessary and sufficient by the finite flow cut theorem.
    assert not active and sum(out) == sum(base)+sum(x for x,_ in supplies)
    assert all(y>=v for y,v in zip(out,base))
    for sub in subsets(set(range(len(base)))):
        assert sum(out[i]-base[i] for i in sub) <= sum(x for x,s in supplies if s & sub)
    # An upper support attained at this allocation certifies optimality.
    slopes = tuple(Q(1,y) for y in out)
    assert cost(base, slopes, supplies) == len(base)
    return out


def cost(base, slopes, supplies=()):
    return sum(x*p for x,p in zip(base,slopes)) + sum(
        value*max(slopes[i] for i in s) for value,s in supplies)


def evaluate(v, n, flexible):
    scale = sum(v[2*n:])
    packs = tuple((x*scale,s) for x,s in flexible)
    y = fill(v[:n], packs)
    return Q(prod(y),prod(v[n:2*n])),y


def bound(cell, n, flexible):
    score,v,out = max((a,v,y) for v in cell for a,y in [evaluate(v,n,flexible)])
    # The support includes the flexible mass once for every vertex.
    slopes = tuple(Q(1,y) for y in out)
    extra = sum(
        value*max(slopes[i] for i in s) for value,s in flexible)
    def support(z):
        p = sum(x*y for x,y in zip(z,slopes)) + sum(z[2*n:])*extra
        return Q(prod(out), prod(z[n:2*n]))*(p/n)**n
    upper = max(support(z) for z in cell)
    assert upper>=score
    return score, v, out, upper


def children(c, n):
    size,i,j = max((sum((x-y)**2 for x,y in zip(c[i][:2*n],c[j][:2*n])),i,j)
                   for i,j in combinations(range(len(c)),2))
    if not size:
        raise ArithmeticError('cannot split a singleton')
    mid,twice = add(c[i],c[j]), tuple(mul(v,2) for v in c)
    for h in (i,j):
        yield twice[:h]+(mid,)+twice[h+1:]


def solve(cell,n,flexible=(),tol=RTOL):
    """Bound extrema over a stationary simplex. All products are rational."""
    assert tol>0 and all(len(v)==2*n+len(cell) for v in cell)
    best, witness, y, upper = bound(cell,n,flexible)
    heap = [(-upper,0,cell)]
    nodes = 1
    while heap and -heap[0][0]>(1+tol)*best:
        if nodes>=MAXCELLS:
            raise ArithmeticError('unresolved')
        for child in children(heappop(heap)[2],n):
            a,v,z,u = bound(child,n,flexible)
            if a>best:
                best,witness,y = a,v,z
            if u>best:
                heappush(heap,(-u,nodes,child))
            nodes += 1
    upper = max(best,-heap[0][0]) if heap else best
    assert best<=upper<=(1+tol)*best
    scale = sum(witness[2*n:])
    pi = tuple(Q(p,scale) for p in witness[2*n:])
    assert sum(pi)==1 and min(pi)>=0
    assert tuple(sum(p*v[i] for p,v in zip(pi,cell)) for i in range(2*n)) == tuple(
        Q(b,scale) for b in witness[:2*n])
    return best,upper,pi,tuple(Q(b,scale) for b in y),nodes


def basis(k,n):
    return tuple(int(k==j) for j in range(n))


def monthly(x, gain, avoid, q):
    assert 0<=q<1 and len(gain)==len(avoid)==3 and min(gain.start,avoid.start)>=3
    assert set(gain).isdisjoint(avoid)
    r,d = q.as_integer_ratio()
    cell = tuple(tuple((d-r)*x[t-j] for t in [*gain,*avoid])+basis(j,4)
                 for j in range(4))
    flex = []
    for t in range(gain.start-3,gain.stop):
        eligible = frozenset(i for i,tau in enumerate(gain) if 0<=tau-t<=3)
        assert eligible
        if r:
            flex.append((r*x[t],eligible))
    return solve(cell,3,flex)


def serialize(weights):
    return ' '.join(map(str,weights))


def monthly_sides(data,spec,q,inverse=False):
    label,b,e = window(spec)
    a = u = Q(1)
    rows = []
    for market in MARKETS:
        for t in (S,I):
            x = index_amounts(data,market,t,'equal')
            gain,avoid = (b,e) if ((t==I) ^ inverse) else (e,b)
            low,high,pi,y,nodes = monthly(x,gain,avoid,q)
            a *= low
            u *= high
            rows.append(dict(window=label,q=float(q),market=market,sector=t,
                     direction='min' if inverse else 'max',gain_first=gain.start,nodes=nodes,
                     optimum=low,outer=high,pi=serialize(pi),monthly_scaled=serialize(y)))
    assert a<=u<=(1+RTOL)**12*a
    return (1/a,1/u,rows) if inverse else (a,u,rows)


def change(x,n):
    return 100*expm1(log(x)/n)


def monthly_results(data,dest):
    proofs,results,zeros = [],[],[]
    for spec in WINDOWS[:2]:
        label = spec[0]
        for q in VARY[:-1]:
            a,l,ls = monthly_sides(data,spec,q,True)
            b,u,us = monthly_sides(data,spec,q)
            assert a<=b
            proofs += ls+us
            results.append(dict(window=label,q=float(q),outer_low=change(l,18),low=change(a,18),
                                high=change(b,18),outer_high=change(u,18)))
        # A negative sign is attainable for all q via no delays. Equality
        # is attainable as q increases towards 1 because avoided totals vanish.
        def crossed(q):
            x,y,_ = monthly_sides(data,spec,q)
            if x<1<=y:
                raise ArithmeticError('unresolved endpoint')
            return x>=1
        lo,hi = Q(0),Q(1)
        if crossed(lo):
            hi = lo
        else:
            for _ in range(18):
                mid = (lo+hi)/2
                if crossed(mid):
                    hi = mid
                else:
                    lo = mid
            assert not crossed(lo) and hi<1 and crossed(hi)
        zeros.append(dict(window=label,lo=float(lo),hi=float(hi)))
    output(dest/'monthly.csv',results)
    output(dest/'quarter.csv',proofs)
    output(dest/'zero.csv',zeros)

def exposures(values, period, L, descending):
    """All distinct cutoff choices. A common admission fraction in both sectors."""
    assert period.start>=L and 0<period.stop<=len(values)
    mandatory, optional = [],[]
    for t in range(period.start-L,period.stop):
        (mandatory if t>=period.start and t+L<period.stop else optional).append(t)
    def density(t):
        a,b = values[t]
        return Q(a,b)
    optional.sort(key=density,reverse=descending)
    def total(ts):
        return tuple(sum(values[t][i] for t in ts) for i in range(2))
    fixed = [total(range(period.start-j,period.stop-j)) for j in range(L+1)]
    cut = [total(mandatory+optional[:j]) for j in range(len(optional)+1)]
    return fixed,cut


def optimum(a,b):
    """argmax ratio and index. All lags have the same length."""
    j = 0
    for k in range(1,len(a)):
        if a[k]*b[j]>a[j]*b[k]:
            j = k
    return j


def prefix_cells(values, gain, avoid, L, q):
    if not (gain.start-L>=avoid.stop or avoid.start-L>=gain.stop):
        raise ValueError('jointly eligible origin months')
    assert all(min(x)>0 for x in values) and 0<=q<=1
    r,d = q.as_integer_ratio()
    def options(w,descending):
        fixed,cut = exposures(values,w,L,descending)
        if not q:
            cut = cut[:1]
        for k,v in enumerate(cut):
            if q==1 and not v[0]:
                continue
            yield k,tuple(tuple((d-r)*z[j]+r*v[j] for z in fixed) for j in range(2))
    for (g,(Sg,Ig)),(h,(Sb,Ib)) in product(options(gain,True),options(avoid,False)):
        a,b = optimum(Sg,Sb),optimum(Ib,Ig)
        # With different fixed lag laws optimize the two factors separately.
        separate = Q(Sg[a]*Ib[b], Sb[a]*Ig[b])
        yield separate,(g,h,a,b),(Sg,Ib,Sb,Ig)


def edge_optimum(z, tol=RTOL):
    """Maximize (a.x)(b.x) / ((c.x)(d.x)) over a simplex.

    Fix (a.x)/(c.x) at its optimizer's value. Maximizing the second
    ratio on this slice requires at most two nonzero weights. Check
    copositivity of the candidate upper gap on every such edge.
    """
    n = len(z[0])
    assert len(z)==4 and all(len(v)==n and min(v)>0 for v in z)
    a,b,c,d = z
    pair = list(zip(*z))
    N = [x*y for x,y,_,_ in pair]
    D = [x*y for _,_,x,y in pair]
    k = optimum(N,D)
    best,pi = Q(N[k],D[k]),basis(k,n)

    def violation(ceiling):
        p,r = ceiling.as_integer_ratio()
        diag = [p*y-r*x for x,y in zip(N,D)]
        assert min(diag)>=0
        for i,j in combinations(range(n),2):
            m = p*(c[i]*d[j]+c[j]*d[i])-r*(a[i]*b[j]+a[j]*b[i])
            if m<0 and m*m>4*diag[i]*diag[j]:
                if diag[i]:
                    x,y = -m,2*diag[i]
                elif diag[j]:
                    x,y = 2*diag[j],-m
                else:
                    x=y=1
                u,v,w,t = (h[i]*x+h[j]*y for h in z)
                score = Q(u*v,w*t)
                assert score>ceiling
                return score,tuple(Q(x if k==i else y if k==j else 0,x+y) for k in range(n))
        return None

    witness = violation(best)
    if witness is None:
        return best,best,pi
    best,pi = witness
    i,j = optimum(a,c),optimum(b,d)
    upper = Q(a[i]*b[j],c[i]*d[j])
    left = best
    for _ in range(128):
        if upper<=(1+tol)*best:
            return best,upper,pi
        mid = (left+upper)/2
        candidate = violation(mid)
        if candidate is None:
            upper = mid
        else:
            left = mid
            if candidate[0]>best:
                best,pi = candidate
    raise ArithmeticError('unresolved edge')


def tied_untied(values,gain,avoid,L,q):
    """Optimize with shared flexible lags, then with all lags shared."""
    parts = list(prefix_cells(values,gain,avoid,L,q))
    free,path,_ = max(parts)
    fixed,outer,sol = Q(0),Q(0),None
    for free_here,(g,h,a,b),z in sorted(parts,reverse=True):
        if free_here<=fixed:
            break
        if a==b or q==1:
            value = cap = free_here
            pi = basis(a,L+1)
        else:
            value,cap,pi = edge_optimum(z)
            assert value<=free_here
            cap = min(free_here,cap)
        if value>fixed:
            fixed,sol = value,(g,h,serialize(pi))
        outer = max(outer,cap)
    assert 0<fixed<=outer<=(1+RTOL)*fixed and outer<=free
    return free,path,fixed,outer,sol


def shared_results(data,dest):
    results,paths,omissions = [],[],[]
    for wt,spec,L in product(WEIGHTS,WINDOWS,(3,6)):
        label,b,e = window(spec)
        if b.stop>e.start-L:
            assert label=='pre' and L==6
            continue
        settings = dict(weight=wt,window=label,max_lag=L)
        nested = None
        for q in VARY:
            sides = []
            for inverse in (True,False):
                gain,avoid = (b,e) if inverse else (e,b)
                part = {}
                for k in MARKETS:
                    v = list(zip(*(index_amounts(data,k,t,wt) for t in (S,I))))
                    free,path,fixed,outer,sol = tied_untied(v,gain,avoid,L,q)
                    assert q<1 or fixed==free
                    part[k] = free,fixed,outer
                    paths.append(dict(**settings,q=float(q),direction='min' if inverse else 'max',
                         country=k,free_policy=serialize(path),tied_cut=serialize(sol[:2]),
                         tied_stationary=sol[2],free_product=free,tied_product=fixed,upper=outer))
                def compose(keys):
                    ops = [prod(part[k][j] for k in keys) for j in range(3)]
                    return [1/v for v in ops] if inverse else ops
                sides.append(compose(MARKETS))
                if q==1:
                    for omit in MARKETS:
                        a,_,_ = compose([k for k in MARKETS if k!=omit])
                        omissions.append(dict(**settings,direction='min' if inverse else 'max',
                                              omit=omit,pct=change(a,5)))
            (f0,t0,o0),(f1,t1,o1) = sides
            assert f0<=o0<=t0<=t1<=o1<=f1
            if nested:
                assert t0<=nested[0]*(1+RTOL)**6 and nested[1]<=t1*(1+RTOL)**6
            nested = t0,t1
            if (o0<=1<=o1)!=(t0<=1<=t1):
                raise ArithmeticError('indeterminate common sign')
            results.append(dict(**settings,q=float(q),free_min=change(f0,6),free_max=change(f1,6),
                       tied_min=change(t0,6),tied_max=change(t1,6),tied_outer_min=change(o0,6),
                       tied_outer_max=change(o1,6),free_zero=int(f0<=1<=f1),tied_zero=int(t0<=1<=t1)))
    output(dest/'common.csv',results)
    output(dest/'omit.csv',omissions)
    for name in WEIGHTS:
        output(dest/(name+'_choices.csv'),[r for r in paths if r['weight']==name])


def any_fraction(values,gain,avoid,L):
    """Post-plan robustness. Maximize over a market-specific q in [0,1].

    Mixed stationary laws are unnecessary given q, cuts and the choice
    to free stationary delays. After fixing two cuts and two lags, use
    the two-point edge solver with weights (1-q,q) on the two regimes.
    At q tending to 1 a common zero in a window cancels.
    """
    assert gain.start-L>=avoid.stop or avoid.start-L>=gain.stop
    end,ec = exposures(values,gain,L,True)
    start,sc = exposures(values,avoid,L,False)
    best,outer,solution = Q(0),Q(0),None
    def terms(fixed,options):
        s,i = fixed
        # A window with empty flexible mass retains its stationary ratio
        # for q<1. The limit may be unattainable at q=1 itself.
        return [(k,(s,x or s),(i,y or i),max(Q(s,i),Q(x,y) if y else 0))
                for k,(x,y) in enumerate(options)]
    for a,b in product(range(L+1),repeat=2):
        en = terms((end[a][0],end[b][1]),ec)
        st = terms((start[b][1],start[a][0]),[(y,x) for x,y in sc])
        for (g,sg,ig,hi),(h,ib,sb,hj) in product(en,st):
            if hi*hj<=best:
                continue
            value,ceiling,pi = edge_optimum((sg,ib,sb,ig))
            outer = max(outer,ceiling)
            if value>best:
                best = value
                limit = pi[1]==1 and (not ec[g][0] or not sc[h][0])
                solution = (g,h,a,b,pi[1],int(limit))
    assert best<=outer<=(1+RTOL)*best
    return best,outer,solution


def envelope_results(data,dest):
    out = []
    for wt,spec,L in product(WEIGHTS,WINDOWS,(3,6)):
        label,b,e = window(spec)
        if label=='pre' and L==6:
            continue
        for k in MARKETS:
            v = list(zip(*(index_amounts(data,k,t,wt) for t in (S,I))))
            a,u,sol = any_fraction(v,e,b,L)
            g,h,x,y,q,limit = sol
            out.append(dict(weight=wt,window=label,max_lag=L,market=k,lower=a,upper=u,
                            end_cut=g,base_cut=h,lag_s=x,lag_i=y,q=q,limit_only_for_this_policy=limit))
    output(dest/'any_share.csv',out)


def run(dest):
    data = read_signal()
    monthly_results(data,dest)
    shared_results(data,dest)
    envelope_results(data,dest)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=HERE/'bridge')
    run(p.parse_args().out)
