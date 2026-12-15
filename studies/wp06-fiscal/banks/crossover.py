"""A placement constraint shared by two distinct treasuries. No pooled borrowers."""
from collections import defaultdict
from math import fsum
from dataclasses import replace
from itertools import product
from core import check, clip, same, load, TOL
import placement
from ledger import BASE, FRAGILE, run_path

Y=.40                       # F's quarter in B's currency
YP=2*Y
STEPS=12                    # B updates per quarter
QUARTERS=40
PROFILES={"renew":(False,0.),"foreign":(True,0.),"half":(True,.5),"both":(True,1.)}


def fiscal(finance,eta,m,n):
    """F, severe low-claim, quarterly. Rebuild from a transaction history."""
    y=.45
    pay=y*.054
    h=.80
    u=A=x=0.
    sold=[]
    rows=[]
    for t in range(QUARTERS):
        loans=fsum(principal for principal,_ in sold[-m:])+2*max(m-t,0)/m
        same(loans,2+x)
        premium=fsum(p*r for p,r in sold[-m:])
        due=sold[-m][0] if t>=m else 2/m
        u=.85*u+(.30/n if t<n else 0.)
        margin=.015*y-y*u
        miss=clip(-margin,0,pay)
        paid=pay-miss
        back=clip(margin,0,A)
        loss=.10*(A-back)
        close=.90*(A-back)+miss
        advance=finance=="advance"
        treasury=.80*((miss-back) if advance else loss)
        levy=.04*(x-(.8*A if advance else 0.))
        coupon=.005*loans+premium
        wage=.60*(1-u)
        tax=.25*wage+.15*(1-wage)+levy
        public=.20
        issue=due+coupon+treasury+public-tax
        x1=x+issue-due
        worker=.75*wage-paid-back
        owner=.85*(1-wage)-levy+paid+back+treasury+coupon+due-issue
        same(worker+owner+public,1.)
        same(x1,.005*x+x+premium+.06*u+treasury-levy)
        check(min(worker,owner,issue,x1)>=-TOL)
        rows.append(dict(t=t,A=A,x=x,u=u,cash=treasury,premium=premium,new=issue,
                         redeem=due,workers=worker,owners=owner,x_next=x1,A_next=close))
        sold.append((issue,eta*x1))
        x,A=x1,close
    return rows


def recheck(out):
    original=defaultdict(dict)
    for obs in load("fiscal"):
        key=(obs["finance"],float(obs["eta"]),int(obs["maturity"]),int(obs["n"]))
        original[key][int(obs["t"])]=obs
    paths={}
    for key in product(("settle","advance"),(0.,.004),(1,4,20),(4,20)):
        finance,eta,m,n=key
        rows=fiscal(*key)
        paths[key]=rows
        if key in original:
            obs=original[key]
            check(len(obs)==QUARTERS)
            errs=[abs(float(obs[row["t"]][k])-v) for row in rows for k,v in row.items() if k!="t"]
            check(max(errs)<1e-10)
            # F snapshots have twelve significant digits. Display error in 10^-12.
            out["fiscal_check"].append(dict(finance=finance,eta=eta,m=m,n=n,
                       positions=len(errs),max_error_trillionths=max(errs)*1e12))
    check(len(out["fiscal_check"])==len(original)==8)
    return paths


def bank_path(setting,width,start):
    values=[]
    def observe(*args):
        values.append(args)
    z=run_path(setting,width*3,start*3,QUARTERS*3,4,accounts=observe)[0]
    check(z["status"]=="ok" and len(values)==QUARTERS*STEPS)
    return values


def purchases(values,h,m,start,profile):
    """Alternative holders in B. All its public and deposit claims earn the same rate."""
    retreat,zeta=PROFILES[profile]
    f=h.foreign
    close=[]
    issued=[]
    shifted=0.
    first=None
    limit=1.
    date=None
    cash_min=1.e12
    previous_F=0.
    previous_J=0.
    previous_H=0.
    previous_B=h.G
    for j,DH,DF,DW,K,L,J,flow,div,call in values:
        t=j//STEPS
        if j%STEPS==0:
            total=auto=divs=shift_B=redirect=withdrawn=0.
        # The policy starts at B's onset. No transfer debt is carried before it.
        if t<start:
            same(J,0.)
        owner_f=0. if retreat and t>=start else f
        old_j=issued[-m*STEPS] if j>=m*STEPS else (0.,0.)
        sale=fsum(old_j)+flow
        new_j=(sale*(1-owner_f),sale*owner_f)
        actual_F=previous_F-old_j[1]+new_j[1]
        offset=f*J-actual_F
        issued.append(new_j)
        # At first maturity after the departure, domestics take this fraction
        # of the bank's inherited tranche. Thereafter that principal is theirs.
        amount=h.G/m if j%STEPS==0 else 0.
        old_bank=amount*(1-zeta if t>=start+m else 1.)
        new_bank=amount*(1-zeta if t>=start else 1.)
        shift=old_bank-new_bank
        shifted+=shift
        owned_B=h.G-shifted
        owned_H=J+shifted-actual_F
        total+=sale+amount
        auto+=min(old_bank,new_bank)+min(old_j[0]+amount-old_bank,new_j[0]+amount-new_bank)
        auto+=min(old_j[1],new_j[1])
        divs+=div
        shift_B+=shift
        redirect+=f*flow if retreat and t>=start else 0.
        withdrawn+=old_j[1]-min(old_j[1],new_j[1])
        same(owned_B-previous_B,new_bank-old_bank)
        same(actual_F-previous_F,new_j[1]-old_j[1])
        same(owned_H-previous_H,new_j[0]-old_j[0]+shift)
        same(owned_H+actual_F+owned_B,h.G+J)
        same(J-previous_J,flow)
        H=DH-offset-shifted
        F=DF+offset
        # The identity is exact even when the unconstrained schedule would
        # require a negative deposit. No credit extension is inferred there.
        same(H+owned_H,DH+(1-f)*J)
        same(F+actual_F,DF+f*J)
        same(H+F+DW,L+owned_B-K)
        cap=h.G*clip((t-start+1)/m)
        if cap>0 and (DH-offset)/cap<limit:
            limit=(DH-offset)/cap
            date=(j+1)/4
        check(F>=-TOL and H<=DH+TOL)
        cash_min=min(cash_min,H)
        if H<-TOL and first is None:
            first=(j+1)/4
        if (j+1)%STEPS==0:
            same(total,h.G/m+fsum(fsum(x) for x in issued[-STEPS:]))
            check(-TOL<=auto<=total+TOL)
            close.append(dict(t=t,sale=total,matched=auto,stock=J,bank=owned_B,
                         domestic=owned_H,foreign=actual_F,
                         cash_home=H,cash_foreign=F,dividend=divs,dividend_F=f*divs,
                         moved_bank=shift_B,redirect=redirect,moved_F=withdrawn,
                         feasible_to_date=int(first is None)))
        previous_F,previous_H,previous_B=actual_F,owned_H,owned_B
        previous_J=J
    check(len(close)==QUARTERS)
    check((first is None)==(zeta<=limit+TOL))
    return close,dict(possible=int(first is None),stop_month=first if first else "",
                  min_implied=cash_min,max_replace=clip(limit),cap_month=date if date else "",
                  infeasible_zero=int(limit<0),end_G=owned_B,end_H=owned_H,end_F=actual_F,
                  foreign_dividends=fsum(p["dividend_F"] for p in close))


def align_f(path,start,m):
    quiet=dict(new=2/m,redeem=2/m)
    return ([quiet]*start+path)[:QUARTERS]


def constraints(F,B,m,roll):
    qf=[Y*(x["new"]-roll*min(x["new"],x["redeem"])) for x in F]
    qb=[x["sale"]-roll*x["matched"] for x in B]
    baseline=(2*Y+BASE.G)/m*(1-roll)
    total=[a+b for a,b in zip(qf,qb)]
    peak=max(total)
    t=total.index(peak)
    upper=max(qf)+max(qb)
    check(peak<=upper+TOL)
    dates={}
    for pct in (1,2,4,8):
        cap=baseline+YP*pct/100
        dates["over"+str(pct)]=next((k for k,a in enumerate(total) if a>cap+TOL),"")
    return dict(peak=peak/YP,quarter=t,extra=(peak-baseline)/YP,upper=upper/YP,
                F_at_peak=qf[t]/YP,B_at_peak=qb[t]/YP,
                F_max=max(qf)/YP,B_max=max(qb)/YP,**dates)


def run(out):
    paths=recheck(out)
    records={}
    for (case,h),f,n in product((("reference",BASE),("fragile",FRAGILE)),(.30,.70),(4,20)):
        y=replace(h,foreign=f)
        start=(20-n)//2
        values=bank_path(y,n,start)
        for m,profile in product((1,4,20),PROFILES):
            B,diagnostic=purchases(values,y,m,start,profile)
            key=dict(case=case,f=f,n=n,m=m,policy=profile)
            out["buyers"].append(dict(**key,**diagnostic))
            if m in (4,20) and case=="fragile" and profile in ("renew","both"):
                out["placement_dates"].extend(dict(**key,**row) for row in B)
            for timing,finance,eta in product(("sync","early_F") if n==4 else ("sync",),
                                                 ("settle","advance"),(0.,.004)):
                start_F=start if timing=="sync" else 0
                F=align_f(paths[finance,eta,m,n],start_F,m)
                info=dict(**key,timing=timing,finance=finance,eta=eta,possible=diagnostic["possible"])
                records[case,f,m,profile,timing,finance,eta,n]=(placement.affine(F,B,Y),diagnostic["possible"])
                for k,r in (("gross",0.),("partial",.8),("renewed",1.)):
                    out["placement_"+k].append(dict(**info,**constraints(F,B,m,r)))
    placement.analyse(out,records)
