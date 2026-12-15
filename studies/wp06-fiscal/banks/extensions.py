"""Post-main fiscal, contract, survival and censoring checks."""
from dataclasses import replace
from itertools import product
from math import fsum
from core import check, mean, TOL, same
from ledger import BASE, FRAGILE, run_path
from experiment import pair, sign, DIMENSIONS


def runs(out,table,key,h,**kwargs):
    paths,delta=pair(h,4,**kwargs)
    for style,(p,_,__) in paths.items():
        row={k:p[k] for k in ("status","observed","cap_date","end_J","peak_T","peak_gap",
                  "peak_r","min_ratio","end_n","loss","writeoff","end_DW","paid","bank_income")}
        out[table].append(dict(**key,style=style,**row))
    out[table+"_diff"].append(dict(**key,**delta))


def policy(out):
    for case,h in (("reference",BASE),("fragile",FRAGILE)):
        for t,cap in product((.10,.25,.45,.65),(0.,.01,.03,.05,.075,.10,.16,.30,10.)):
            runs(out,"fiscal_room",dict(case=case,t=t,cap=cap),replace(h,transfer=t,cap=cap))
        for policy,rho,d,s in product(("fixed","ease","tight"),(0.,.50),(.50,.70,1.),(0.,.25,1.,3.)):
            runs(out,"funding",dict(case=case,policy=policy,rho=rho,deposit=d,tau=s),
                 replace(h,policy=policy,rho=rho),deposit=d,smooth=s)


def restriction(row,style,metric,cap=None):
    """Interval on a continuation after censoring, not the original path."""
    v=row[style+"_"+metric]
    if row[style]=="ok":
        return v,v
    check(row[style]=="capital")
    n=row[style+"_end_n"]
    check(0<=n<=1 and row[style+"_writeoff"]+n<=1+TOL)
    if metric=="end_n":
        return 0.,n
    if metric=="writeoff":
        return v,v+n
    if metric=="peak_gap":
        # Only a bounded running maximum up to the failure date is known.
        # No default-continuation bound is imposed on a negative K.
        return v,None
    if metric=="loss":
        years=(120-row[style+"_time"])/12
        base=1-BASE.r0*BASE.b
        return (None if cap is None else v+years*(base-cap)),v+years*base
    raise KeyError(metric)


def bounds(row,metric,cap):
    a,b=restriction(row,"fast",metric,cap)
    c,d=restriction(row,"slow",metric,cap)
    return (a-d if a is not None and d is not None else None,
            b-c if b is not None and c is not None else None)


def censor(out):
    rows=out["grid4"]
    check(len(rows)==512)
    valid=[r for r in rows if r["fast"]==r["slow"]=="ok"]
    missing=[r for r in rows if not r["fast"]=="ok" or not r["slow"]=="ok"]
    n=len(rows)
    for metric,cap in (("end_n",None),("writeoff",None),("peak_gap",None),
                      ("loss",None),("loss",1.25),("loss",2.)):
        full=[bounds(r,metric,cap) for r in rows]
        lo,hi=zip(*full)
        pos=sum(sign(r[metric])>0 for r in valid)
        neg=sum(sign(r[metric])<0 for r in valid)
        result=dict(metric=metric,cap=cap if cap else "",n=n,observed=len(valid),
              observed_mean=mean(p[metric] for p in valid),
              count_pos=pos,count_neg=neg,max_pos_missing=pos+len(missing),
              max_neg_missing=neg+len(missing),mean_low="" if None in lo else mean(lo),
              mean_high="" if None in hi else mean(hi),
              min_positive=sum(k is not None and sign(k)>0 for k in lo),
              max_positive=sum(k is None or sign(k)>0 for k in hi),
              min_negative=sum(k is not None and sign(k)<0 for k in hi),
              max_negative=sum(k is None or sign(k)<0 for k in lo))
        check(pos<=result["min_positive"]<=result["max_positive"]<=pos+len(missing))
        out["censor"].append(result)
    once={r["id"]:r for r in out["grid1"]}
    for r in rows:
        j=r["id"]
        early=once[j]
        def underlying(p):
            return (p["fast"],p["slow"])
        if underlying(r)==underlying(early)==("ok","ok"):
            continue
        h=replace(BASE,**{name:r[name] for name in DIMENSIONS})
        # Missing pairs and near-clock status changes are refined on common clocks.
        mark=dict(id=j,**{k:r[k] for k in DIMENSIONS})
        for s in (1,4,8,16):
            a=r if s==4 else early if s==1 else pair(h,s)[1]
            endpoints={key:a[key] for key in ("fast","slow","fast_time","slow_time")}
            out["stop_clock"].append(dict(**mark,s=s,**endpoints))
        if underlying(r)==("ok","ok"):
            continue
        # Recreate both ledgers and keep prefix loss to the common last step.
        times=min(r["fast_time"],r["slow_time"])
        common=round(4*times)
        vals={}
        for style,width,start in (("fast",12,24),("slow",60,0)):
            observed=[]
            def check_step(step,n1,K1,d,q,g,W,T,i,r,real_C,*args):
                check(n1>0 and W>=0 and real_C>=0)
                observed.append(d*(1-h.r0*h.b-real_C))
            sol=run_path(h,width,start,120,4,observer=check_step)[0]
            check(len(observed)>=common and sol["status"]==r[style])
            same(fsum(observed),r[style+"_loss"])
            vals[style]=fsum(observed[:common])
        row=dict(**r,common=times,prefix_gap=vals["fast"]-vals["slow"])
        for metric in ("end_n","writeoff"):
            row[metric+"_min"],row[metric+"_max"]=bounds(r,metric,None)
        out["stops"].append(row)
    check(len(out["stops"])==len(missing))


def run(out):
    policy(out)
    censor(out)

