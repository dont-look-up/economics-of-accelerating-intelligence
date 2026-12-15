"""Historical transfer review. Arithmetic in Decimal, 48 significant digits."""
import csv,io,hashlib,sys
from decimal import Decimal as D,localcontext
from itertools import product
from math import prod
from pathlib import Path

HERE=Path(__file__).resolve().parent
STRICT=("21","23","31-33","41","44-45","48-49","51","53","54","56","71","72")
BROAD=STRICT+("52","62","81")


def check(ok,message):
    if not ok:
        raise ValueError(message)


def hashes(root,name):
    for row in (HERE/name).read_text().splitlines():
        expected,path=row.split(maxsplit=1)
        check(hashlib.sha256((root/path).read_bytes()).hexdigest()==expected,path)


def rows(p):
    with p.open(newline="",encoding="utf-8") as fp:
        yield from csv.DictReader(fp,delimiter="\t" if p.suffix==".tsv" else ",")


def data(root):
    hashes(root,"INPUT.sha256")
    p={}
    for r in rows(root/"sources/checks.csv"):
        if r["series"]=="P" and r["source"]=="A5 Table 2" and r["id"] in BROAD:
            key=(r["id"],int(r["year"]))
            check(key not in p and key[1] in (2024,2025),"Plan cutoff")
            p[key]=D(r["value_pct"])/10
    check(len(p)==30,"Plan support")
    dates={r["month"]+r["table"]:int(r["release"]) for r in rows(root/"monthly/locators.tsv")}
    obs={}
    cautions=set()
    for r in rows(root/"monthly/sector.csv"):
        t,s=r["month"],r["naics"]
        if t[-2:] not in ("07","08","09"):
            continue
        yr=int(t[:4])
        check(all((dates[t+k]<=20251127)==(yr<=2025) for k in "23"),"Release cutoff")
        check((s,t) not in obs and s in BROAD,"Q3 support")
        obs[s,t]=r
        check(r["vacancy_pct"]!="","Incomplete target or training data")
        if yr<=2025 and any(r[k] for k in ("jvws_flag","vacancies_flag","rate_flag")):
            cautions.add(s)
    check(len(obs)==180,"Q3 panel")
    n={s:D(obs[s,"2025-07"]["prior_seph_k"]) for s in BROAD}
    g,v={},{}
    for s,t in product(BROAD,range(2023,2027)):
        q=[obs[s,f"{t}-0{m}"] for m in (7,8,9)]
        g[s,t]=100*prod(D(r["seph_k"])/D(r["prior_seph_k"]) for r in q).ln()/3
        v[s,t]=sum(D(r["vacancy_pct"]) for r in q)/3
    return p,g,v,n,cautions


def regression(train,y,w):
    # Columns of the weighted design. Eliminate exact-in-input decimal
    # normal equations, then check each original orthogonality condition.
    m=len(next(iter(train.values())))
    z=[[*train[i],y[i]] for i in w]
    a=[[sum(w[s]*v[j]*v[k] for s,v in zip(w,z)) for k in range(m+1)] for j in range(m)]
    for k in range(m):
        pivot=a[k][k]
        check(pivot>0,"Rank failure")
        a[k]=[v/pivot for v in a[k]]
        for j in range(m):
            if j!=k:
                a[j]=[u-a[j][k]*v for u,v in zip(a[j],a[k])]
    coeff=[row[-1] for row in a]
    def predict(features):
        return sum(b*v for b,v in zip(coeff,features))
    for j in range(m):
        check(abs(sum(w[s]*(y[s]-predict(train[s]))*train[s][j] for s in w))<D("1e-33"),
              "Training residual orthogonality")
    return predict


def exercise(root):
    p,g,v,n,cautions=data(root)
    scores,advantages,folds=[],[],[]
    for scope,centres,rule,metric in product(("strict","broad"),("equal","jobs"),
                                               ("all","clean"),("vacancy","payroll")):
        def target(s,t):
            return v[s,t]-v[s,t-1] if metric=="vacancy" else g[s,t]
        domain=STRICT if scope=="strict" else BROAD
        codes=[s for s in domain if rule=="all" or s not in cautions]
        group=[scope,centres,rule,metric]
        def model(which,w):
            def x(s,t):
                series=v if metric=="vacancy" else g
                return ([D(1)]+([series[s,t-1],series[s,t]] if which in "df" else [])+
                        ([p[s,t]] if which in "ef" else []))
            if which in "ab":
                pred={s:D(0) if which=="a" else target(s,2025) for s in w}
            else:
                train={s:x(s,2024) for s in w}
                y={s:target(s,2025) for s in w}
                estimator=regression(train,y,w)
                pred={s:estimator(x(s,2025)) for s in w}
            if metric=="vacancy":
                check(all(0<=v[s,2025]+pred[s]<=100 for s in w),"Invalid forecast vacancy rate")
            errors={s:target(s,2026)-pred[s] for s in w}
            def avg(fn):
                return sum(w[s]*fn(e) for s,e in errors.items())/sum(w.values())
            mean=avg(lambda e:e)
            return avg(abs),mean,avg(lambda e:e*e).sqrt(),avg(lambda e:(e-mean)**2).sqrt()
        differences={"e":[],"f":[]}
        for drop in [""]+codes:
            w={s:n[s] if centres=="jobs" else D(1) for s in codes if s!=drop}
            fits={a:model(a,w) for a in ("cdef" if drop else "abcdef")}
            if not drop:
                scores.extend([[*group,k,len(w),*measures] for k,measures in fits.items()])
            for plan,plain in (("e","c"),("f","d")):
                delta=fits[plain][0]-fits[plan][0]
                differences[plan].append(delta)
                if drop:
                    folds.append([*group,plan,drop,delta])
        for k,(d,*values) in differences.items():
            advantages.append([*group,k,d,min(values),max(values),sum(v>0 for v in values)])
    def output(header,record):
        fp=io.StringIO(newline="")
        writer=csv.writer(fp,lineterminator="\n")
        writer.writerow(header.split())
        for row in record:
            writer.writerow([f"{x:.12f}" if isinstance(x,D) else x for x in row])
        return fp.getvalue().encode()
    prefix="group weight rule series model "
    return {"loss.csv":output(prefix+"n mae bias rmse centred",scores),
            "gap.csv":output(prefix+"gap min_gap max_gap positive_omissions",advantages),
            "omit.csv":output(prefix+"omitted gap",folds)}


def run(root):
    with localcontext() as ctx:
        ctx.prec=48
        return exercise(root)


if __name__=="__main__":
    root=Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent
    hashes(HERE,"SCOPE.sha256")
    for name,b in run(root).items():
        if len(sys.argv)>2:
            with (Path(sys.argv[2])/name).open("xb") as fp:
                fp.write(b)
        else:
            check((HERE/name).read_bytes()==b,name)
    print("Temporal transfer exercise checked")
