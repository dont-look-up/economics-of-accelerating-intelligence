"""Exploratory transport checks. Source codes and units are in data/external.csv."""
from collections import defaultdict
from itertools import product
from math import expm1, log1p
from core import load, check, same, clip


def outside():
    data=defaultdict(dict)
    for row in load("external"):
        rec=data[row["code"]]
        k=row["quantity"]
        check(k not in rec)
        rec[k]=float(row["value"])
    return data


def severity(v,bid):
    """Uncovered principal per dollar. The bid is measured per unit of initial value."""
    check(0<=v and 0<bid)
    return 0. if v<=bid else 1.-bid/v


def split(I0,r0,I1,r1):
    e0,e1=100*I0/r0,100*I1/r1
    dr=(r1-r0)*(e0+e1)/200
    de=(e1-e0)*(r0+r1)/200
    same(I1-I0,de+dr)
    return (e0,e1,I1-I0,dr,de)


def british(d,out):
    # Each component is monotone in each rate conditional on the charge pair.
    # The other coordinates enter linearly at fixed rates.
    for kind in "MC":
        center=[d["GB"+y+kind][k] for y in ("22","25") for k in ("I","r")]
        cases=[split(*[x+h for x,h in zip(center,shift)])
               for shift in product((-.05,.05),repeat=4)]
        for name,values in (("nominal",split(*center)),("lower",map(min,zip(*cases))),
                            ("upper",map(max,zip(*cases)))):
            row=dict(book=kind,case=name)
            row.update(zip(("gross0","gross1","delta_charge","via_rate","via_exposure"),values))
            out["uk_exposure"].append(row)
    a=d["GB25"]
    start=1-a["shock"]/100
    step=a["shock_add"]/100
    c=step/start
    for rate,ratio in product((-.05,0.,.05),(-.2,0.,.2)):
        l1=(d["GB25M"]["r"]+rate)/100
        R=a["loss_ratio_approx"]+ratio
        l2=l1*R
        least=(l2-(1-c)*l1)/c
        v_over_eta=start+step/(R-1)
        same(least*severity(v_over_eta,start),l1)
        same(least*severity(v_over_eta,start-step),l2)
        check(0<least<1)
        out["uk_collateral"].append(
            dict(L1=l1,R=R,L2=l2,min_fixed=least,homogeneous_at_min=v_over_eta,
                 grow_v1_start=l1/severity(1,.9*start),grow_v1_end=l2/severity(1,.9*(start-step))))
    for v,eta in product((.65,.70,.80,1.,1.25),(.8,.9,1.)):
        e1,e2=severity(v,eta*start),severity(v,eta*(start-step))
        check(e2<=c+(1-c)*e1+1.e-12)
        l1=d["GB25M"]["r"]/100
        out["uk_severity"].append(
            dict(ltv=v,bid=eta,initial=severity(v,eta),shock1=e1,shock2=e2,
                 ratio=e2/e1 if e1 else "",settlement1=l1/e1 if e1 else "",
                 settlement2=2*l1/e2 if e2 else ""))


def australia(a,out):
    baseline=a["risk_base"]
    net=a["risk_stress"]
    for off,pay in product((.5,1.,1.5),(.50,.70,1.)):
        offset=a["offset_approx"]*off
        gross=net+offset
        protected=offset/pay
        check(0<=protected<=gross)
        same(gross-pay*protected,net)
        out["au_insurance"].append(
            dict(base=baseline,stress=net,change=net-baseline,offset=offset,pay=pay,
                 source_payout=int(pay==a["payout"]/100),gross=gross,protected=protected,
                 fraction=protected/gross,all_protected_net=gross*(1-pay),
                 wealth=a["consumption"]*a["wealth_approx"],
                 other=a["consumption"]*(1-a["wealth_approx"])))


def payment(monthly_rate,n):
    check(n>0 and monthly_rate>=0)
    return 1/n if monthly_rate==0 else -monthly_rate/expm1(-n*log1p(monthly_rate))


def implied_rate(f,n):
    lo,hi=0.,.1
    check(payment(lo,n)<f<payment(hi,n))
    for _ in range(85):
        mid=(lo+hi)/2
        if payment(mid,n)<f:
            lo=mid
        else:
            hi=mid
    same(payment(mid,n),f)
    return mid


def shares(f,lower,upper,ref,low,high):
    check(0<lower<ref<upper and f>0 and 0<low<high)
    slope=12*f
    midlo,midhi,cross=(clip(x/slope,low,high) for x in (lower,upper,ref))
    avg=(lower*(midlo-low)+slope*(midhi**2-midlo**2)/2+upper*(high-midhi))/(high-low)
    above=(high-cross)/(high-low)
    volume=(high**2-cross**2)/(high**2-low**2)
    return dict(factor=f,raw_mean=slope*(high+low)/2,mean=avg,
                cross=cross,above=above,volume=volume,at_cap=(high-midhi)/(high-low))


def france(a,out):
    n=a["term"]*12
    r=a["rate"]/100
    m=implied_rate(a["payment"],n)
    for name,monthly in (("paper_equiv",m),("nominal",r/12),("effective",expm1(log1p(r)/12))):
        f=payment(monthly,n)
        sec=shares(f,*(a[k] for k in ("lower","upper","ref","low","high")))
        mean_principal=a["mean_income"]*(a["low"]+a["high"])/2
        out["fr_payment"].append(
            dict(case=name,annual_nom=monthly*12,annual_eff=expm1(12*log1p(monthly)),
                 yearly_extra_per100k=12e5*(a["payment"]-f),
                 mean_principal_independent=mean_principal,
                 mean_principal_residual=a["mean_loan"]-mean_principal,**sec))


def bounds(m,a,V):
    """Sharp interval for the all-settlement fraction under two distinct weightings."""
    check(0<m<V and 0<a<V)
    touch=min(2*a,V)
    debt_low=max(m-a,0)/V
    debt_high=m*severity(touch,a)/touch if m<=touch else severity(m,a)
    homogeneous=severity(m,a)
    value_low=homogeneous
    value_high=1-a/V
    check(debt_low<=homogeneous+1e-14 and homogeneous<=debt_high+1e-14)
    return dict(debt_min=debt_low,debt_max=debt_high,same=homogeneous,
                value_min=value_low,value_max=value_high)


def brazil(d,out):
    for vintage,shock,V,eta in product(("BR25","BR26"),(.35,.40,.45),(1.,1.5),(.90,1.)):
        m=d[vintage]["ltv"]/100
        a=(1-shock)*eta
        low,central,high=(bounds(m+h,a,V) for h in (-.0005,0.,.0005))
        out["br_ltv"].append(
            dict(vintage=vintage,mean=m,shock=shock,V=V,eta=eta,**central,
                 debt_lower_outer=low["debt_min"],debt_upper_outer=high["debt_max"],
                 value_lower_outer=low["value_min"],value_upper_outer=high["value_max"]))


def korea(a,out):
    for x,y,z in [(0.,)*3]+list(product((-.5,.5),repeat=3)):
        R=(a["risk_share"]+x)/100
        S=a["insolvent"]+y
        J=a["both"]+z
        out["kr_overlap"].append(
            dict(risk_share=R,solvency=S,both=J,independent=R*S,
                 conditional=J/S,ratio=J/(R*S)))
    L0,L1,S=a["stress_base"],a["income"],a["insolvent"]
    I1=a["both_income"]
    inc=L1-L0
    # I is intersection, O is liquid-risk-only, all volumes per 100 of GDP.
    # Frozen solvency pool. The two free overlaps live inside S and outside S.
    for I0 in (a["both"],a["both"]+.1):
        for keepI,keepO in product((0.,I0),(0.,L0-I0)):
            I,O=I1-keepI,L1-I1-keepO
            check(0<=keepI<=min(I0,I1))
            check(0<=keepO<=min(L0-I0,L1-I1))
            check(I0+I<=S and L0-I0+O<=40-S)
            same(I+O-(I0-keepI)-(L0-I0-keepO),inc)
            out["kr_turnover"].append(
                dict(start=I0,keepI=keepI,keepO=keepO,join=I,join_other=O,liquidity_gross=I+O,
                     share=I/(I+O),mobile_least=(I1-I0)/(L1-I0),mobile_most=I1/inc,
                     income_net=inc,rate_net=a["rates"]-L0,income_relative=inc/L0))
        check(L0-I0>=I1 and S>=I0+I1 and inc>=I1 and L0+L1<=40)


def run(out):
    d=outside()
    british(d,out)
    australia(d["AU"],out)
    france(d["FR"],out)
    brazil(d,out)
    korea(d["KR"],out)

