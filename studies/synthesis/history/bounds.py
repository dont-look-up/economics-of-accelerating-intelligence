"""Sharp lower bound on the number of rises with bounded, reused reports."""
from collections import defaultdict
from fractions import Fraction as Q
from durations import emit,number
RATES=(0,5,10,20,30,50)

def solve(bounds):
    """Return primal witness and disjoint forced-rise intervals on an ordered chain."""
    assert all(l<=u for l,u in bounds)
    if not bounds: return [],[]
    witness=[]
    dual=[]
    start=0
    i=0
    for j in range(1,len(bounds)+1):
        if j==len(bounds) or bounds[i][1]<bounds[j][0]:
            # For the maximal feasible run, take suffix maxima of its lower endpoints.
            block=[]
            for (l,_) in reversed(bounds[start:j]):
                block.append(max(l,block[-1]) if block else l)
            witness.extend(reversed(block))
            if j<len(bounds):
                dual.append((i,j))
                i=start=j
        elif bounds[j][1]<bounds[i][1]:
            i=j
    assert len(witness)==len(bounds)
    assert all(l<=x<=u for x,(l,u) in zip(witness,bounds))
    assert all(bounds[i][1]<bounds[j][0] for i,j in dual)
    assert all(a[1]<=b[0] for a,b in zip(dual,dual[1:]))
    assert sum(a<b for a,b in zip(witness,witness[1:]))==len(dual)
    return witness,dual

def chains(points,lag):
    assert lag>0
    for t in sorted(points):
        if t-lag in points or t+lag not in points:
            continue
        segment=[]
        while t in points:
            segment.append(t)
            t+=lag
        yield segment

def calculate(points,lag,rate):
    k=Q(100+rate,100-rate)
    total=observed=separate=joint=components=0
    edges=set()
    for times in chains(points,lag):
        components+=1
        v=[points[t] for t in times]
        boxes=[(x/k,x*k) for x in v]
        _,dual=solve(boxes)
        observed+=sum(a<b for a,b in zip(v,v[1:]))
        separate+=sum(a[1]<b[0] for a,b in zip(boxes,boxes[1:]))
        joint+=len(dual)
        total+=len(v)-1
        edges.update(times[:-1])
        if len(v)==3:
            forced=sum(a[1]<b[0] for a,b in zip(boxes,boxes[1:]))
            assert len(dual)==max(forced,int(boxes[0][1]<boxes[2][0]))
    assert edges=={y for y in points if y+lag in points} and total==len(edges)
    assert 0<=separate<=joint<=observed<=total
    assert rate!=0 or joint==observed
    return components,total,observed,separate,joint

def run(panel,hs,flags,dest):
    full=set(range(1991,2002))
    fixed={1991,1996,2001}
    def pool(dates):
        return [c for c in panel.countries if all(dates<=set(hs[u,c]) for u in ('resident','worker'))]
    stats=[]; country=[]; members=[]
    for label,units,codes,lags,dates in [
        ('balanced',('resident','worker'),pool(full),(1,2,5),full),
        ('fixed',('resident','worker'),pool(fixed),(5,),fixed),
        ('open',('resident',),panel.countries,(1,2,5),set(range(1980,2003))),
        ('open_clean',('resident',),panel.countries,(1,2,5),set(range(1980,2003)))]:
        for u in units:
            for lag in lags:
                series={c:{t:a/b for t,(a,b) in hs[u,c].items() if t in dates and (label!='open_clean' or t not in flags[c])}
                        for c in codes}
                series={c:h for c,h in series.items() if any(t+lag in h for t in h)}
                assert series
                members.append(dict(sample=label,unit=u,lag=lag,**panel.reach(series),members=' '.join(sorted(series))))
                prior={}
                for rate in RATES:
                    out=[]
                    for c,points in sorted(series.items()):
                        nchain,n,obs,sep,joint=calculate(points,lag,rate)
                        assert n and joint<=prior.get(c,n)
                        prior[c]=joint
                        out.append(dict(sample=label,unit=u,lag=lag,rate=rate,code=c,chains=nchain,edges=n,
                                  observed=obs,separate=sep,joint=joint,gain=joint-sep))
                    def total(key):
                        return sum(r[key] for r in out)
                    country.extend(out)
                    stats.append(dict(sample=label,unit=u,lag=lag,rate=rate,economies=len(series),
                          chains=total('chains'),edges=total('edges'),observed=total('observed'),
                          separate=total('separate'),joint=total('joint'),gain=total('gain'),
                          joint_share=number(Q(total('joint'),total('edges'))),
                          economies_gain=sum(r['gain']>0 for r in out),
                          economies_forced=sum(r['joint']>0 for r in out)))
    emit(dest,'joint',stats)
    emit(dest,'chains',country)
    emit(dest,'chain_members',members)
