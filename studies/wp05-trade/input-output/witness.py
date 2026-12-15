"""Exact residual envelope for the full-size additional input solves.

With --source path, check the external table row by row. Without that
argument reproduce the bounds from the published integer residual summaries.
"""
import argparse
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from extract import ROOT,YEARS,units,sectors,tim_group,put,render
from fetch import sources
from ledger import Accounts,check,read_csv
from retained import BUNDLES

S=10**38


def ceil(a,b):
    return -(-a//b)


def show(v):
    return f"{v//S}.{v%S:038d}"


def load(year):
    accounts=read_csv(ROOT/"detailed",f"{year}_accounts.csv")
    bundles=read_csv(ROOT/"detailed",f"{year}_bundles.csv")
    check(len(accounts)==len(bundles)==4050 and
          [r["node"] for r in accounts]==[r["node"] for r in bundles],"native witness")
    X=[int(r["out"]) for r in accounts]
    def propose(v,x):
        a,b=Decimal(v).as_integer_ratio()
        check(a>=0 and (x>0 or a==0),"irrelevant node")
        return a*S//(b*x) if x else 0
    trial=[[propose(r[code],x) for r,x in zip(bundles,X)] for code in BUNDLES]
    B=[]
    for kind in BUNDLES:
        def include(name):
            if kind=="domestic":
                return name.startswith("USA_")
            return not name.startswith("USA_") and (kind=="foreign" or name.endswith("_C26"))
        B.append([int(r["sales_to_US_E"]) if include(r["node"]) else 0 for r in bundles])
    return accounts,X,B,trial


def residual(year,source):
    acc,X,B,trial=load(year)
    cols=[int(r["out"])-int(r["va"])-int(r["tls"])-int(r["cost_gap"]) for r in acc]
    check(min(cols)>=0,"column totals")
    one=[ceil(S*z,x) if x else 0 for z,x in zip(cols,X)]
    second=[0]*len(X)
    received=[0]*len(X)
    m=[sum(row) for row in B]
    check(min(m)>0,"bundle weight")
    residuals=[0]*len(B)
    with (source/f"{year}_SML.csv").open(encoding="utf-8-sig") as stream:
        names=stream.readline().split(",")[1:4051]
        check(names==[d["node"] for d in acc],"native ordering")
        D=names.index("USA_C26")
        for i,name in enumerate(names):
            line=stream.readline().split(",",4051)
            check(line[0]==name,"raw witness label")
            z=[units(v) for v in line[1:4051]]
            check(min(z)>=0 and (X[i] or not any(z)),"nonnegative flows")
            check(z[D]==B[0][i]+B[1][i],"US electronics input")
            a,b,c=trial
            r=t=u=0
            w=one[i]
            for j,v in enumerate(z):
                if v:
                    received[j]+=v
                    second[j]+=v*w
                    r+=v*a[j]
                    t+=v*b[j]
                    u+=v*c[j]
            for k,ax in enumerate((r,t,u)):
                residuals[k]+=abs(S*B[k][i]-m[k]*(X[i]*trial[k][i]-ax))
        stream.readline()
        stream.readline()
        output=stream.readline().split(",")
        check(output[0]=="OUT" and [units(v) for v in output[1:4051]]==X,"gross output")
    check(received==cols and all(x>0 or z==0 for x,z in zip(X,received)),"source agreement")
    a1=max(one)
    a2=max(ceil(z,x) for z,x in zip(second,X) if x)
    check(a2<S,"power bound")
    return [[year,code,S,a1,a2,m[k],residuals[k]]
            for k,code in enumerate(BUNDLES)]


def groups(year,fine):
    areas=Accounts.load(year)
    rows=read_csv(ROOT/"detailed",f"{year}_satellite.csv")
    values={(r["area"],r["industry"]):100*int(r["emp_100"])
            for r in rows if r["emp_100"]}
    for name,qty in zip(areas.node,areas.emp):
        if qty is None or name.startswith("MAR_"):
            continue
        a,g=name.split("_")
        if fine and g=="M":
            for (where,code),n in sorted(values.items()):
                if where==a and code!="C26":
                    yield a,code,max(0,n-50),n+50
            continue
        err=50 if g=="E" else 100
        yield a,g,max(0,100*qty-err),100*qty+err


def boundaries(year,records,influence):
    b=Accounts.load(year)
    d=b.node.index("USA_E")
    n=b.emp[d]*100
    pay=b.pay[d]
    lower=20*S*(n-50)//(2*pay+1)
    upper=ceil(20*S*(n+50),2*pay-1)
    acc,X,B,trial=load(year)
    rows=[]
    for k,rec in enumerate(records):
        y,name=rec[:2]
        scale,a1,a2,total,R=map(int,rec[2:])
        check(int(y)==year and name==BUNDLES[k] and scale==S and
              0<a2<S and sum(B[k])==total,"residual record")
        err=ceil((S+a1)*R,(S-a2)*total)
        for fine in (False,True):
            entries=defaultdict(list)
            for i,row in enumerate(acc):
                a,code=row["node"].split("_",1)
                if not X[i]:
                    continue
                group=sectors(code)
                if fine and group=="M":
                    group=tim_group(code)
                radius=ceil(err,X[i])
                lo=max(0,trial[k][i]-radius)
                hi=trial[k][i]+radius
                entries[a,group].append((lo,hi))
                if row["node"]=="USA_C26":
                    leverage=500*(2*pay+1)*hi
            check(0<leverage<S,"viability")
            contribution=defaultdict(int)
            us_upper=world_lower=0
            for a,g,nlo,nhi in groups(year,fine):
                bounds=entries[a,g]
                if not bounds:
                    check(nlo==0,"positive labor without output")
                    continue
                floor=10000*nlo*min(z[0] for z in bounds)
                world_lower+=floor
                contribution[a]+=floor
                if a=="USA":
                    us_upper+=10000*nhi*max(z[1] for z in bounds)
            gamma=ceil(S*upper,world_lower)
            for country,amt in sorted(contribution.items()):
                if country=="USA":
                    continue
                after=world_lower-amt
                target=ceil(S*max(0,upper-after),amt) if amt else None
                influence.append([year,name,"fine" if fine else "pooled",country,show(amt),
                                  show(after),show(target) if target is not None else "",
                                  int(us_upper<lower and after>upper)])
            rows.append([year,name,"fine" if fine else "pooled",show(err),show(leverage),
                         show(us_upper),show(lower),show(upper),show(world_lower),show(gamma),
                         int(us_upper<lower and world_lower>upper)])
    return rows


def generate(source=None,write=False):
    raw=[["year","bundle","S","a1","a2","T","R"]]
    cert=[["year","bundle","partition","order_error_max","feedback_max","US_upper",
           "direct_low","direct_high","ex_MAR_lower","sufficient_share_strictly_above",
           "opposite_at_one"]]
    influence=[["year","bundle","partition","reporter","contribution_low","without_low",
                "share_required_above_if_binding","guarantee_without"]]
    if source is not None:
        sources(source)
    for y in YEARS:
        if source is None:
            records=[list(r.values()) for r in read_csv(ROOT/"detailed","raw_errors.csv")
                     if int(r["year"])==y]
        else:
            records=residual(y,source)
        check(len(records)==3,"missing native witness")
        raw+=records
        cert+=boundaries(y,records,influence)
    put({"raw_errors.csv":render(raw)},ROOT/"detailed",source is not None and write)
    return {"bundle_bounds.csv":render(cert),
            "concentration.csv":render(influence)}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path)
    p.add_argument("--write",action="store_true")
    options=p.parse_args()
    put(generate(options.source,options.write),ROOT/"results",options.write)
    print("native bundle sign checks OK")
