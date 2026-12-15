"""Single mark and settlement, separate from the long closed-book paths."""
from fractions import Fraction as Q
from itertools import product
from math import expm1
from core import check,clip,load,same
from ledger import BASE


def loan(p,u,v,eps,rho):
    h=BASE
    d=1/48
    i,b,k,f,G=h.i0,h.b,h.k,h.foreign,h.G
    c=h.r0-i*(1-k)-h.m
    D0=G+b*(1-k)
    H=(1-f)*D0
    foreign=f*D0
    check(v*b<=foreign)
    L=b*(1+u*eps)
    F0=foreign+v*b*eps
    D=H+F0
    exact=Q(str(k))+(Q(str(u))-Q(str(v)))*Q(str(eps))
    K=b*float(exact)
    same(G+L,K+D)
    same(K, k*b+(u-v)*b*eps)
    g=k-K/L
    same(g,(k*u*eps+(v-u)*eps)/(1+u*eps))
    borrower=-b*u*eps
    home=(1-f)*(K-k*b)
    abroad=F0-foreign+f*(K-k*b)
    same(borrower+home+abroad,0.)
    info=dict(P=p,fx_loan=u,fx_funding=v,epsilon=eps,rho=rho,principal=L,
          deposits=D,equity=K,ratio=K/L,mark_worker=borrower,mark_home=home,mark_foreign=abroad)
    if exact<=0:
        return dict(**info,status="mark")
    r=clip(h.r0+rho*max(g,0),0,.14)
    strain=max(0.,h.minimum+r*L-1)
    q=-expm1(-d*h.mu*strain)
    sale=h.bid*p
    charge=q*max(L-sale,0.)
    rent=h.r0*b*q
    L1=(1-q)*L
    service=r*L1
    O=1/h.alpha-1+h.r0*b
    X=(O-service-rent)/(1-h.alpha)
    W=h.alpha*X
    C=W-service-rent
    Kstar=K+d*(service+i*G-i*D-c*L)-charge
    div=max(0.,Kstar-k*L1)
    K1=Kstar-div
    owner=d*(X-W+rent+c*L-i*G-O)+div-sale*q
    DH=H*(1+i*d)+(1-f)*owner
    DF=F0*(1+i*d)+f*owner
    DW=q*max(0.,sale-L)
    same(DH+DF+DW+K1,G+L1)
    check(min(DH,DF,C,W)>0 and q<1)
    return dict(**info,status="ok" if K1>0 else "capital",coupon=r,
            due=r*L,strain=strain,exit=q,charge=charge,dividend=div,
            end_equity=K1,worker=C,ratio1=K1/L1)


def run(out):
    for case in product((1.875,1.50),(0.,.5),(0.,.5),(0.,.1,.2,.4),(0.,.5)):
        out["currency"].append(loan(*case))
    r,=load("hungary")
    old,new,drop,pct,level=[Q(r[k]) for k in list(r)[1:]]
    same(old-new,drop)
    for dc,db,ds in [(0,)*3]+list(product((-1,1),repeat=3)):
        a=new+dc*Q(1,20)
        delta=drop+db*Q(1,20)
        z=(pct+ds*Q(1,2))/100
        b=a+delta
        check(abs(b-old)<Q(1,2))
        out["hungary"].append(dict(principal_before=b,principal_after=a,
                drop=delta/b,payment_drop=z,residual=z-delta/b,
                intensity_change=(1-z)*b/a-1,
                implied_initial_HUF=level/z if not dc else ""))

