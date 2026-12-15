"""Ancillary diagnostics and a reimplementation of King (2010), BIS WP 324."""
from fractions import Fraction as F
from itertools import product
from core import check, load, mean, scores
from stress import COUNTS,E,FAMILY,LOANS,derive,lines,read_banks
from intervals import bands,fit


def reference(out):
    data={r["name"]:F(r["value"]) for r in load("king")}
    def f(x):
        return data[x]/100
    rho=f("risk")
    net=1-f("tax")
    b=f("loans")
    e=f("equity")
    re=f("roe")
    debt=data["interest_saving"]/10000/(rho/100)
    whole=f("whole")
    long=whole-f("long_extension")
    def test(name,moment,target,tol,units):
        out["reference"].append(dict(test=name,recomputed=moment,
              target=target,difference=moment-target,tolerance=tol,
              compatible=int(abs(moment-target)<=tol),unit=units))
    for name,r,roe,target,tol in [
        ("worked",rho,re,data["spread"],F(".5")),
        ("summary",rho,f("alternative_roe"),data["spread"],F(".5")),
        ("all_RWA",F(1),re,data["full"],F(".05"))]:
        dE=r/100
        gross=dE*(roe/net-debt)
        spread=10000*gross/b
        test(name,spread,target,tol,"bp_loans")
        if name=="worked":
            test("gross",gross*10000,data["needed"],F(".05"),"bp_assets")
            # Printed input uncertainty in shares, ROE, interest saving and taxes.
            ss=[]
            for dr,dy,dt,db,di in product((-1,1),repeat=5):
                z=rho+dr*F(".0005")
                y=re+dy*F(".0005")
                t=net+dt*F(".005")
                q=b+db*F(".0005")
                rd=(data["interest_saving"]+di*F(".05"))/(100*z)
                ss.append(((y/t-rd)*z*100/q,(y/t-rd)*100/q))
            out["reference_range"].append(dict(implied_rate=debt,
                worked_lo=min(x for x,_ in ss),worked_hi=max(x for x,_ in ss),
                full_lo=min(x for _,x in ss),full_hi=max(x for _,x in ss)))
            for cut in (10,15,20):
                target=data["reduction"+str(cut)]
                # A permanent change in prices on all specified balances.
                effective=(spread-target)*b/cut-(e+dE)/net
                for tag,base in (("implied",effective),("none",0),
                                 ("long",long-dE),("wholesale",whole-dE)):
                    trial=spread-cut*((e+dE)/net+base)/b
                    out["reference_price"].append(dict(cut_bp=cut,case=tag,
                        repriced_share=base,computed=trial,reported=target,
                        fits=int(abs(trial-target)<=F(".5"))))
                    if tag=="implied":
                        check(trial==target)
    # No further interpretation of balance changes is forced by this identity.


def scale(out,v):
    t=derive(v)
    target=v["rwa1"]*(v["cet0"]-v["cet1"])/100
    a0=(t["lower"],t["dollars"],t["upper"])
    a1=((v["cet0"]-v["cet1"]-2*E),
        (v["cet0"]-v["cet1"]+2*E))
    alt=[r*k/100 for k,r in product(a1,(v["rwa1"]-E,v["rwa1"]+E))]
    for name,keys in (("all",("loan",)),("house",FAMILY)):
        def balance(e):
            return sum(100*(v[k]+e)/(v[k+"_pct"]-e) for k in keys)
        low,mid,high=map(balance,(-E,0,E))
        for key,(lo,c,hi) in (("loss",(v["loan"]-E,v["loan"],v["loan"]+E)),
                              ("capital",a0),("ratio",(min(alt),target,max(alt)))):
            for retention in (F(1),F(".79")):
                f=F(40000,9)/retention
                values=[z*f/b for z,b in product((lo,hi),(low,high))]
                if key=="loss" and name=="all":
                    values=[f*(v["loan_pct"]+e)/100 for e in (-E,E)]
                out["scale"].append(dict(year=v["year"],reprice=name,
                    objective=key,retention=retention,balance_low=low,
                    balance=mid,balance_high=high,amount=c,annual_bp=f*c/mid,
                    bp_low=min(values),bp_high=max(values)))


def supplement(out,banks,totals):
    panel=set.intersection(*[{v["bank"] for v in values} for values in banks.values()])
    for y,rows in banks.items():
        scale(out,totals[y])
        for v in rows+[totals[y]]:
            t=derive(v)
            for g in (F(1),F(".79")):
                term=g*v["pretax"]+t["d_aoci"]
                d=(g+2)*E
                lo=t["lower"]+term-d
                hi=t["upper"]+term+d
                out["residual"].append(dict(year=y,index=v["index"],factor=g,
                    center=t["dollars"]+term,lo=lo,hi=hi,strict=int(lo>0)-int(hi<0)))
        for k in ("loan","house","income"):
            for drop in ["balanced","signed"]+[v["bank"] for v in rows]:
                if drop=="balanced":
                    take=[v for v in rows if v["bank"] in panel]
                else:
                    take=[v for v in rows if v["bank"]!=drop]
                data=[]
                for v in take:
                    if drop=="signed" and k!="income":
                        t=derive(v)
                        x=v["loan"] if k=="loan" else t["family"]
                        e=E if k=="loan" else 4*E
                        data+=bands(v["label"],t["lower"],t["upper"],x-e,x+e,100/(v["rwa0"]+E))
                    else:
                        data+=lines(v,k,E)
                out["omit_banks"].append(dict(year=y,model=k,omitted=drop,
                                            n=len(take),**fit(data)))
        if y>min(COUNTS):
            paired=[r for r in out["matched"] if r["current"]==y and r["status"]=="matched"]
            avg=mean(float(r["old"]) for r in paired)
            out["matched_alt"].append(dict(year=y,mean=avg,
                         **scores([float(r["new"]) for r in paired],[avg]*len(paired))))



def sharp(take,k):
    """Actual RWA in denominator. A sign partition restores affine rows."""
    from stress import mapping
    sides=[]
    knots={F(0),F(1)}
    for v in take:
        t=derive(v)
        k0,k1,r,s=[v[j] for j in ("cet0","cet1","rwa0","rwa1")]
        a,ea,x,ex=mapping(v,t,k,E)
        xl=(x-ex if k=="income" else
            sum(max(0,v[j]-E) for j in (FAMILY if k=="house" else ("loan",))))
        # For each direction minimise the signed discrepancy over every cell.
        # The remaining term (u + b theta) / R0 changes its optimising
        # denominator at most once.
        for d,which in [(1,"low"),(-1,"high")]:
            c=d*k0-E
            u=-d*(k1+d*E)*(s+d*E)+100*(d*a-ea)
            b=-100*(x+ex) if d==1 else 100*xl
            if b and 0<-u/b<1:
                knots.add(-u/b)
            sides.append((v["label"]+"/"+which,c,u,b,r))
    knots=sorted(knots)
    records=[]
    for l,h in zip(knots,knots[1:]):
        rows=[]
        for name,c,u,b,r in sides:
            den=r+E if u+b*(l+h)/2>=0 else r-E
            rows.append((name,c+(u+b*l)/den,b*(h-l)/den))
        res=fit(rows)
        for key in ("theta_low","theta_high"):
            res[key]=l+res[key]*(h-l)
        records.append(res)
    best=min(records,key=lambda r:r["minimum"])
    # Witness choice and interval refer to one optimal partition only.
    t=best["theta_low"]
    direct=max([0]+[c+min((u+b*t)/(r-z) for z in (-E,E)) for name,c,u,b,r in sides])
    check(direct==best["minimum"])
    return dict(**best,segments=len(records))


def refine(out):
    from collections import defaultdict
    banks,totals=read_banks(defaultdict(list))
    supplement(out,banks,totals)
    reference(out)
    for y,take in banks.items():
        for k in ("loan","house","income"):
            fit=sharp(take,k)
            ref,=[z for z in out["joint_fit"] if z["year"]==y and z["model"]==k and z["half"]]
            check(ref["minimum"]<=fit["minimum"] and ref["compatible"]==fit["compatible"])
            out["exact_fit"].append(dict(year=y,model=k,**fit))

