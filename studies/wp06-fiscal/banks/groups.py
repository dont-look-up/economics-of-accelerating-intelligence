"""Post-run two-group challenge. Independent stocks and cash postings by group."""
from collections import deque
from dataclasses import replace
from itertools import product
from math import expm1,fsum
from core import check, same, TOL
from ledger import BASE,FRAGILE,ramp,run_path


def half(pair):
    return (pair[0]+pair[1])*.5


def group_path(h,width,delta,v,rule,s=4):
    h.verify()
    check(h.policy=="fixed" and h.wealth==0 and h.elasticity==1 and h.initial==0
          and h.rent_ratio==1 and not (h.recap or h.gate or h.quadratic))
    b=h.b
    k=h.k
    d=1/(s*12)
    i=h.i0
    f=h.foreign
    c=h.r0-i*(1-k)-h.m
    rent=h.r0*b
    base=1-rent
    O=1/h.alpha-base
    start=(60-width)//2
    n=[1.,1.]
    savings=[0.,0.]
    K=k*b
    home=(1-f)*(h.G+b-K)
    abroad=f*(h.G+b-K)
    deficit=z=peak=0.
    Wprev=deque([[1.,1.]]*s,maxlen=s)
    Tprev=deque([[0.,0.]]*s,maxlen=s)
    sales=deque([0.]*(12*s),maxlen=12*s)
    error=0.
    loss=[0.,0.]
    gwrite=[0.,0.]
    transfers=[0.,0.]
    status="ok"
    for time in range(120*s):
        x,lag,z=ramp(time,width,start,s,h.speed,z)
        p=1-h.price*x
        wshare=h.alpha-h.transient*lag-h.permanent*x
        w0,T0=Wprev[0],Tprev[0]
        distress=max(0.,1-half(w0))
        T=min(h.transfer*distress,max(0.,h.cap-deficit)/d)
        needs=[max(0.,1-w) for w in w0]
        tg=[T,T] if rule=="uniform" or T==0 else [T*y/half(needs) for y in needs]
        deficit+=d*T
        P=h.P0*max(.25,1-h.vx*x-h.vw*distress-h.vq*fsum(sales))
        prices=[P*(1+v),P*(1-v)]
        L=b*half(n)
        ratio=k-K/L
        r=max(0.,min(.14,h.r0+h.rho*max(0.,ratio)))
        dw=half(savings)
        D=home+abroad+dw
        hh=[]
        charges=[]
        proceeds=[]
        acquired=[]
        housing=[]
        for j in range(2):
            strain=max(0.,p*h.minimum+b*r-w0[j]-T0[j])
            leaves=-n[j]*expm1(-d*h.mu*strain)
            n[j]-=leaves
            hh.append(leaves)
            F=h.bid*prices[j]
            charges.append(max(0.,b-F)*leaves)
            proceeds.append(max(0.,F-b)*leaves)
            acquired.append(F*leaves)
            housing.append(n[j]*r*b+(1-n[j])*rent)
            gwrite[j]+=charges[j]/b
            transfers[j]+=tg[j]*d
        I_H=(1-f)*h.invest*x
        I_F=f*h.home_share*h.invest*x
        X=(O+I_H+I_F+T+i*dw-half(housing))/(1-wshare)
        W=X*wshare
        wages=[W*(1-delta*x),W*(1+delta*x)]
        cons=[wages[j]+tg[j]+i*savings[j]-housing[j] for j in range(2)]
        for j in range(2):
            loss[j]+=d*(base-cons[j]/p)
            savings[j]+=proceeds[j]
        L1=b*half(n)
        pre=K+d*(r*L1+i*h.G-i*D-c*L)-half(charges)
        dividend=max(0.,pre-k*L1)
        K1=pre-dividend
        peak=max(peak,(k*L1-K1)/b)
        # Gross transfers and taxes leave an owner public coupon of -iG.
        remittance=d*(X-W+rent*(1-half(n))+c*L-i*h.G-O-T)+dividend-half(acquired)
        home+=d*(i*home-I_H)+(1-f)*remittance
        abroad+=d*(i*abroad-I_F)+f*remittance
        claims=half([savings[j]+n[j]*(prices[j]-b) for j in range(2)])
        allocated=half([prices[j]*(1-n[j]) for j in range(2)])
        error=max(error,abs(half(tg)-T),abs(half(wages)-W),
                  abs(half(cons)+O+I_H+I_F-X),
                  abs(half(acquired)-b*half(hh)+half(charges)-half(proceeds)),
                  abs(half(savings)+home+abroad+K1-L1-h.G),
                  abs(claims+allocated+K1+home+abroad-h.G-P))
        check(error<=TOL)
        K=K1
        sales.append(half(hh))
        Tprev.append(tg)
        Wprev.append(wages)
        if min(cons+wages)<0:
            status="goods"
            break
        if K<=0:
            status="capital"
            break
        if min(home,abroad)<-TOL:
            status="deposits"
            break
        if half(n)<1e-12:
            status="book"
            break
    same(half(transfers),deficit)
    result=dict(status=status,observed=(time+1)/s,end_n=half(n),end_J=deficit,
                peak_gap=peak,loss=half(loss),writeoff=half(gwrite),end_K=K,
                n1=n[0],n2=n[1],loss1=loss[0],loss2=loss[1],principal1=gwrite[0],
                principal2=gwrite[1],T1=transfers[0],T2=transfers[1],error=error)
    if v==delta==0.:
        benchmark=run_path(h,width,start,120,s)[0]
        check(benchmark["status"]==status)
        for name in ("observed","end_n","end_J","peak_gap","loss","writeoff","end_K"):
            same(benchmark[name],result[name])
    return result


def run(out):
    for case,h in (("reference",BASE),("fragile",FRAGILE)):
        for contract,d,v,rule in product(("reset","locked"),(0.,.025,.05,.10),(-.2,0.,.2),
                                          ("uniform","targeted")):
            z=h if contract=="reset" else replace(h,beta=0.,rho=0.)
            key=dict(case=case,contract=contract,wage=d,property=v,rule=rule)
            a,b=[group_path(z,length,d,v,rule) for length in (12,60)]
            for style,p in (("fast",a),("slow",b)):
                out["groups"].append(dict(**key,style=style,**p))
            pair=dict(**key,fast=a["status"],slow=b["status"])
            if a["status"]==b["status"]=="ok":
                pair.update({k:a[k]-b[k] for k in ("end_n","end_J","peak_gap","loss",
                              "writeoff","loss1","loss2","n1","n2","principal1","principal2")})
            out["groups_diff"].append(pair)

