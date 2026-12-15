"""Full parameter sweep. Work in ordinary powers until the Descartes test."""
from math import comb
from pathlib import Path
import sys
from history import (D,ZERO,ONE,EPS,check,date_name,delta,flows,history_rows,out,sign,waits)


def polynomials(origin,edge,n):
    # Unattached waiting continuation on an arbitrary signed half theta=direction*t.
    # Use ordinary polynomial products by an affine transition row.
    u=[(ONE,)]*(len(origin)+1)
    v=u
    for j in range(1,n):
        new_u=[]
        new_v=[]
        initial=[]
        for i in range(len(u)-1):
            def times(action):
                left,right=origin[i][action],edge[i][action]
                x,z=left[2],left[4]
                a,b=right[2]-x,right[4]-z
                coef=[ONE]+[ZERO]*j
                for k,(s,t) in enumerate(zip(u[i+1],v[i+1])):
                    coef[k]+=x*s+z*t
                    coef[k+1]+=a*s+b*t
                return tuple(coef)
            if j==n-1:
                initial.append(times(1))
            else:
                new_u.append(times(2))
                new_v.append(times(4))
        u,v=new_u,new_v
    # Sum all powers with the entry weights.
    return list(zip(*(delta(column) for column in zip(*initial))))


def at(power,t):
    value=ZERO
    for c in reversed(power):
        value=c+t*value
    return value


def bernstein(power):
    d=len(power)-1
    # Coefficient of z^k in (1+z)^d P(z/(1+z)), scaled by binom(d,k).
    return [sum(power[i]*comb(d-i,k-i) for i in range(k+1))/comb(d,k) for k in range(d+1)]


def roots(power,left=ZERO,right=ONE,coeff=None,depth=0):
    if coeff is None:
        coeff=bernstein(power)
    assert depth<=35
    signs=[1 if c>0 else -1 for c in coeff if abs(c)>EPS]
    assert signs
    flips=sum(s*t<0 for s,t in zip(signs,signs[1:]))
    if flips==0:
        return []
    if flips==1:
        assert abs(at(power,left))>EPS and abs(at(power,right))>EPS
        assert at(power,left)*at(power,right)<0
        for _ in range(35-depth):
            pivot=(left+right)/2
            if at(power,pivot)*signs[0]>0:
                left=pivot
            else:
                right=pivot
        return [(left,right)]
    a,b=[coeff[0]],[coeff[-1]]
    while len(coeff)>1:
        coeff=[(x+y)/2 for x,y in zip(coeff,coeff[1:])]
        a.append(coeff[0])
        b.append(coeff[-1])
    pivot=(left+right)/2
    assert abs(at(power,pivot))>EPS
    return (roots(power,left,pivot,a,depth+1)+roots(power,pivot,right,b[::-1],depth+1))


def sweep(powers,tol):
    events=[]
    for i,x in enumerate(powers):
        s=sign(x[0])
        assert s
        # A reversal means s times the current difference is strictly below -tol.
        poly=[s*v for v in x]
        poly[0]+=tol
        if abs(sum(poly))<EPS:
            # Remove an endpoint factor (1-t), retaining every open-interval sign.
            assert tol==ZERO
            while abs(sum(poly))<EPS:
                prefix=[]
                u=ZERO
                for z in poly[:-1]:
                    u+=z
                    prefix.append(u)
                poly=prefix
                assert poly
        events.extend((lo,hi,i) for lo,hi in roots(poly))
    events.sort()
    # At depth 35, neighboring release dates can have indistinguishable
    # threshold brackets. Verify all overlapping events have one direction.
    groups=[]
    for lo,hi,i in events:
        if groups and groups[-1][1]>=lo:
            groups[-1][1]=max(groups[-1][1],hi)
            groups[-1][2].append(i)
        else:
            groups.append([lo,hi,[i]])
    live=set()
    all_reversals=set()
    best=0
    interval=None
    for j,(lo,hi,keys) in enumerate(groups):
        block=set(keys)
        assert len(block)==len(keys) and (block<=live or block.isdisjoint(live))
        live.symmetric_difference_update(block)
        all_reversals|=live
        if len(live)>best:
            best=len(live)
            interval=(hi,groups[j+1][0] if j+1<len(groups) else ONE)
    if interval:
        mid=sum(interval)/2
        check_count=sum(sign(x[0])*at(x,mid)<-tol for x in powers)
        assert check_count==best
    return all_reversals,best,interval,events,sum(len(keys)>1 for lo,hi,keys in groups)


def run(root):
    check(root)
    counts,p=flows(root)
    base,_=history_rows(counts,p,ZERO)
    a=delta(waits(base,60))
    combined=set()
    at_end=set()
    for d in (-1,1):
        edge,_=history_rows(counts,p,D(d))
        powers=polynomials(base,edge,60)
        for u in (ZERO,D('.25'),D('.5'),D('.75'),ONE):
            rows,_=history_rows(counts,p,d*u)
            direct=delta(waits(rows,60))
            assert len(direct)==len(powers)
            assert max(abs(at(x,u)-v) for x,v in zip(powers,direct))<EPS
        contacts=[i for i,y in enumerate(direct) if not sign(y)]
        assert all(all(edge[j][1][0]==1 for j in range(i,i+60)) for i in contacts)
        ends={i for i,y in enumerate(direct) if sign(y)*sign(a[i])<0}
        at_end|=ends
        out('boundary',d,len(contacts),len(ends))
        if contacts:
            out('all 60 immediately reemployed',date_name(min(contacts)),date_name(max(contacts)))
        out('reversals at absolute parameter 0.98',d,sum(sign(a[i])*sign(at(x,D('.98')))<0 for i,x in enumerate(powers)))
        for tol in (ZERO,D('1e-9')):
            union,maximum,where,events,combined_groups=sweep(powers,tol)
            assert ends<=union
            out('sweep',d,tol,'events',len(events),'union',len(union),'simultaneous',maximum,
                'overlapping groups',combined_groups,'first open maximizing interval in absolute parameter',*where)
            if tol:
                combined|=union
                out('extra on this half',d,*(date_name(i) for i in sorted(union-ends)))
                for lo,hi,i in events:
                    out('threshold event',d,date_name(i),lo,hi)
    out('both halves',len(combined),'endpoints',len(at_end),'additional',len(combined-at_end))
    out('extra starts',*(date_name(i) for i in sorted(combined-at_end)))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    run(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent)
