"""Added investment-loan quantities. Owner projects have a one-year bullet."""
from collections import deque
from dataclasses import replace
from itertools import product
from math import expm1
from core import check,same,TOL
from ledger import BASE,FRAGILE,ramp,run_path


def loan_path(h,length,share,floor,ra,s):
    check(h.policy=="fixed" and h.elasticity==1 and h.wealth==0 and not h.recap)
    check(h.rent_ratio==1 and not h.gate and not h.quadratic and h.initial==0)
    t0=(60-length)//2
    d=1/(12*s)
    f,b,G,k,i=h.foreign,h.b,h.G,h.k,h.i0
    u=h.r0*b
    cost=h.r0-i*(1-k)-h.m
    O=1/h.alpha-1+u
    invest=h.invest*(1-f+f*h.home_share)
    w=f*h.home_share/(1-f+f*h.home_share)
    n=1.
    K=k*b
    H=(1-f)*(G+b-K)
    F=f*(G+b-K)
    DW=J=A=V=z=0.
    lag=deque([(1.,0.)]*s,maxlen=s)
    sales=deque([n]*12*s,maxlen=12*s)
    vintage=deque([0.]*(12*s),maxlen=12*s)
    peak=refused=realized=book=error=loss=issued=writeoff=interest=0.
    highest=first=None
    minratio=k
    bind=0.
    hazard_steps=0
    qualifying=0
    exposure=relief=excess=mass=0.
    status="ok"
    for t in range(120*s):
        x,transient,z=ramp(t,length,t0,s,h.speed,z)
        p=1-h.price*x
        a=h.alpha-h.transient*transient-h.permanent*x
        W0,T0=lag[0]
        bad=max(0.,1-W0)
        T=min(h.transfer*bad,(h.cap-J)/d)
        L=b*n
        D=DW+H+F
        # A payment at maturity includes the coupon on opening principal.
        due=vintage[0]
        request=share*invest*x*d
        room=max(0.,K/floor-L-A+due) if floor>0 else request
        new=min(request,room)
        if request-new>TOL:
            if first is None:
                first=(t+1)/s
            bind+=d
        I=(1-share)*invest*x+new/d
        A1=A+new-due
        check(A1>=-TOL)
        ratio=K/(L+A)
        r=min(.14,h.r0+h.rho*max(0.,k-ratio))
        P=h.P0*max(.25,1-h.vx*x-h.vw*bad-h.vq*(sales[0]-n))
        price=P*h.bid
        strain=max(0.,p*h.minimum+b*r-W0-T0)
        if strain>1e-13:
            e=strain/(b*r)
            hazard_steps+=1
            highest=e if highest is None else max(e,highest)
            exposure+=n*d
            mass+=n*strain*d
            relief+=n*min(strain,.5*b*r)*d
            qualifying+=int(e>.5)
            excess+=n*d*int(e>.5)
        sold=-n*expm1(-d*h.mu*strain)
        n1=n-sold
        L1=b*n1
        cure=sold*max(0.,price-b)
        charge=sold*max(0.,b-price)
        payment=r*L1+u*(1-n1)
        X=(O+I+T+i*DW-payment)/(1-a)
        W=a*X
        C=W+T+i*DW-payment
        income=r*L1+i*G+ra*A-i*D-cost*L
        star=K+d*income-charge
        dividend=max(0.,star-k*(L1+A1))
        K1=star-dividend
        DW1=DW+cure
        owners=d*(X-W+u*(1-n1)+cost*L-i*G-T-O)+dividend-price*sold
        projects=new-due-d*(ra*A+I)
        H1=H*(1+d*i)+(1-f)*owners+(1-w)*projects
        F1=F*(1+d*i)+f*owners+w*projects
        J1=J+d*T
        V1=V*(1-.1*d)+d*I/p
        D1=DW1+H1+F1
        worker=DW1+n1*(P-b)
        home=H1+(1-f)*(K1+J1+(1-n1)*P)+(1-w)*(p*V1-A1)
        abroad=F1+f*(K1+J1+(1-n1)*P)+w*(p*V1-A1)
        foreign_change=F1-F+f*(K1-K+J1-J)-w*(A1-A)
        foreign_flow=(d*(i*F-w*(I+ra*A)+f*(X-W+payment-O+ra*A-i*D))
                      -f*max(price,b)*sold)
        error=max(error,abs(C+O+I-X),abs(D1+K1-G-A1-L1),
                  abs(worker+home+abroad-G-J1-P-p*V1),abs(foreign_change-foreign_flow),
                  abs(D1-D-new+due-dividend+d*income+sold*min(b,price)))
        check(error<TOL)
        peak=max(peak,(k*(A1+L1)-K1)/b)
        minratio=min(minratio,K1/(L1+A1))
        book=max(book,A1)
        issued+=new
        refused+=request-new
        realized+=I*d
        interest+=ra*A*d
        writeoff+=charge/b
        loss+=d*(1-u-C/p)
        sales.append(n)
        lag.append((W,T))
        vintage.append(new)
        J,A,V,K,DW,n=J1,A1,V1,K1,DW1,n1
        H,F=H1,F1
        if min(C,W,X)<0:
            status="goods"
        elif K<=0:
            status="capital"
        elif min(H,F)<-TOL:
            status="deposits"
        elif n<1e-12:
            status="book"
        if status!="ok":
            break
    if share==0 or floor==k:
        chk=replace(h,invest=h.invest*(1-share))
        alt=run_path(chk,length,t0,120,s)[0]
        check(alt["status"]==status)
        for v,tag in ((loss,"loss"),(peak,"peak_gap"),(J,"end_J"),(n,"end_n"),(K,"end_K")):
            same(v,alt[tag])
    if status=="ok":
        same(realized+refused,invest*(120-t0-length/2)/12)
    stats=dict(status=status,observed=(t+1)/s,loss=loss,peak_gap=peak,end_n=n,
            writeoff=writeoff,min_ratio=minratio,issued=issued,refused=refused,realized=realized,
            loan_interest=interest,peak_investment_book=book,end_A=A,
            years_constrained=bind,first_denial=first if first else "",error=error)
    details=dict(active_steps=hazard_steps,above_half=qualifying,at_risk_years=exposure,
                 over_half_years=excess,max_strain_ratio=highest if highest is not None else "",
                 one_step_fraction_removed=relief/mass if mass>0 else "")
    return stats,details


def run(out):
    for hazard in (.45,.55,.65):
        out["hazard_shape"].append(dict(fall=hazard,active_ratio=.50/hazard))
    for case,h in (("reference",BASE),("fragile",FRAGILE)):
        for share,floor,ra,rho in product((0.,.5,1.),(0.,.06,.085,.095,.10),(.025,.05),
                                          (0.,.05,.10,.50)):
            settings=replace(h,rho=rho)
            main=share==1 and ra==.025 and rho in (0.,.50)
            for s in ((1,4,16) if main else (4,)):
                key=dict(case=case,share=share,floor=floor,ra=ra,rho=rho,s=s)
                z=[]
                for style,n in (("fast",12),("slow",60)):
                    p,haz=loan_path(settings,n,share,floor,ra,s)
                    z.append(p)
                    out["loans"].append(dict(**key,style=style,**p))
                    if share==0 and floor==0 and ra==.025 and s==4:
                        out["hazard_paths"].append(dict(case=case,rho=rho,style=style,**haz))
                a,b=z
                track=dict(**key,fast=a["status"],slow=b["status"])
                if a["status"]==b["status"]=="ok":
                    for metric in ("loss","peak_gap","writeoff","issued","refused","realized"):
                        track[metric]=a[metric]-b[metric]
                out["loans_diff"].append(track)

