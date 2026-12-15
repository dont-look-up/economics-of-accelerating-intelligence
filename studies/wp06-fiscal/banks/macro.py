"""Exploratory aggregate labour and house-price signals, never borrower probabilities."""
from collections import defaultdict
from fractions import Fraction
from itertools import product
from math import fsum
from core import check,load,mean,same,least_squares,dot,scores
from history import read_rates, CLASSES, SPLIT, label

Y0=4*1990
FIRST=4*1992
BEGIN=4*2007
LAST=4*2026+2
SPECS={"credit":(),"labour":("du",),"price":("h",),
       "both":("du","h"),"interaction":("du","h","product")}
PERIODS={"all":(BEGIN,LAST),"2007_12":(BEGIN,2012*4+3),
         "2013_19":(2013*4,SPLIT-1),"2020_21":(SPLIT,2022*4-1),"2022_on":(2022*4,LAST)}


def agency(partial):
    U,P={},{}
    data=load("macro")
    check(len(data)==LAST-Y0+1)
    for t,r in enumerate(data,Y0):
        check(label(t)==r["quarter"])
        P[t]=Fraction(r["us_at_index"])
        values=[r["unemployment_month"+str(k)] for k in range(1,4)]
        monthly=[Fraction(x) for x in values if x]
        check((len(monthly)==3) if t!=4*2025+3 else (not values[0] and len(monthly)==2))
        check(P[t]>0 and min(monthly)>0)
        if partial or len(monthly)==3:
            U[t]=sum(monthly)/len(monthly)
    return U,P


def signals(partial,delay):
    U,P=agency(partial)
    delta={}
    for t in range(FIRST,LAST+1):
        j=t-1-delay
        if j in U and j-4 in U and j-5 in P:
            du=U[j]-U[j-4]
            h=100*(P[j-1]/P[j-5]-1)
            delta[t]=dict(du=float(du),h=float(h),product=float(du*h))
    return delta


def model(data,x,asset,begin,scheme,context,out):
    keys=["intercept","lagC","lagD","Q2","Q3","Q4"]
    C={t:float(v[asset][0]) for t,v in data.items()}
    D={t:float(v[asset][1]) for t,v in data.items()}
    dates=list(x)
    forecast=[t for t in dates if t>=begin]
    y={t:dict(annual=C[t],carry=C[t-1]) for t in forecast}
    for method,extra in SPECS.items():
        rows={t:(1.,C[t-1],D[t-1],*(int(t%4==j) for j in (1,2,3)),*(x[t][k] for k in extra))
                 for t in dates}
        coef=None
        for t in forecast:
            if coef is None or scheme=="expanding":
                dates0=[u for u in dates if u<t]
                check(max(dates0)<t)
                coef=least_squares([rows[u] for u in dates0],[C[u] for u in dates0])
                if t in (begin,SPLIT,LAST):
                    out["macro_coefficients"].append(dict(**context,asset=asset,rule=method,
                        first=label(min(dates0)),end=label(max(dates0)),target=label(t),n=len(dates0),
                        **dict(zip(keys+list(extra),coef))))
            y[t][method]=dot(coef,rows[t])
    return y


def report(allpred,context,out):
    common=list(allpred[CLASSES[0]])
    check(all(list(rows)==common for rows in allpred.values()))
    for p,(a,b) in PERIODS.items():
        dates=[t for t in common if a<=t<=b]
        if not dates:
            continue
        for assets in ("all",*CLASSES):
            selected=CLASSES if assets=="all" else (assets,)
            records=[allpred[k][t] for k in selected for t in dates]
            y=[x["annual"] for x in records]
            contrasts={}
            for reg in ("carry",*SPECS):
                metric=scores(y,[x[reg] for x in records])
                contrasts[reg]=metric["mae"]
                out["macro_scores"].append(dict(**context,period=p,asset=assets,rule=reg,**metric))
            if p!="all":
                continue
            for reg in ("carry","labour","price","both","interaction"):
                changes={t:mean(abs(allpred[k][t][reg]-allpred[k][t]["annual"])
                               -abs(allpred[k][t]["credit"]-allpred[k][t]["annual"])
                             for k in selected) for t in dates}
                raw=mean(changes.values())
                same(raw,contrasts[reg]-contrasts["credit"])
                # Four calendar quarters, including dates without a target.
                windows=[(mean(v for t,v in changes.items() if not j<=t<=j+3),j)
                         for j in range(min(dates),max(dates)-2)]
                lo,i=min(windows)
                hi,j=max(windows)
                out["macro_deletion"].append(dict(**context,asset=assets,rule=reg,
                      change=raw,min_delete=lo,min_start=label(i),
                      max_delete=hi,max_start=label(j),blocks=len(windows)))


def run(out):
    for adjustment in ("NSA","SA"):
        data=read_rates(adjustment)
        for partial,delay,(scheme,begin) in product((0,1),(0,1),
                                               (("expanding",BEGIN),("fixed",SPLIT))):
            context=dict(adjustment=adjustment,partial=partial,delay=delay,scheme=scheme)
            x=signals(partial,delay)
            allpred={}
            for k in CLASSES:
                y=model(data,x,k,begin,scheme,context,out)
                allpred[k]=y
                for t,r in y.items():
                    out["macro_"+adjustment.lower()].append(dict(**context,asset=k,
                             quarter=label(t),du=x[t]["du"],h=x[t]["h"],**r))
            report(allpred,context,out)

