"""Separate month alignment, exact Chebyshev experiments and source checks."""
from __future__ import annotations

import argparse
import csv
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from record import HERE,audit
from shape import CLASSES,Point,Q,cap_bounds,solve,verify

DATES=(("2001-01","2007-12"),("2008-01","2019-12"),("2020-01","2021-12"),
       ("2022-01","2025-09"),("2025-12","2026-11"))
WINDOWS={"full":("2001-01","2026-11"),**{a+"_"+b:(a,b) for a,b in DATES}}


def datekey(label):
    yr,mo=map(int,label.split("-"))
    assert 1<=mo<=12
    return yr*12+mo-1


def stamp(t):
    return f"{t//12:04d}-{1+t%12:02d}"


def csvfile(path):
    with path.open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))


def index(path):
    rows=csvfile(path)
    table={datekey(r["month"]):r for r in rows}
    assert len(table)==len(rows)
    return table


def writer(folder,name,rows):
    assert rows
    with (folder/(name+".csv")).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def available(row,variables):
    return bool(row) and all(row[k] not in (".","") for k in variables)


def point(dt,counts,v,den,corner=0):
    # corner = +1 favors a high fitted response at a low tightness.
    ue,uu,un=counts
    y=Q(2*ue+corner,2*(ue+uu+un)-corner)
    x=Q(2*v-corner,2*den+3*corner)
    return Point(dt,x,y)


def join(root):
    job=index(root/"jolts.csv")
    path=root/"../../calendar/data"
    meta=csvfile(path/"manifest.csv")
    assert {r["cell"] for r in meta}=={x+y for x in "EUN" for y in "EUN"}
    assert {(r["adjustment"],r["frequency"],r["units"]) for r in meta}=={
        ("Seasonally Adjusted","Monthly","Thousands of Persons")}
    flows=index(path/"flows.csv")
    before="UE","UU","UN"
    after="EU","UU","NU"
    period=range(min(job)+1,max(flows)+1)
    audit_rows=[]
    states={}
    for t in period:
        target,base,prior=flows.get(t),flows.get(t-1),job.get(t-1)
        failures=[]
        if not available(target,before):
            failures.append("current-origin")
        if not available(base,after):
            failures.append("lag-destination")
        if not available(prior,["JTSJOL"]):
            failures.append("lag-vacancies")
        now=stamp(t)
        item=dict(month=now,lag=stamp(t-1),excluded="+".join(failures),
                  p="",tightness="",origin_minus_lag_thousands="",origin_x="")
        if not failures:
            counts=tuple(int(target[k]) for k in before)
            u=sum(int(base[k]) for k in after)
            v=int(prior["JTSJOL"])
            assert min(*counts,u,v)>0
            low,ordinary,high=(point(now,counts,v,u,z) for z in (-1,0,1))
            alt=point(now,counts,v,sum(counts))
            assert low.y<ordinary.y<high.y and low.x>ordinary.x>high.x
            item.update(p=ordinary.y,tightness=ordinary.x,
                        origin_minus_lag_thousands=sum(counts)-u,origin_x=alt.x)
            states[now]=(ordinary,low,high,alt)
        audit_rows.append(item)
    assert set(states)=={z["month"] for z in audit_rows if not z["excluded"]}
    return states,audit_rows


def decimal(value):
    return f"{float(value):.12f}"


def experiment(folder,path):
    audit(path)
    raw,joined=join(path)
    writer(folder,"calendar",joined)
    radii=[]
    certs=[]
    fits=[]
    omissions=[]
    limits=[]
    gaps=[]
    for name,(left,right) in WINDOWS.items():
        labels=[dt for dt in raw if left<=dt<=right]
        assert len(labels)==sum(left<=r["month"]<=right and not r["excluded"] for r in joined)
        actual,lo,hi,alternate=map(list,zip(*(raw[d] for d in labels)))
        base=dict(window=name,n=len(labels))
        variant={"central":(actual,actual),"display_lower":(lo,hi),
                 "display_upper":(hi,lo),"origin":(alternate,alternate)}
        runs={}
        for label,(support,targets) in variant.items():
            result=solve(support,targets)
            values=verify(support,targets,result)
            runs[label]=result
            if label=="central":
                center=values
            for law,c in result.items():
                certs.append(dict(**base,variant=label,law=law,kind=c.kind,at=c.at,
                            support1=c.left,support2=c.right,exact=c.error,error=decimal(c.error)))
        differences={r["month"]:r["origin_minus_lag_thousands"] for r in joined if r["month"] in labels}
        m=max(differences,key=lambda t:abs(differences[t]))
        rel={p.time:abs(p.x/q.x-1) for p,q in zip(actual,alternate,strict=True)}
        rr=max(rel,key=rel.get)
        gaps.append(dict(**base,mismatches=sum(v!=0 for v in differences.values()),
            mean_absolute_thousands=decimal(Q(sum(map(abs,differences.values())),len(labels))),
            max_abs_month=m,signed_thousands=differences[m],max_relative_month=rr,
            max_abs_relative=decimal(rel[rr])))
        for v in actual:
            fits.append(dict(window=name,month=v.time,p=v.y,x=v.x,
                        **{k:center[k][v.time] for k in CLASSES}))
        e=runs["central"]["cap"].error
        a,b,upper_a,upper_b=cap_bounds(actual,actual,e)
        limits.append(dict(**base,min_a=a,min_b=b,max_a=upper_a,
                       max_b=upper_b if upper_b is not None else "infinite"))
        cache={}
        for k in CLASSES:
            cert=runs["central"][k]
            e=cert.error
            assert max(abs(center[k][z.time]-z.y) for z in actual)==e
            lower=runs["display_lower"][k].error
            upper=runs["display_upper"][k].error
            other=runs["origin"][k].error
            assert lower<=e<=upper
            best=e
            removed=""
            for dt in sorted({cert.at,cert.left,cert.right}-{""}):
                if dt not in cache:
                    leave=[w for w in actual if w.time!=dt]
                    out=solve(leave)
                    verify(leave,leave,out)
                    cache[dt]=out
                after=cache[dt][k].error
                assert after<=e
                omissions.append(dict(**base,law=k,omitted=dt,new_exact=after,new_error=decimal(after)))
                if after<best:
                    best,removed=after,dt
            radii.append(dict(**base,law=k,exact=e,probability=decimal(e),pp=decimal(100*e),
                     zero_fit=int(not e),display_lower=decimal(lower),display_upper=decimal(upper),
                     using_origin=decimal(other),best_delete=removed,best_after=decimal(best)))
    for title,data in (("radii",radii),("certificates",certs),("fits",fits),("limits",limits),
                       ("deletions",omissions),("denominators",gaps)):
        writer(folder,title,data)


def replay(folder):
    import tests
    tests.run()
    for line in (HERE/"FIRST.sha256").read_text(encoding="utf-8").splitlines():
        digest,key=line.split(maxsplit=1)
        assert sha256((HERE/key).read_bytes()).hexdigest()==digest,key
    with TemporaryDirectory() as tmp:
        dest=Path(tmp)
        experiment(dest,folder)
        expected={p.name:p.read_bytes() for p in (HERE/"first").glob("*.csv")}
        replayed={p.name:p.read_bytes() for p in dest.glob("*.csv")}
        assert expected==replayed
        print("Exact matching replay",len(expected),"tables",sum(v.count(b"\n")-1 for v in expected.values()),"rows")


if __name__=="__main__":
    if not __debug__:
        raise ValueError("This verifier requires assertions")
    p=argparse.ArgumentParser()
    p.add_argument("--chapter",type=Path,default=HERE.parent)
    p.add_argument("--save",type=Path)
    args=p.parse_args()
    if args.save:
        import tests
        tests.run()
        args.save.mkdir(exist_ok=False)
        experiment(args.save,args.chapter/"observations")
    else:
        replay(args.chapter/"observations")
