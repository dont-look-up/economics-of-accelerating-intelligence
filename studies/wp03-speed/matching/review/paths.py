"""Compute independent dynamic schedules and compare with the sealed records."""
from __future__ import annotations
from itertools import combinations
import argparse
import csv
from hashlib import sha256
from math import isfinite
from pathlib import Path
from tempfile import TemporaryDirectory

import tests
from field import B,D,H,CASES,DURATIONS,EPOCH,NAMES,DEADBAND,integrate
from limits import exact,fixed,full

HERE=Path(__file__).resolve().parent


def print_value(x):
    return format(x,".15g") if isinstance(x,float) else str(x)


def table(root,name,rows):
    with (root/(name+".csv")).open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(rows[0])
        for row in rows:
            assert tuple(row)==tuple(rows[0])
            writer.writerow([print_value(v) for v in row.values()])


def deviations(left,right,group,which=None):
    keys=list(left[group]) if which is None else which
    return max(abs(left[group][k]-right[group][k]) for k in keys)


def convergence(left,right):
    return dict(d_life=deviations(left,right,"lifetime"),
                d_details=deviations(left,right,"detail"),
                d_60=deviations(left,right,"month60"),
                d_end=deviations(left,right,"end"),
                d_peak=deviations(left,right,"extremes",
                     [k+"_"+x for x in NAMES for k in ("max","min")]),
                d_peak_date=deviations(left,right,"extremes",["max_date_"+x for x in NAMES]))


def benchmark(row,case,duration):
    if case=="fixed":
        goal=full(duration)
        day=fixed
    else:
        goal=dict(total=D/H,ordinary=0.,exposed=D/H)
        day=exact
    errors=[]
    for name,reference in (("lifetime",goal),("month60",day(duration,EPOCH)),
                           ("end",day(duration,duration))):
        errors.append(max(abs(row[name][x]-v) for x,v in reference.items()))
    assert max(errors)<1e-9,errors
    return dict(life_ref=goal["total"],ordinary_ref=goal["ordinary"],exposed_ref=goal["exposed"],
                err_life=errors[0],err_60=errors[1],err_end=errors[2])


def compare(p,a,b):
    def delta(k,j):
        return a[k][j]-b[k][j]
    val={j:delta("lifetime",j) for j in NAMES}
    val.update({"peak_"+j:delta("extremes","max_"+j) for j in NAMES})
    val.update({"date60_"+j:delta("month60",j) for j in NAMES})
    sign=lambda x:int(x>DEADBAND)-int(x< -DEADBAND)
    flags={"sign_"+k:sign(v) for k,v in val.items()}
    components=dict(
        repeats=2*delta("detail","repeats")/H/(1+p.beta),
        congestion=delta("detail","wedge")/(1+p.beta),
        recruitment=-p.rho*delta("detail","convex")/(1+p.beta),
        composition=delta("detail","composition"))
    regular=dict(impulse=delta("detail","impulse"),dispersion=-delta("detail","penalty"))
    assert abs(val["total"]-sum(components.values()))<4e-10
    assert abs(val["ordinary"]-sum(regular.values()))<4e-10
    return {**val,**flags,**components,**regular}


def compute(root):
    outputs={key:[] for key in ("lifetime","month60","end","extremes","detail","numerical",
                                "analytical","contrasts")}
    for name,p in CASES.items():
        results={}
        for t in DURATIONS:
            n=16
            a=integrate(p,t,n//2)
            b=integrate(p,t,n)
            test=convergence(a,b)
            while max(q for k,q in test.items() if k!="d_peak_date")>=1e-9:
                n*=2
                assert n<=128
                a,b=b,integrate(p,t,n)
                test=convergence(a,b)
            b["numerical"].update(substeps=n,**test)
            results[t]=b
            for tag,data in b.items():
                outputs[tag].append(dict(case=name,T=t,**data))
            if name in ("fixed","exact"):
                outputs["analytical"].append(dict(case=name,T=t,**benchmark(b,name,t)))
        for fast,slow in combinations(DURATIONS,2):
            out=compare(p,results[fast],results[slow])
            outputs["contrasts"].append(dict(case=name,fast=fast,slow=slow,**out))
    for name,rows in outputs.items():
        table(root,name,rows)


def replay():
    for line in (HERE/"FIRST.sha256").read_text(encoding="utf-8").splitlines():
        digest,name=line.split(maxsplit=1)
        assert sha256((HERE/name).read_bytes()).hexdigest()==digest,name
    count=0
    maxerr=0.
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        compute(root)
        for path in sorted((HERE/"first").glob("*.csv")):
            with path.open(newline="") as left,(root/path.name).open(newline="") as right:
                for idx,(a,b) in enumerate(zip(csv.reader(left),csv.reader(right),strict=True)):
                    if idx==0:
                        keys=a
                        assert a==b
                        continue
                    count+=1
                    for l,r,k in zip(a,b,keys,strict=True):
                        if l==r:
                            continue
                        assert k not in ("case","T","fast","slow","substeps") and not k.startswith("sign_")
                        err=abs(float(l)-float(r))
                        assert isfinite(err) and err<=1e-10,(path,idx,k,l,r)
                        maxerr=max(maxerr,err)
    print("Independent dynamic reconstruction",count,"rows, largest host difference",maxerr)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use Python with assertions")
    p=argparse.ArgumentParser()
    p.add_argument("--save",type=Path)
    args=p.parse_args()
    tests.run()
    if args.save:
        args.save.mkdir(exist_ok=False)
        compute(args.save)
    else:
        replay()
