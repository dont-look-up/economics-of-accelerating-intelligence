"""Second implementation, based on the public dynamic design alone.

Independent ordering of computations. Bank assets determine equity through
the signed gap formula. A second check books each cash flow explicitly.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from math import exp, expm1, fsum, isfinite

TOL = 1e-10
CORNER_KEYS = ("P", "mu", "transfer", "rho", "investment", "pi", "speed", "policy", "margin")
CORNER_VALUES = ((1.50,1.875),(1,6),(0,.45),(0,.5),(0,.04),(0,.08),(.25,1),
                 ("fixed","ease"),(0,.012))


@dataclass(frozen=True)
class Parameters:
    b: float = 1.5
    G: float = 1.5
    k: float = .1
    coupon: float = .06
    rate: float = .025
    margin: float = .006
    beta: float = 1
    rho: float = .5
    M: float = .88
    mu: float = 4
    alpha: float = .625
    shock: float = .035
    shift: float = .006
    speed: float = .5
    P: float = 1.875
    eta: float = .90
    vx: float = .08
    vw: float = .90
    vq: float = .35
    pi: float = .04
    epsilon: float = 1
    wealth: float = 0
    investment: float = .015
    foreign: float = .3
    local_foreign: float = .25
    transfer: float = .25
    limit: float = .16
    rent_scale: float = 1
    policy: str = "fixed"
    smooth: bool = False
    gated: bool = False
    recap: bool = False


REF = Parameters()
FRAGILE = replace(REF, P=1.5,vw=1,vq=.40,shock=.040,shift=.008,pi=.025,investment=.010)
CASES = dict(reference=REF, fragile=FRAGILE,
             favorable=replace(REF,pi=.10,investment=.055),
             no_offset=replace(REF,pi=0,investment=0))


def profile(step, s, start, duration, speed, z):
    """Return average pressure, average adjustment gap, closing gap."""
    if not duration:
        return 0.,0.,0.
    begin, steps = start*s, duration*s
    xavg = min(1.,max(0.,(step-begin+.5)/steps))
    target = (12/duration)/speed if begin <= step < begin+steps else 0.
    a = speed/(12*s)
    mix = -expm1(-a)
    return xavg,target+(z-target)*mix/a,z+(target-z)*mix


def local(p, s, n, g, old_wage_loss):
    """Exact local restriction. Underwater, fixed outside price and no transfer."""
    assert p.P*p.eta < p.b and p.policy=="fixed" and p.margin >= 0
    d = 1/(12*s)
    r = min(.14,p.coupon+p.rho*max(0.,g))
    strain = max(0.,p.b*(r-p.coupon)+old_wage_loss)
    hazard = p.mu*(strain*strain/.05 if p.smooth else strain)
    q = -expm1(-hazard*d)
    new_n = n*(1-q)
    wage_loss = new_n*p.b*(r-p.coupon)*p.alpha/(1-p.alpha)
    h = (1+d*p.rate)*g-d*(p.margin+r-p.coupon)+q*(1-p.P*p.eta/p.b-p.k+d*r)
    return new_n,max(0.,h)/(1-q),wage_loss


def coefficients(p, s, n):
    d = 1/(12*s)
    h = max(0.,1-p.P*p.eta/p.b)-p.k+d*p.coupon
    phi = 0 if p.smooth else d*p.mu*p.rho*h*p.b
    A = 1+d*(p.rate-p.rho)+phi
    B = phi*p.alpha*n/(1-p.alpha)
    return A,B,h


def perron(A,B,s):
    if A<0 or B<0:
        raise ValueError("Requires nonnegative delayed coefficients")
    if B == 0:
        return A
    lo,hi = 0.,max(1.,A+B)+1
    for _ in range(80):
        mid=(lo+hi)/2
        if mid**s*(mid-A) > B:
            hi=mid
        else:
            lo=mid
    return (lo+hi)/2


def benchmark(price=1.20, **mods):
    p = replace(REF, P=price, vx=0,vw=0,vq=0,margin=0,transfer=0,
                M=1-REF.coupon*REF.b)
    return replace(p, **mods)


def critical_price(p,s,n):
    h = (p.rho-p.rate)/(p.mu*p.b*p.rho*(1+p.alpha*n/(1-p.alpha)))
    return (1-p.k+p.coupon/(12*s)-h)*p.b/p.eta


def simulate(p=REF,s=4,duration=12,start=24,months=120,n0=1.,g0=0.,snapshots=None):
    """Consolidated flow calculations, returning last valid plus failure date."""
    d = 1/(12*s)
    b,cap,G,f = p.b,p.k,p.G,p.foreign
    a = 1-f
    service = p.coupon-p.rate*(1-cap)-p.margin
    rent = p.rent_scale*p.coupon*b
    standard = 1-p.coupon*b
    owners = 1/p.alpha-standard
    n,g,J,w = n0,g0,0.,0.
    K = (cap-g)*b*n
    d0 = G+b*n-K
    H,F = a*d0,f*d0
    vh=vf=z=0.
    old_P, old_p = p.P, 1.
    wealth = old_P
    wage_gap = [0.]*s
    transfers = [0.]*s
    exits = [0.]*(12*s)
    # Cumulative loss uses positive sign for less worker consumption.
    loss = disc = actual_loss = coupons = wage = owner_real = price_area = 0.
    cx = cz = transfer_max = purchases = recaps = distributions = 0.
    short_max, k_min = max(0.,g*n),cap-g
    coupon_max, P_min = 0.,p.P
    balances = [0.]*9
    reason, attempted, completed = "ok", 0., 0.
    stopped_K, stopped_n = "", ""
    gap_max = g
    for t in range(months*s):
        x,gap,z_new=profile(t,s,start,duration,p.speed,z)
        i = p.rate
        lag = max(0.,wage_gap[t%s])
        if p.policy=="ease":
            i=max(0.,i-.20*lag)
        elif p.policy=="tight":
            i+=.02*x
        elif p.policy!="fixed":
            raise ValueError(p.policy)
        r=max(0.,min(.14,p.coupon+p.beta*(i-p.rate)+p.rho*max(g,0.)))
        T=min(p.transfer*lag,max(0.,p.limit-J)/d)
        P=p.P*max(.25,1-p.vx*x-p.vw*lag-p.vq*fsum(exits))
        idx=1-p.pi*x
        sale=p.eta*P
        excess=max(0.,sale-b)
        haircut=max(0.,b-sale)
        e=max(0.,fsum((idx*p.M,b*r,-1.,wage_gap[t%s],-transfers[t%s])))
        hazard=p.mu*(e*e/.05 if p.smooth else e)
        if p.gated and sale>=b:
            hazard=0.
        q=-expm1(-d*hazard)
        leaving=n*q
        left=n-leaving
        L,L1=b*n,b*left
        mh=r*L1
        rents=rent*(1-left)
        outlay=owners*idx**(1-p.epsilon)*(1-p.wealth*max(0.,1-P/p.P))
        ih,ix=a*p.investment*x,f*p.local_foreign*p.investment*x
        alpha=p.alpha-p.shock*gap-p.shift*x
        X=fsum((outlay,ih,ix,T,i*w,-mh,-rents))/(1-alpha)
        W=alpha*X
        C=X-outlay-ih-ix
        profit=X-W
        via_worker=fsum((W,T,i*w,-mh,-rents))
        # Unconstrained end shortfall per opening principal.
        raw=fsum(((1+d*i)*g,-d*(p.margin+(r-p.coupon)-(i-p.rate)*(1-cap)),
                  q*(haircut/b-cap+d*r)))
        payout=L*max(0.,-raw)
        sub=L*max(0.,raw) if p.recap else 0.
        net_gap=max(0.,raw)*L-sub
        K1=cap*L1-net_gap
        g1=net_gap/L1 if L1>0 else float("inf")
        deposits=w+H+F
        equity=K+d*(mh+i*(G-deposits)-service*L)-leaving*haircut
        J1=J+d*T
        w1=w+leaving*excess
        # Owner production receipts plus interest on deposits. Debt coupons
        # and taxes cancel except for the G held by the bank.
        delta=d*(profit+rents+service*L-i*G-outlay)+payout-sub-sale*leaving-d*T
        H1=(1+i*d)*H+a*delta-d*ih
        F1=(1+i*d)*F+f*delta-d*ix
        vh1=(1-.1*d)*vh+d*ih/idx
        vf1=(1-.1*d)*vf+d*ix/idx
        worker=w1-L1
        home=H1+a*(K1+J1)
        abroad=F1+f*(K1+J1)
        official=-G-J1
        current=fsum((worker+P*left,home+a*(1-left)*P+idx*vh1,
                      abroad+f*(1-left)*P+idx*vf1,official))
        mark=wealth+(P-old_P)+(idx-old_p)*(vh+vf)+d*(ih+ix-.1*idx*(vh+vf))
        excess_foreign=a*F-f*H
        difference=a*F1-f*H1
        external=abroad-F-f*(K+J)
        xcost=d*(f*ih-a*ix+f*T+i*excess_foreign)-f*leaving*max(b,sale)
        checks=(C-via_worker, equity+sub-payout-K1,
                w1+H1+F1-(G+L1-K1), worker+home+abroad+official,
                current-P-idx*(vh1+vf1), current-mark,
                difference-(1+d*i)*excess_foreign-d*(f*ih-a*ix),
                external-xcost, sale*leaving-leaving*(min(b,sale)+excess))
        balances=[max(v,abs(c)) for v,c in zip(balances,checks)]
        assert max(balances)<TOL and all(isfinite(c) for c in checks), (t,checks)
        failures=[tag for tag,k in (("wage",W<0),("consumption",C<0),
                       ("price",P<0 or idx<0),("owner",min(H1,F1)<0),
                       ("equity",K1<=0),("book",left<1e-12)) if k]
        if failures:
            attempted=(t+1)/s
            stopped_K,stopped_n=K1,left
            reason="+".join(failures)
            break
        unit=standard-C/idx
        loss+=d*unit
        disc+=unit*exp(-.03*t*d)*(-expm1(-.03*d))/.03
        actual_loss+=leaving*haircut/b
        wage+=d*W
        coupons+=d*mh
        owner_real+=d*(outlay+ih+ix)/idx
        price_area+=d*idx
        cx+=d*x
        cz+=d*gap
        purchases+=leaving*sale
        recaps+=sub
        distributions+=payout
        short_max=max(short_max,net_gap/b)
        k_min=min(k_min,K1/L1)
        P_min=min(P_min,P)
        transfer_max=max(transfer_max,T)
        coupon_max=max(coupon_max,r)
        gap_max=max(gap_max,g1)
        wage_gap[t%s]=1-W
        transfers[t%s]=T
        exits[t%(12*s)]=leaving
        n,g,J,w,K,H,F,vh,vf=left,g1,J1,w1,K1,H1,F1,vh1,vf1
        old_P,old_p,wealth,z=P,idx,current,z_new
        completed=(t+1)/s
        if snapshots is not None and (t+1)%s==0:
            snapshots.append(dict(month=int(completed),loss=loss,shortfall=net_gap/b,
                             surviving=n,principal=actual_loss,gap=g,wage=W,transfer=T,
                             coupon=r,J=J,price=P,capital=K,domestic=H,foreign=F,
                             worker_claims=w,real_stock=vh+vf))
    return dict(status=reason,attempted=attempted,completed=completed,
        loss=loss,peak=short_max,surviving=n,principal=actual_loss,
        disc_loss=disc,shortfall=g*n,lowest_capital_ratio=k_min,peak_gap=gap_max,
        debt=J,wages=wage,coupons=coupons,owner_real=owner_real,
        minimum_house_price=P_min,peak_rate=coupon_max,peak_transfer=transfer_max,
        sale_value=purchases,distributions=distributions,subscriptions=recaps,
        pressure_area=cx,adjustment_area=cz,price_area=price_area,
        worker_deposits=w,home_deposits=H,foreign_deposits=F,end_equity=K,
        durable=vh+vf,wealth=wealth,attempted_equity=stopped_K,attempted_book=stopped_n,
        max_identity=max(balances))
