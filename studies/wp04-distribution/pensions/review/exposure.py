"""Independent ETF reconciliation and conditional allocation exposures."""
from __future__ import annotations
from fractions import Fraction as F
from itertools import product,combinations
from hashlib import sha256

from common import index,save
from network import TYPES,GROUP,PRICED,VISIBLE,ALL,cutoff,allocate,fractional

HALF=F(1,2)
RATES=(F(1,20),F(1,10))


def source_check(raw):
    # Canonical position digest from independently opened SP reports.
    lines=[]
    for r in raw["cl_system"]:
        for k in ("total_usd","domestic","foreign",*ALL):
            lines.append("|".join([r["date"],"system",k,r[k]]))
    for r in raw["cl_funds"]:
        for k in ("direct","etf","foreign_equity","foreign_t8","foreign_pct",
                  "foreign_equity_pct","monthly_clp"):
            lines.append("|".join([r["date"],r["fund"],k,r[k]]))
    payload="\n".join(sorted(lines))+"\n"
    assert len(lines)==371
    assert sha256(payload.encode()).hexdigest()==(
        "9b6a41a0ff860d66ae35a56ff56b52750e8290a6271682a98ce33f8b479522c1")


def marks(raw,root):
    sys={r["date"]:r for r in raw["cl_system"]}
    panel=index(raw["cl_funds"],"date","fund")
    sec=index(raw["us_nport"],"date","ticker")
    alt=index(raw["us_schedules"],"date","ticker")
    inputs=[]
    exposures=[]
    consistency=[]
    variables={}
    bydate={}
    for d,entry in sorted(sys.items()):
        weights={}
        x={k:F(entry[k]) for k in PRICED}
        scaled=F(0)
        bounds=[]
        for j in PRICED:
            actual=sec[d,j]
            other=alt[d,j]
            scale=int(other["usd_scale"])
            p0=F(other["nvda_value"])*scale
            n0=F(other["net_assets"])*scale
            schedule=p0/n0
            scaled+=schedule*x[j]
            if actual["search"]=="matched":
                basis="NPORT"
                p,n=F(actual["nvda_usd"]),F(actual["net_assets_usd"])
                unit=p/int(actual["nvda_shares"])
                discrepancy=100*p/n-F(actual["nvda_pct"])
                # Dollar precision for both amount fields. Use cents even
                # when rounded trailing zeros were not preserved in the input.
                tick=F(".01")
            else:
                assert actual["search"]=="retrieval_gap"
                basis="schedule"
                p,n=p0,n0
                unit=p/int(other["nvda_shares"])
                discrepancy=None
                tick=F(scale)
            w=p/n
            weights[j]=w
            effects={(t,z):(x[j]+t*z)*(p+t*z*tick)/(n-t*z*tick)
                     for t,z in product((HALF,F(1)),(-1,1))}
            bounds.append(effects)
            inputs.append(dict(date=d,wrapper=j,basis=basis,position=p,net=n,
                      price=unit,percent_error=discrepancy,primary=w,alternate=schedule,
                      schedule_price=p0/int(other["nvda_shares"]),wrapper_m=x[j],
                      interest_m=x[j]*w,schedule_m=x[j]*schedule,
                      nav_ratio_minus_one=n0/F(actual["net_assets_usd"])-1))
        assert sec[d,"VTV"]["search"]=="no_match"
        direct=F(panel[d,"All"]["direct"])
        amounts={j:x[j]*weights[j] for j in PRICED}
        total=sum(amounts.values())
        bydate[d]=x,weights
        variables[d]=weights
        largest=max(amounts,key=amounts.get)
        estimates={}
        for width,label in ((HALF,"half"),(F(1),"full")):
            lo=sum(q[width,-1] for q in bounds)
            hi=sum(q[width,1] for q in bounds)
            estimates["low_"+label]=lo
            estimates["high_"+label]=hi
            estimates["conservative_ratio_"+label]=lo/(direct+width)
        exposures.append(dict(date=d,S=total,D=direct,ratio=total/direct,share=total/F(entry["total_usd"]),
                 largest=largest,largest_amount=amounts[largest],
                 no_VUG=total-amounts["VUG"],no_VOO=total-amounts["VOO"],no_IVV=total-amounts["IVV"],
                 equality_erosion=1-direct/total,discount5=total/F(".95"),premium5=total/F("1.05"),
                 schedule=scaled,switch=scaled-total,gain10=total/10,**estimates))
        check=dict(date=d,system_gap=F(entry["total_usd"])-F(entry["domestic"])-F(entry["foreign"]),
                   foreign_gap=F(entry["foreign"])-F(panel[d,"All"]["foreign_t8"]))
        for col in ("direct","etf","foreign_equity","foreign_t8","monthly_clp"):
            check["sum_minus_total_"+col]=sum(F(panel[d,t][col]) for t in TYPES)-F(panel[d,"All"][col])
        check["impossible_subtotals"]=sum(F(panel[d,t]["foreign_equity"])>
                            F(panel[d,t]["foreign_t8"])+1 for t in (*TYPES,"All"))
        consistency.append(check)
    movement=[]
    date=sorted(sys)
    for a,b in [*zip(date,date[1:]),(date[0],date[4]),(date[1],date[5])]:
        x0,w0=bydate[a]
        x1,w1=bydate[b]
        amount=weight=change=F(0)
        for j in PRICED:
            value=(x1[j]-x0[j])*(w1[j]+w0[j])/2
            rate=(w1[j]-w0[j])*(x1[j]+x0[j])/2
            delta=x1[j]*w1[j]-x0[j]*w0[j]
            assert value+rate==delta
            movement.append(dict(start=a,end=b,wrapper=j,amount=value,weight=rate,change=delta))
            amount+=value
            weight+=rate
            change+=delta
        movement.append(dict(start=a,end=b,wrapper="sum",amount=amount,weight=weight,change=change))
    save(root,"positions",inputs)
    save(root,"materiality",exposures)
    save(root,"sum_checks",consistency)
    save(root,"movement",movement)
    return sys,panel,variables


def sizes(d,sys,panel):
    entries={t:panel[d,t] for t in TYPES}
    central={t:F(r["foreign_equity"])*100/F(r["foreign_equity_pct"]) for t,r in entries.items()}
    clp={t:F(r["monthly_clp"])*F(sys[d]["total_usd"])/F(panel[d,"All"]["monthly_clp"])
         for t,r in entries.items()}
    return {"equity_pct":central,"clp_scale":clp}


def plan(x,weights,c,asset,by,rate,target):
    S=sum(x[j]*weights[j] for j in PRICED)
    low,a,unfilled=allocate(x,weights,c,asset,by,rate,target)
    high,b,again=allocate(x,weights,c,asset,by,rate,target,True)
    assert again==unfilled
    if rate is None:
        assert fractional(x,weights,c,target)==low
        assert fractional(x,weights,c,target,True)==high
    if unfilled:
        assert low is high is None
        fields=[None]*7
    else:
        assert 0<=low<=high<=S
        fields=[low,high,low/S,high/S,int(low==0),int(2*low<=S<=2*high),int(high==S)]
    out=dict(zip(("minimum","maximum","share_low","share_high","zero","half","all"),fields))
    return dict(feasible=int(unfilled==0),unplaced=unfilled,**out),a,b


def placements(raw,root):
    source_check(raw)
    system,panel,wt=marks(raw,root)
    cutlog=[]
    limits=[]
    allocation=[]
    for d,r in sorted(system.items()):
        c={t:F(panel[d,t]["etf"]) for t in TYPES}
        weights=wt[d]
        assets=sizes(d,system,panel)
        choices=[]
        for k in ("primary","extended"):
            support=VISIBLE if k=="primary" else ALL
            x={j:F(r[j]) for j in support if r[j]}
            choices.append((k,"free","single",None,x,assets["equity_pct"]))
            for source,by in product(assets,("single","group")):
                base=assets[source]
                for code in ("free","all","none"):
                    rate,bind=cutoff(x,c,base,by,code)
                    keep,closed,residual,capacity=bind
                    if rate is not None:
                        _,_,gap=allocate(x,weights,c,base,by,rate,force=code)
                        assert gap==0
                        if rate>0:
                            assert allocate(x,weights,c,base,by,rate*F(999999,1000000),force=code)[2]>0
                    else:
                        assert allocate(x,weights,c,base,by,None,force=code)[2]>0
                    cutlog.append(dict(date=d,scope=k,assets=source,grouping=by,placement=code,
                           possible=int(rate is not None),minimum_cap=rate,
                           wrappers="+".join(keep),type_cut="+".join(closed),
                           intercept=residual,multiplier=str(capacity)))
                for rate in RATES:
                    choices.append((k,source,by,rate,x,base))
        lookup={(v["scope"],v["assets"],v["grouping"],v["placement"]):v["minimum_cap"]
                for v in cutlog if v["date"]==d}
        for k,source,by,rate,x,base in choices:
            for target in ([GROUP,*TYPES] if rate is None else [GROUP]):
                key=dict(date=d,scope=k,assets=source,grouping=by,cap=rate,target=target)
                result,z_min,z_max=plan(x,weights,c,base,by,rate,target)
                if rate is not None:
                    for field,condition in [("feasible","free"),("all","all"),("zero","none")]:
                        critical=lookup[k,source,by,condition]
                        assert bool(result[field])==(critical is not None and rate>=critical)
                limits.append(dict(**key,**result))
                if result["feasible"]:
                    for side,z in (("low",z_min),("high",z_max)):
                        slots=" ".join(t+":"+j+"="+str(amount) for (t,j),amount in sorted(z.items()))
                        allocation.append(dict(**key,side=side,amounts=slots))
    save(root,"critical",cutlog)
    save(root,"capacity",limits)
    save(root,"witnesses",allocation)
