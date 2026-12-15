"""Match the design-only implementation to selected chapter output.

Post-disclosure modules also check the pulse grid, refinement, timing and
contract variants. No chapter code is read or imported by this verifier.
"""
from __future__ import annotations

import argparse
from dataclasses import replace
from itertools import product
from math import expm1, sinh
from pathlib import Path
import sys

from reconstruct import (REF,CASES,CORNER_KEYS,CORNER_VALUES,benchmark,coefficients,
                         perron,simulate)
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from comparison import index,rows,bundle,verify

TAGS=dict(favorable="supply")
KINDS=dict(equity="capital",owner="deposits")
KEYS=dict(loss="loss",peak="peak_gap",surviving="end_n",principal="writeoff")
AXES=dict(P="P0",investment="invest",pi="price",margin="m")
SCHEDULES=dict(fast=12,slow=60)
CORNERS={format(i,"09b"):dict(zip(CORNER_KEYS,v))
         for i,v in enumerate(product(*CORNER_VALUES))}


def settings(name):
    return CASES[dict(supply="favorable").get(name,name)]


def measures(v,s,p=REF,years=10):
    # Exact integral over constant flow = midpoint * sinh(x)/x, x=.03d/2.
    x=.03/(24*s)
    a=1-p.foreign
    f=p.foreign
    return dict(loss=v["loss"],peak_gap=v["peak"],end_n=v["surviving"],
        writeoff=v["principal"],discount=v["disc_loss"]*x/sinh(x),
        wage_loss=years-v["wages"],end_gap=v["shortfall"],min_ratio=v["lowest_capital_ratio"],
        end_J=v["debt"],interest=v["coupons"],
        end_imbalance=a*v["foreign_deposits"]-f*v["home_deposits"])


def full(v,s,p=REF,years=10):
    return dict(**measures(v,s,p,years),peak_r=v["peak_rate"],peak_T=v["peak_transfer"],
             end_K=v["end_equity"],end_DH=v["home_deposits"],end_DF=v["foreign_deposits"],
             end_DW=v["worker_deposits"],area=v["pressure_area"],overhang=v["adjustment_area"],
             real_owner=v["owner_real"],resale=v["sale_value"],distributions=v["distributions"],
             settlements=1-v["surviving"],calls=v["subscriptions"],transfers=v["debt"])


def status(v):
    return KINDS.get(v["status"],v["status"])


def time(v):
    return v["completed"] if status(v)=="ok" else v["attempted"]


def conversion(record):
    return {k:(v if not v or k in ("case","status") else float(v)) for k,v in record.items()}


def gap_check(check,record,pair,s,p=REF,years=10):
    a,b=pair
    check.check(record,dict(fast=status(a),slow=status(b),fast_time=time(a),slow_time=time(b)))
    if status(a)==status(b)=="ok":
        av,bv=(measures(v,s,p,years) for v in pair)
        check.check(record,{k:av[k]-bv[k] for k in av})
    else:
        for name in KEYS.values():
            check.exact("",record[name])


def initial(build,report):
    a=HERE/"first"
    named={(TAGS.get(r["case"],r["case"]),int(r["s"]),int(r["duration"])):conversion(r)
           for r in rows(a,"named")}
    assert len(named)==40
    for t in rows(build,"main"):
        k=t["case"],4,SCHEDULES[t["style"]]
        v=named[k]
        c=report["main"].row(k)
        c.check(t,dict(status=status(v),observed=time(v),width=k[2]))
        assert status(v)=="ok",k
        c.check(t,full(v,4))
        c.num(float(t["end_VH"])+float(t["end_VF"]),v["durable"],1.1e-10)
    for t in rows(build,"frequency"):
        s=int(t["s"])
        pair=[named[t["case"],s,d] for d in SCHEDULES.values()]
        gap_check(report["frequency"].row((t["case"],s)),t,pair,s)
    monthly=index(rows(a,"monthly"),"case","duration","month")
    for case in ("reference","fragile"):
        for t in rows(build,"monthly_"+case):
            k=case,str(SCHEDULES[t["style"]]),str(int(float(t["month"])))
            v=conversion(monthly.pop(k))
            c=report["monthly_"+case].row(k)
            c.exact(t["status"],"ok")
            c.check(t,dict(n=v["surviving"],cum_loss=v["loss"],K=v["capital"],
                            J=v["J"],gap=v["shortfall"],ratio=.10-v["gap"],
                            DW=v["worker_claims"],DH=v["domestic"],DF=v["foreign"],
                            writeoff=v["principal"]))
            c.num(float(t["VH"])+float(t["VF"]),v["real_stock"],1.1e-10)
    assert not monthly
    for s in (1,4):
        name="grid"+str(s)
        table=index(rows(build,name),"id")
        for r in rows(a,"corners"+str(s)):
            tag=format(int(r["index"])-1,"09b")
            t=table.pop((tag,))
            c=report[name].row(tag)
            c.exact(t["policy"],r["policy"])
            for key in CORNER_KEYS:
                if key!="policy":
                    c.num(t[AXES.get(key,key)],r[key])
            for arm in SCHEDULES:
                st=r[arm+"_status"]
                c.exact(t[arm],KINDS.get(st,st))
                c.num(t[arm+"_time"],120 if st=="ok" else r[arm+"_failure"])
                if st=="ok":
                    for local,base in KEYS.items():
                        c.num(t[arm+"_"+base],r[arm+"_"+local])
            for local,base in KEYS.items():
                if r["done"]=="1":
                    c.num(t[base],r["difference_"+local])
                else:
                    c.exact(t[base],"")
        assert not table


def variants(h,name):
    # Parameter remapping after disclosure. Baseline subtraction cancels in
    # the paired contrasts for non-zero starting equity.
    if name.split("_")[0] in ("fixed","tight","ease"):
        policy,contract=name.split("_")
        return replace(h,policy=policy,beta=float(contract!="locked"),
                      rho=.50*int(contract=="reset")),0
    options=dict(no_transfer=dict(transfer=0),room=dict(limit=10),stable_house=dict(vx=0,vw=0,vq=0),
        no_settlement=dict(mu=0),quadratic=dict(smooth=True),underwater=dict(gated=True),
        low_rent=dict(rent_scale=.75),high_rent=dict(rent_scale=1.25),recap=dict(recap=True),
        wealth=dict(wealth=.2),real_owner=dict(epsilon=0),elastic=dict(epsilon=1.5),
        domestic=dict(foreign=0),retain=dict(local_foreign=1),remit=dict(local_foreign=0),
        no_price=dict(pi=0),no_investment=dict(investment=0),below={},above={})
    return replace(h,**options[name]),dict(below=.01,above=-.01).get(name,0.)


def variants_check(build,report):
    records=index(rows(build,"contracts"),"case","variant","style")
    for t in rows(build,"contract_grid"):
        name=t["variant"]
        s=int(t["s"])
        p,g=variants(settings(t["case"]),name)
        pair=[simulate(p,s,d,(60-d)//2,g0=g) for d in (12,60)]
        key=t["case"],name
        c=report["paired contracts"].row((*key,s))
        gap_check(c,t,pair,s,p)
        if s==4:
            for style,v in zip(SCHEDULES,pair):
                q=records.pop((*key,style))
                k=report["single contracts"].row((*key,style))
                k.check(q,dict(status=status(v),observed=time(v)))
                if status(v)=="ok":
                    res=full(v,s,p)
                    if g:
                        res["base_loss"]=res.pop("loss")
                        del res["discount"]
                    k.check(q,res)
    assert not records
    for t in rows(build,"refined"):
        p=replace(REF,**CORNERS[t["id"]])
        s=int(t["s"])
        pair=[simulate(p,s,d,(60-d)//2) for d in (12,60)]
        gap_check(report["clock follow-up"].row((s,t["id"])),t,pair,s,p)
    for t in rows(build,"timing_gap"):
        short,long=sorted((60,int(t["duration"])))
        early={"early":0,"center":(long-short)//2,"late":long-short}[t["alignment"]]
        total=long+60
        pair=[simulate(REF,4,d,b,total) for d,b in ((short,early),(long,0))]
        gap_check(report["timing"].row((short,long,early)),t,pair,4,REF,total/12)


def pulse_check(build,report):
    ids=("mode","s","ratio","pulse","n0")
    events=index(rows(build,"pulse_dates"),*ids,"months")
    for r in rows(build,"pulses"):
        cases=tuple(r[k] for k in ids)
        mode,s,ratio,n0=r["mode"],int(r["s"]),float(r["ratio"]),float(r["n0"])
        p=benchmark(margin=.006 if mode=="earnings" else 0,smooth=mode=="smooth")
        d=1/(12*s)
        _,_,h=coefficients(p,s,n0)
        chi=p.alpha/(1-p.alpha)*p.b
        mu0=(p.rho-p.rate)/(p.rho*h*(p.b+chi*n0))
        p=replace(p,mu=mu0*ratio)
        a,b,_=coefficients(p,s,n0)
        if mode=="earnings":
            a=b=0
        root=perron(a,b,s)
        c=report["pulse coefficients"].row(cases)
        c.check(r,dict(A=h,mu_critical=mu0,mu=p.mu,a=a,c=b,root=root,annual=root**(12*s)))
        n=n0
        peak=g=z=float(r["pulse"])
        wages=[0.]*s
        projections=[0.]*s
        stop="horizon"
        for j in range(120*12*s):
            # Work in differences to preserve small pulses when r is close
            # to r0. Numerical recurrence follows our signed-shortfall form.
            rate=p.rho*g
            strain=p.b*rate+wages[j%s]
            hazard=p.mu*(strain*strain/.05 if p.smooth else strain)
            q=-expm1(-d*hazard)
            n*=1-q
            wages[j%s]=n*chi*rate
            next_z=a*z+b*projections[j%s]
            projections[j%s]=z
            z=next_z
            H=(1+d*p.rate)*g-d*(p.margin+rate)+q*(h+d*rate)
            g=max(H,0.)/(1-q)
            peak=max(peak,g)
            if g>=.02 or n<1e-12:
                stop="cutoff" if g>=.02 else "book"
            months=(j+1)/s
            if stop!="horizon" or months in (1,3,6,12,24,60):
                data=events.pop((*cases,f"{months:.10f}"))
                report["pulse dates"].row((cases,months)).check(
                      data,dict(n=n,g=g,linear=z,gap_difference=g-z))
            if stop!="horizon":
                break
        report["pulse nonlinear"].row(cases).check(
             r,dict(peak=peak,final=g,exit_share=n0-n,months=months,status=stop))
    assert not events


def main(chapter,save=False):
    data=chapter/("results" if (chapter/"results/main.csv").is_file() else "build")
    checks=bundle()
    initial(data,checks)
    pulse_check(data,checks)
    variants_check(data,checks)
    verify(HERE/"comparison.csv",checks,save)


if __name__=="__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    parser=argparse.ArgumentParser()
    parser.add_argument("--chapter",type=Path,default=HERE.parents[1])
    parser.add_argument("--save",action="store_true")
    args=parser.parse_args()
    main(args.chapter,args.save)
