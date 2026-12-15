"""Conditional US supervisory exercises. All published cells are exact tenths."""
from fractions import Fraction as F
from itertools import combinations
from core import check, load, mean, scores, slope
from intervals import bands,fit

E=F(1,20)
LOANS=("first","junior","ci","cre","card","consumer","other")
FAMILY=("first","junior","card","consumer")
COUNTS={2024:31,2025:22,2026:32}
MODELS=("loan","house","income")


def rawbank(row,summary):
    y=int(row["year"])
    j=int(row["index"])
    v={k:F(x) for k,x in row.items() if k not in ("bank","year","index") and x}
    check(all((10*x).denominator==1 for x in v.values()))
    check(all(v[k]>=0 for k in ("loan",*LOANS)))
    check(("other_revenue" not in v)==(y==2026))
    check(min(v["cet0"],v["cet1"],v["rwa0"],v["rwa1"])>E)
    check(v["cmin"]<=v["cet1"])
    return dict(**v,year=y,index=j,label=summary["label"],bank=row["bank"])


def reconcile(out,b,summary):
    y=b["year"]
    def test(key,x,a,e):
        out["reconciliation"].append(dict(year=y,index=b["index"],item=key,
                display=x,reconstructed=a,delta=x-a,allow=e,fits=int(abs(x-a)<=e)))
    for k in ("loan",*LOANS):
        test("appendix_"+k,b[k],F(summary[k]),0)
    test("portfolio_sum",b["loan"],sum(b[k] for k in LOANS),8*E)
    test("ppnr",b["ppnr"],b["nii"]+b["noninterest"]-b["expense"],4*E)
    expect=b["ppnr"]+b.get("other_revenue",0)-sum(
        b[k] for k in ("provision","securities","trade","misc"))
    test("pretax",b["pretax"],expect,(6+int(y<2026))*E)
    test("aoci_movement",b["aoci1"]-b["aoci0"],b["oci"],3*E)


def read_banks(out):
    summaries={(int(x["year"]),int(x["row"])):x for x in load("loan-summary")}
    raw=load("stress")
    check(len(summaries)==len(raw)+3==sum(COUNTS.values())+3)
    allbanks,totals={},{}
    for y,n in COUNTS.items():
        rows=[v for v in raw if int(v["year"])==y]
        banks=[rawbank(r,summaries[y,int(r["index"])]) for r in rows]
        check([v["index"] for v in banks]==list(range(1,n+1)))
        check(len({v["bank"] for v in banks})==n)
        check(len({v["label"] for v in banks})==n)
        total,=[rawbank(v,summaries[y,n+1]) for v in load("totals") if int(v["year"])==y]
        for b in banks+[total]:
            reconcile(out,b,summaries[y,b["index"] or n+1])
        for k,val in total.items():
            if k in ("cet0","cet1","cmin","year","index","label","bank") or k.endswith("_pct"):
                continue
            value=sum(v[k] for v in banks)
            err=(n+1)*E
            out["reconciliation"].append(dict(year=y,index=0,item="sum_"+k,
                display=val,reconstructed=value,delta=val-value,allow=err,
                fits=int(abs(val-value)<=err)))
        for t in ("0","1"):
            r="rwa"+t
            a="cet"+t
            def capital(v,err):
                return (v[r]+err)*(v[a]+err)/100
            target=capital(total,0)
            center=sum(capital(v,0) for v in banks)
            lo=sum(capital(v,-E) for v in banks)
            hi=sum(capital(v,E) for v in banks)
            out["capital_sum"].append(dict(year=y,date=t,total=target,
                total_lo=capital(total,-E),total_hi=capital(total,E),sum_banks=center,
                sum_lo=lo,sum_hi=hi,overlap=int(lo<=capital(total,E) and hi>=capital(total,-E))))
        allbanks[y],totals[y]=banks,total
    return allbanks,totals


def derive(v):
    k,m,r,s=[v[j] for j in ("cet0","cet1","rwa0","rwa1")]
    z=(k*r-m*s)/100
    y=100*z/r
    drop=k-m
    denom=m*(1-s/r)
    check(y==drop+denom)
    need=100*(z+k*(s-r)/100)/r
    check(need==drop*s/r)
    return dict(dollars=z,lower=((k-E)*(r-E)-(m+E)*(s+E))/100,
        upper=((k+E)*(r+E)-(m-E)*(s-E))/100,
        depletion=y,ylo=k-E-(m+E)*(s+E)/(r-E),yhi=k+E-(m-E)*(s-E)/(r+E),
        loss=100*v["loan"]/r,xlo=100*max(0,v["loan"]-E)/(r+E),
        xhi=100*(v["loan"]+E)/(r-E),ratio_drop=drop,denominator=denom,
        target=need,drawdown=k-v["cmin"],bounce=m-v["cmin"],
        d_aoci=v["aoci1"]-v["aoci0"],family=sum(v[j] for j in FAMILY))


def mapping(v,t,model,e):
    """Equation value = theta * predictor. Inputs and interval half widths."""
    if model=="income":
        return (t["d_aoci"],2*e,-v["pretax"],e)
    return (0,0,v["loan"],e) if model=="loan" else (0,0,t["family"],4*e)


def lines(v,model,e):
    t=derive(v)
    a,ae,x,xe=mapping(v,t,model,e)
    yl=t["lower"] if e else t["dollars"]
    yh=t["upper"] if e else t["dollars"]
    xl=x-xe
    if model!="income":
        # Loan loss fields have nonnegative support by assumption.
        xl=sum(max(0,v[j]-e) for j in (FAMILY if model=="house" else ("loan",)))
    return bands(v["label"],yl+a-ae,yh+a+ae,xl,x+xe,100/(v["rwa0"]+e))


def calibrated(banks):
    coef={}
    for name in MODELS:
        y,x=[],[]
        for v in banks:
            t=derive(v)
            a,_,p,_=mapping(v,t,name,0)
            y.append(float(t["depletion"]+100*a/v["rwa0"]))
            x.append(float(100*p/v["rwa0"]))
        coef[name]=slope(x,y)
    return coef


def pred(v,coef):
    t=derive(v)
    f=100/v["rwa0"]
    result={"flat":0.,"loss":t["loss"],"family":f*t["family"],
            "net_provision":f*(v["provision"]-v["ppnr"]),
            "negative_income":-f*v["pretax"],
            "income_aoci":-f*(v["pretax"]+t["d_aoci"])}
    for rule,c in coef.items():
        a,_,x,_=mapping(v,t,rule,0)
        result[rule+"_fit"]=float(f)*(c*float(x)-float(a))
    return result


def juxtapose(out,banks):
    for a,b in combinations(banks,2):
        v,w=map(derive,(a,b))
        dx=w["loss"]-v["loss"]
        dy=w["depletion"]-v["depletion"]
        lo=max(v["xlo"]-w["xhi"],w["xlo"]-v["xhi"])
        hi=max(v["ylo"]-w["yhi"],w["ylo"]-v["yhi"])
        flip=dx*dy<0
        robust=flip and min(lo,hi)>0
        out["ordering"].append(dict(year=a["year"],i=a["index"],j=b["index"],
              loss_diff=dx,depletion_diff=dy,tie=int(dx*dy==0),reverse=int(flip),
              robust=int(robust),loss_separation=lo,capital_separation=hi))


def compare_vintage(out,banks,older):
    p={v["bank"]:v for v in older}
    q={v["bank"]:v for v in banks}
    avg=mean(float(v["cet0"]-v["cet1"]) for v in older)
    py=older[0]["year"]
    year=banks[0]["year"]
    shared=[]
    for name in sorted(set(p)|set(q)):
        old=p.get(name)
        now=q.get(name)
        y=now["cet0"]-now["cet1"] if now else ""
        x=old["cet0"]-old["cet1"] if old else ""
        if now and old:
            shared.append((float(y),float(x)))
        out["matched"].append(dict(previous=py,current=year,bank=name,
            old=x,new=y,prior_mean=avg,status="matched" if now and old else
               "entry" if now else "exit"))
    for rule in ("prior","mean"):
        out["matched_scores"].append(dict(previous=py,current=year,rule=rule,
            **scores([y for y,x in shared],[x if rule=="prior" else avg for y,x in shared])))


def run(out):
    history,totals=read_banks(out)
    beta=calibrated(history[2024])
    out["fitted"].append(dict(year=2024,**beta))
    for year,banks in history.items():
        for v in [totals[year]]+banks:
            base=dict(year=year,index=v["index"],label=v["label"])
            t=derive(v)
            out["depletion"].append(dict(**base,**t))
            out["compressed"].append(dict(**base,actual=t["depletion"],**pred(v,beta)))
            for k in MODELS:
                out["bank_fit"].append(dict(**base,model=k,**fit(lines(v,k,E))))
        for k in MODELS:
            for e in (F(0),E):
                out["joint_fit"].append(dict(year=year,model=k,half=e,
                    **fit([l for v in banks for l in lines(v,k,e)])))
        juxtapose(out,banks)
        y=[float(derive(v)["depletion"]) for v in banks]
        r=[float(v["rwa0"]) for v in banks]
        for rule in pred(banks[0],beta):
            prediction=[float(pred(v,beta)[rule]) for v in banks]
            out["account_scores"].append(dict(year=year,rule=rule,
                       n_large=sum(abs(a-b)>=.25 for a,b in zip(y,prediction)),
                       **scores(y,prediction,r)))
        if year>2024:
            compare_vintage(out,banks,history[year-1])

