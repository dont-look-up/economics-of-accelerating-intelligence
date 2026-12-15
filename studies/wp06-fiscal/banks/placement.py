"""Piecewise exact envelope logic up to stated floating-point tolerances."""
from itertools import product
from core import same,check,TOL


def affine(F,B,Y):
    return [((Y*x["new"]+y["sale"])/(2*Y),
             (Y*min(x["new"],x["redeem"])+y["matched"])/(2*Y))
            for x,y in zip(F,B)]


def value(rows,r):
    return max(a-b*r for a,b in rows)


def envelope(rows):
    # For a given quarter, solve a - b x >= c - d x over all other quarters.
    points={0.,1.}
    for a,b in rows:
        l,u=0.,1.
        for h,k in rows:
            slope=k-b
            if abs(slope)<1.e-13:
                if h>a+1.e-13:
                    l,u=1.,0.
                    break
            elif slope>0:
                l=max(l,(h-a)/slope)
            else:
                u=min(u,(h-a)/slope)
            if l>u:
                break
        if u-l>1.e-13:
            points.add(l)
            points.add(u)
    return points


def peak(rows,r):
    v=value(rows,r)
    i=next(i for i,(a,b) in enumerate(rows) if abs((a-b*r)-v)<TOL)
    a,b=rows[i]
    return a,b,i


def compact(values):
    points=[]
    for t in sorted(values):
        if not points or t-points[-1]>1e-12:
            points.append(t)
    if points[-1]>1-1.e-12:
        points[-1]=1.
    return points


def gap(fast,slow,r):
    return value(fast,r)-value(slow,r)


def pieces(fast,slow):
    points=compact(envelope(fast)|envelope(slow))
    extra=set()
    for l,u in zip(points,points[1:]):
        left,right=(gap(fast,slow,x) for x in (l,u))
        if min(left,right)<-TOL and max(left,right)>TOL:
            t=l-left*(u-l)/(right-left)
            same(gap(fast,slow,t),0.)
            extra.add(t)
    pp=compact(set(points)|extra)
    segments=[]
    for l,u in zip(pp,pp[1:]):
        c=(l+u)/2
        a,b,i=peak(fast,c)
        d,e,j=peak(slow,c)
        vl=gap(fast,slow,l)
        vu=gap(fast,slow,u)
        for x in (l,c,u):
            same(gap(fast,slow,x),(a-d)-(b-e)*x,5*TOL)
        if vl> TOL or vu> TOL:
            sg=1
            check(min(vl,vu)>-2*TOL)
        elif vl< -TOL or vu< -TOL:
            sg=-1
            check(max(vl,vu)<2*TOL)
        else:
            sg=0
        segments.append(dict(lower=l,upper=u,sign=sg,fast=i,slow=j,intercept=a-d,
                  slope=e-b,excess_lower=vl,excess_upper=vu,
                  joint_ties_lower=int(abs(vl)<=TOL),joint_ties_upper=int(abs(vu)<=TOL)))
    return segments


def analyse(out,records):
    for key,fast in records.items():
        case,f,m,policy,timing,finance,eta,n=key
        if n!=4:
            continue
        rs,ok1=fast
        rt,ok2=records[(case,f,m,policy,"sync",finance,eta,20)]
        meta=dict(case=case,f=f,m=m,policy=policy,timing=timing,
                  finance=finance,eta=eta,both_cash=int(ok1 and ok2))
        seg=pieces(rs,rt)
        signs=[row["sign"] for row in seg if row["sign"]]
        flips=sum(a*b<0 for a,b in zip(signs,signs[1:]))
        out["switch_points"].append(dict(**meta,n_segments=len(seg),flips=flips,
            fast_higher=sum(p["upper"]-p["lower"] for p in seg if p["sign"]==1),
            fast_lower=sum(p["upper"]-p["lower"] for p in seg if p["sign"]==-1),
            tied=sum(p["upper"]-p["lower"] for p in seg if p["sign"]==0)))
        for row in seg:
            out["envelope"+str(m)].append(dict(**meta,**row))
    check(len(out["switch_points"])==384)

