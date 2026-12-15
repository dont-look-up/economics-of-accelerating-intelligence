"""Frozen, separate WP06-B numerical experiment. No chapter code is imported."""
from __future__ import annotations
import argparse
import csv
from dataclasses import replace
from hashlib import sha256
from itertools import product
from math import exp, log
from pathlib import Path
from tempfile import TemporaryDirectory

import test_model
from reconstruct import (REF, CASES, CORNER_KEYS, CORNER_VALUES, benchmark, coefficients,
                         critical_price, local, perron, simulate)

HERE=Path(__file__).resolve().parent
POINTS=(1,2,4,8,16)
OUTCOMES=("loss","peak","surviving","principal")


def fmt(x):
    return f"{x:.12f}" if isinstance(x,float) else str(x)


def write(path,name,rows):
    assert rows and all(tuple(t)==tuple(rows[0]) for t in rows)
    with (path/(name+".csv")).open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(rows[0].keys())
        w.writerows([[fmt(v) for v in t.values()] for t in rows])


def capital_path(p,s,n,g,years):
    old=[0.]*s
    peak=g
    last=0
    reached=None
    n_min=n
    seen="ok"
    for j in range(years*12*s):
        n1,g1,w=local(p,s,n,g,old[j%s])
        if g1>=p.k or n1<1e-12:
            seen="equity" if g1>=p.k else "book"
            reached=(j+1)/s
            break
        peak=max(peak,g1)
        n_min=min(n_min,n1)
        old[j%s]=w
        n,g=n1,g1
        last=j+1
        if g==0 and max(old)==0:
            last=years*12*s
            break
    return dict(status=seen,first_failure_month=reached if reached else "",
                last_month=last/s,peak_gap=peak,last_gap=g,terminal_n=n,
                runoff=n_min)


def local_checks(path):
    out=[]
    for s in (1,4,16):
        for n in (1.,.8):
            p=benchmark()
            neutral=critical_price(p,s,n)
            for case,p0 in (("primary",p),("softer",benchmark(1.35)),
                    ("equality",benchmark(neutral)),("stable",benchmark(1.46)),
                    ("smooth",benchmark(smooth=True)),("surplus",benchmark(margin=.006))):
                a,b,h=coefficients(p0,s,n)
                root=perron(a,b,s)
                for g in (1e-4,1e-6,1e-8):
                    years=500 if s<=4 else 120
                    values=capital_path(p0,s,n,g,years)
                    values["runoff"]=n-values["terminal_n"]
                    out.append(dict(case=case,s=s,n=n,g=g,years=years,P0=p0.P,
                         h=h,linear_current=a if not p0.margin else "",
                         linear_lag=b if not p0.margin else "",
                         rho=root if not p0.margin else "",
                         annual_log=12*s*log(root) if not p0.margin else "",**values))
    write(path,"local",out)


def named(path):
    out=[]
    trajectories=[]
    for tag,params in CASES.items():
        for s in POINTS:
            for duration,start in ((12,24),(60,0)):
                key=dict(case=tag,s=s,duration=duration)
                trace=[]
                v=simulate(params,s,duration,start,snapshots=trace)
                out.append(dict(**key,**v))
                if tag in ("reference","fragile") and s==4:
                    trajectories.extend(dict(**key,**state) for state in trace)
    write(path,"named",out)
    write(path,"monthly",trajectories)


def grid(path):
    for s in (1,4):
        rows=[]
        for j,settings in enumerate(product(*CORNER_VALUES),1):
            opts=dict(zip(CORNER_KEYS,settings))
            p=replace(REF,**opts)
            left=simulate(p,s,12,24)
            right=simulate(p,s,60,0)
            done=left["status"]==right["status"]=="ok"
            row=dict(index=j,s=s,**opts,done=int(done))
            for prefix,v in (("fast",left),("slow",right)):
                row[prefix+"_status"]=v["status"]
                row[prefix+"_failure"]=v["attempted"]
                row[prefix+"_max_residual"]=v["max_identity"]
                for field in OUTCOMES:
                    row[prefix+"_"+field]=v[field] if v["status"]=="ok" else ""
            for key in OUTCOMES:
                row["difference_"+key]=left[key]-right[key] if done else ""
            rows.append(row)
        assert len(rows)==512
        write(path,"corners"+str(s),rows)


def compute(path):
    test_model.run()
    named(path)
    local_checks(path)
    grid(path)


def replay():
    for line in (HERE/"MODEL-FIRST.sha256").read_text().splitlines():
        code,name=line.split(maxsplit=1)
        assert sha256((HERE/name).read_bytes()).hexdigest()==code, name
    with TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        compute(tmp)
        count=0
        largest=0.
        for path in sorted((HERE/"first").glob("*.csv")):
            with path.open() as a,(tmp/path.name).open() as b:
                for i,(x,y) in enumerate(zip(csv.reader(a),csv.reader(b),strict=True),1):
                    for l,r in zip(x,y,strict=True):
                        if l==r:
                            continue
                        assert "." in l and "." in r,(path,i,l,r)
                        delta=abs(float(l)-float(r))
                        assert delta<=1e-10,(path,i,l,r)
                        largest=max(largest,delta)
                    count+=int(i>1)
        print("Independent model check",count,"rows, max deviation",largest)


if __name__=="__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    p=argparse.ArgumentParser()
    p.add_argument("--save", type=Path)
    args=p.parse_args()
    if args.save:
        args.save.mkdir(exist_ok=False)
        compute(args.save)
    else:
        replay()
