"""Realised all-bank net charge-off and delinquency benchmarks."""
from fractions import Fraction as F
from core import (check, dot, least_squares, load, mean, scores, slope)
from intervals import bands,fit

CLASSES=("res","card","other")
SPLIT=2020*4
EXCEPTIONS=(1999*4+2,2008*4)
HALF=F(1,200)


def label(t):
    return f"{t//4}Q{1+t%4}"


def takeout(X,y):
    return dict(zip(("constant","lagC","lagD","Q2","Q3","Q4"),
                    least_squares(X,y)))


def read_rates(adj):
    rates={}
    for r in load("ffiec"):
        if r["adjustment"]!=adj:
            continue
        y,q=map(int,r["quarter"].split("Q"))
        t=4*y+q-1
        check(label(t)==r["quarter"] and t not in rates)
        if t==4*1991-1:
            check(not r["res_chg"] and not r["res_del"])
            continue
        rates[t]={key:(F(r[key+"_chg"]),F(r[key+"_del"])) for key in CLASSES}
        check(all(d>HALF for c,d in rates[t].values()))
    check(list(rates)==list(range(1991*4,2026*4+3)))
    return rates


def conversion(rates,t,key,precision):
    c=rates[t][key][0]
    d=rates[t-1][key][1]
    return bands(label(t)+"/"+key,c-precision,c+precision,
                 4*(d-precision),4*(d+precision))


def support(dates,ex,w):
    return [t for t in dates if not ex or not any(t-w<=v<=t for v in EXCEPTIONS)]


def segments(targets):
    return (("full",targets),("train",[t for t in targets if t<SPLIT]),
            ("test",[t for t in targets if t>=SPLIT]))


def age_panel(out,rates,adj):
    dates=list(rates)
    for t in dates[1:]:
        lines=[]
        for key in CLASSES:
            c=rates[t][key][0]
            d=rates[t-1][key][1]
            entry=conversion(rates,t,key,HALF)
            lines+=entry
            out["conversion"].append(dict(adjustment=adj,quarter=label(t),
                asset=key,annual=c,lagged=d,coefficient=c/(4*d),**fit(entry)))
        out["quarterly_common"].append(dict(adjustment=adj,quarter=label(t),**fit(lines)))
    for exclusion in (0,1):
        for sample,ts in segments(support(dates[1:],exclusion,1)):
            for group in (*CLASSES,"all"):
                keys=CLASSES if group=="all" else (group,)
                for e in (F(0),HALF):
                    lines=[row for key in keys for t in ts
                           for row in conversion(rates,t,key,e)]
                    out["constant"].append(dict(adjustment=adj,omit=exclusion,
                        sample=sample,asset=group,n=len(ts)*len(keys),half_unit=e,
                        **fit(lines)))
    for first in (2007*4+3,2019*4+3):
        ts=range(first,first+9)
        for group in CLASSES:
            c=[rates[t][group][0] for t in ts]
            d=[rates[t][group][1] for t in ts]
            out["episodes"].append(dict(adjustment=adj,start=label(first),
                end=label(first+8),asset=group,sum_quarter_rates=sum(c)/4,
                low_c=min(c),high_c=max(c),low_d=min(d),high_d=max(d)))


def prediction(out,rates,adj,exclusion):
    dates=support(list(rates)[4:],exclusion,4)
    train=[t for t in dates if t<SPLIT]
    target=[t for t in dates if t>=SPLIT]
    check(max(train)<min(target))
    common=dict(adjustment=adj,omit=exclusion)
    def pair(t,k):
        return float(rates[t][k][0]),float(rates[t][k][1])
    def features(t,k):
        return (1.,*pair(t-1,k),*(int(t%4==j) for j in (1,2,3)))
    def coefficients(keys):
        x=[4*pair(t-1,k)[1] for k in keys for t in train]
        y=[pair(t,k)[0] for k in keys for t in train]
        return slope(x,y)
    pooled=coefficients(CLASSES)
    for k in CLASSES:
        slopes=coefficients([k])
        beta=takeout([features(t,k) for t in train],[pair(t,k)[0] for t in train])
        out["coefficients"].append(dict(**common,asset=k,n=len(train),common=pooled,
                                        separate=slopes,**beta))
        raw={}
        for t in target:
            lags=[pair(t-j,k)[0] for j in range(1,5)]
            d=pair(t-1,k)[1]
            row=dict(last=lags[0],year=lags[3],four=mean(lags),common=4*d*pooled,
                     separate=4*d*slopes,dynamic=dot(features(t,k),tuple(beta.values())))
            out["predictions"].append(dict(**common,asset=k,quarter=label(t),
                                           annual=pair(t,k)[0],**row))
            raw[t]=row
        for period,obs in (("test",target),("2020_21",[t for t in target if t<2022*4]),
                          ("2022_on",[t for t in target if t>=2022*4])):
            for rule in raw[obs[0]]:
                score=scores([pair(t,k)[0] for t in obs],[raw[t][rule] for t in obs])
                out["forecast_scores"].append(dict(**common,period=period,
                    asset=k,rule=rule,**score))


def run(out):
    for adj in ("NSA","SA"):
        rates=read_rates(adj)
        age_panel(out,rates,adj)
        for v in (0,1):
            prediction(out,rates,adj,v)

