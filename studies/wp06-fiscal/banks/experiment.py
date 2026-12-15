"""Predeclared timing, contract, policy and structural sensitivity exercises."""
from dataclasses import asdict,replace
from itertools import product
from math import isfinite
from core import check, mean, same, TOL
from ledger import BASE,FRAGILE,MAIN,run_path

METRICS=("loss","peak_gap","end_n","writeoff","discount","wage_loss","peak_worker",
         "end_gap","min_ratio","end_J","end_imbalance","price_benefit","interest",
         "end_worker","end_foreign","end_home")
GRID_METRICS=("loss","peak_gap","end_n","writeoff")
DIMENSIONS=dict(P0=(1.50,1.875),mu=(1.,6.),transfer=(0.,.45),rho=(0.,.50),
                invest=(0.,.04),price=(0.,.08),speed=(.25,1.),
                policy=("fixed","ease"),m=(0.,.012))


def sign(v):
    return int(v>TOL)-int(v<-TOL)


def scenarios(h):
    variants={}
    for policy in ("fixed","ease","tight"):
        for contract,beta,rho in (("reset",1.,.50),("indexed",1.,0.),("locked",0.,0.)):
            variants[policy+"_"+contract]=replace(h,policy=policy,beta=beta,rho=rho)
    variants.update(dict(
        no_transfer=replace(h,transfer=0.),room=replace(h,cap=10.),
        stable_house=replace(h,vx=0.,vw=0.,vq=0.),
        no_settlement=replace(h,mu=0.),quadratic=replace(h,quadratic=True),
        underwater=replace(h,gate=True),low_rent=replace(h,rent_ratio=.75),
        high_rent=replace(h,rent_ratio=1.25),recap=replace(h,recap=True),
        wealth=replace(h,wealth=.2),real_owner=replace(h,elasticity=0.),
        elastic=replace(h,elasticity=1.5),domestic=replace(h,foreign=0.),
        retain=replace(h,home_share=1.),remit=replace(h,home_share=0.),
        no_price=replace(h,price=0.),no_investment=replace(h,invest=0.),
        below=replace(h,initial=-.01),above=replace(h,initial=.01)))
    return variants


def frame(duration,align):
    fast,slow=sorted((duration,60))
    gap=slow-fast
    start={"early":0,"center":gap//2,"late":gap}[align]
    check(gap%2==0 and gap>0)
    months=slow+60
    dates=sorted({6,12,24,60,start+fast,slow,months})
    return (fast,start),(slow,0),months,dates


def pair(h,s,duration=12,align="center",keep=False,marks=False,**kwargs):
    f,t,months,dates=frame(duration,align)
    paths={}
    control=None
    if h.initial!=0:
        control=[]
        alt=run_path(h,0,0,months,s,observer=lambda *args:control.append(args[10]),**kwargs)[0]
        check(alt["status"]=="ok")
    for name,(width,start) in (("fast",f),("slow",t)):
        result,series,history=run_path(h,width,start,months,s,keep=keep,
                 dates=dates if marks else (),control=control,**kwargs)
        paths[name]=(dict(width=width,start=start,end=width+start,horizon=months,
                      age=months-(start+width),**result),series,history)
    a,b=[paths[key][0] for key in ("fast","slow")]
    gap=dict(fast=a["status"],slow=b["status"],fast_time=a["observed"],
             slow_time=b["observed"])
    if a["status"]==b["status"]=="ok":
        gap.update({k:a[k]-b[k] for k in METRICS})
        if align=="center":
            same(a["area"],b["area"])
        check(a["area"]>=b["area"]-TOL if align=="early" else a["area"]<=b["area"]+TOL)
    return paths,gap


def named(out):
    for name,h in MAIN.items():
        out["settings"].append(dict(case=name,**asdict(h)))
        for s in (1,2,4,8,16):
            values,delta=pair(h,s,keep=s==4,marks=s==4)
            out["frequency"].append(dict(case=name,s=s,**delta))
            if s==4:
                for style,(a,series,dates) in values.items():
                    base=dict(case=name,style=style)
                    out["main"].append(dict(**base,**a))
                    out["monthly_"+name].extend(dict(style=style,**p) for p in series)
                    out["milestones"].extend(dict(**base,**p) for p in dates)
    for duration,align in product((6,12,24,120,240),("early","center","late")):
        values,delta=pair(BASE,4,duration,align,marks=True)
        meta=dict(duration=duration,alignment=align)
        out["timing_gap"].append(dict(**meta,**delta))
        for style,(a,_,dates) in values.items():
            z=dict(**meta,style=style)
            out["timing"].append(dict(**z,**a))
            out["timing_dates"].extend(dict(**z,**p) for p in dates)
    for name,h in [("reference",BASE),("fragile",FRAGILE)]:
        for variant,settings in scenarios(h).items():
            meta=dict(case=name,variant=variant)
            for s in (1,2,4,8,16):
                paths,delta=pair(settings,s)
                out["contract_grid"].append(dict(**meta,s=s,**delta))
                if s==4:
                    for style,(a,_,__) in paths.items():
                        out["contracts"].append(dict(**meta,style=style,**a))


def grid(out,s):
    rows={}
    for bits in product((0,1),repeat=len(DIMENSIONS)):
        inputs={name:vals[j] for j,(name,vals) in zip(bits,DIMENSIONS.items())}
        h=replace(BASE,**inputs)
        vals,gap=pair(h,s)
        key="".join(map(str,bits))
        r=dict(id=key,**inputs,
               fast=gap["fast"],slow=gap["slow"],fast_time=gap["fast_time"],
               slow_time=gap["slow_time"])
        for metric in GRID_METRICS:
            for style in ("fast","slow"):
                r[style+"_"+metric]=vals[style][0][metric]
            r[metric]=gap.get(metric,"")
        r["residual"]=max(q[0]["error"] for q in vals.values())
        rows[bits]=r
        out["grid"+str(s)].append(r)
    return rows


def grid_summary(out):
    records={s:grid(out,s) for s in (1,4)}
    def status(r):
        return (r["fast"],r["slow"])
    def valid(r):
        return status(r)==("ok","ok")
    def group(name,kind,s,rs):
        complete=[r for r in rs if valid(r)]
        for key in GRID_METRICS:
            values=[r[key] for r in complete]
            z=dict(s=s,factor=name,choice=kind,metric=key,n=len(rs),
                   completed=len(complete),only_fast_stops=sum(
                   r["fast"]!="ok" and r["slow"]=="ok" for r in rs),
                   only_slow_stops=sum(r["fast"]=="ok" and r["slow"]!="ok" for r in rs),
                   both_stop=sum(r["fast"]!="ok" and r["slow"]!="ok" for r in rs),
                   positive=sum(sign(x)>0 for x in values),zero=sum(sign(x)==0 for x in values),
                   negative=sum(sign(x)<0 for x in values))
            check(z["completed"]+z["only_fast_stops"]+z["only_slow_stops"]+z["both_stop"]==len(rs))
            if values:
                z.update(min=min(values),max=max(values),avg=mean(values))
            out["grid_summary"].append(z)
    def switches(label,key,s,pairs):
        ready=[(a,b) for a,b in pairs if valid(a) and valid(b)]
        changes=[(b[key]-a[key],a["id"],b["id"]) for a,b in ready]
        z=dict(factor=label,metric=key,s=s,total=len(pairs),paired=len(ready),
               stop_change=sum(status(a)!=status(b) for a,b in pairs),
               flip=sum(sign(a[key])*sign(b[key])<0 for a,b in ready),
               ties_change=sum((sign(a[key])==0)!=(sign(b[key])==0) for a,b in ready))
        if changes:
            lo,i,j=min(changes)
            hi,k,l=max(changes)
            z.update(min=lo,from_min=i,to_min=j,max=hi,from_max=k,to_max=l,
                     mean=mean(p[0] for p in changes))
        out["switches"].append(z)
    for s,rows in records.items():
        group("all","both",s,list(rows.values()))
        for j,(name,vals) in enumerate(DIMENSIONS.items()):
            for b,value in enumerate(vals):
                group(name,value,s,[r for bits,r in rows.items() if bits[j]==b])
            pairs=[(r,rows[bits[:j]+(1,)+bits[j+1:]]) for bits,r in rows.items() if not bits[j]]
            for key in GRID_METRICS:
                switches(name,key,s,pairs)
    for key in GRID_METRICS:
        switches("clock",key,"1_to_4",[(v,records[4][k]) for k,v in records[1].items()])
    do_refine=[bits for bits,r in records[1].items() if
        status(r)!=status(records[4][bits]) or
        (valid(r) and valid(records[4][bits]) and any(
            sign(r[m])!=sign(records[4][bits][m]) for m in GRID_METRICS))]
    for bits in do_refine:
        row=records[1][bits]
        h=replace(BASE,**{key:row[key] for key in DIMENSIONS})
        for s in (8,16):
            _,z=pair(h,s)
            out["refined"].append(dict(id=row["id"],s=s,**z))


def run(out):
    named(out)
    grid_summary(out)

