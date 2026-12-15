"""Second, separate implementation for WP01-A. Standard library only, no retrieval."""
import csv
import hashlib
from functools import lru_cache
from itertools import product
from math import comb, prod
from fractions import Fraction as F
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ARMS = "NHUS"
INPUTS = {
 "judgment.csv":"f49c676e90496bb3265b0597334f3c3711657436ade7d6871a3c5de3569a2d59",
 "seed.csv":"510ff274697fb70950e9f7d0c7deb6191ebef300f1c2fde8d5f137386b8d786c"
}

def source(path,name):
    data = path / name
    assert hashlib.sha256(data.read_bytes()).hexdigest() == INPUTS[name]
    with data.open(encoding='utf-8') as handle:
        return list(csv.DictReader(handle))

def emit(path,name,records):
    with (path / name).open("w",newline="",encoding="utf-8") as f:
        fh = csv.writer(f,lineterminator="\n")
        fh.writerows(records)

@lru_cache(None)
def factors(size,budget,k,joint):
    # denominator 3 is available for every draw size, even 0 or 3
    if k == 0:
        return [(3,) * size]
    if joint:
        # In each language there are 6 possible marks on the 3-by-2 array.
        # Enumerate actual binary assignments, not analytic overlap bounds.
        def outcomes(a):
            return {sum((z[2*j] and z[2*j+1]) for j in range(3))
                    for z in product([0,1],repeat=6) if sum(z)==a}
        allocations = {pair for x in range(7) for pair in product(outcomes(x),outcomes(budget-x))}
        assert size==2
    else:
        allocations = [z for z in product(range(4),repeat=size) if sum(z)==budget]
    return sorted({tuple(3*comb(3-count,k)//comb(3,k) for count in entry) for entry in allocations})

@lru_cache(None)
def extrema(counts,repeated,panel,joint):
    # Cases of a pooled row are exchangeable. Retain vectors up to permutation.
    size = 4 if repeated and not joint else 2
    feasible = {(1,)*size}
    for b,k in zip(counts,panel):
        options = factors(size,b,k,joint and repeated)
        feasible={tuple(sorted(x*y for x,y in zip(a,g))) for a in feasible for g in options}
    failures = [sum(x) for x in feasible]
    lo = size - F(max(failures),81)
    hi = size - F(min(failures),81)
    if not joint:
        if sum(panel)==1:
            assert lo==hi==F(counts[panel.index(1)],3)
        if panel==(3,)*4:
            assert lo == (max(counts)+2)//3
            assert hi == min(size,sum(counts))
    return lo,hi

def answers(p,d):
    return [n for n in range(d+1) if abs(200*n-2*p*d)<=d]

def main(path,out):
    out.mkdir(exist_ok=True,parents=True)
    marks=source(path,"seed.csv")
    published=marks.pop()
    assert published["doc"]=="total"
    flagged={"nld":1,"ita":1,"none":0,"both":2}
    rows=[["doc","segment","positions","N","H","U","S","N_six","H_six","U_six","S_six"]]
    groups={}
    for mark in marks:
        groups.setdefault((mark["doc"],mark["segment"]),[]).append(mark)
    results=[]
    for key,g in groups.items():
        cells=2*len(g)
        counts=[]
        six=[]
        for a in ARMS:
            rates={int(mark[a]) for mark in g}
            assert len(rates)==1
            rate = rates.pop()
            n,=answers(rate,3*cells)
            counts.append(n)
            six.append(str(answers(rate,6)))
        rows.append([*key,cells,*counts,*six])
        results.append((key,tuple(counts),cells==4))
    emit(out,"decode.csv",rows)
    totals=tuple(map(sum,zip(*(z[1] for z in results))))
    for a,x in zip(ARMS,totals):
        if a!="N":
            key=f"flag_{a}"
            print(a,"flags",answers(int(published[key]),26),[sum(flagged[r[key]] for r in marks)])
        print(a,"edits",answers(int(published[a]),78),[x])
    panels=[["N","H","U","S","seats","position_lo","position_hi","joint_lo","joint_hi","iid","iid_side"]]
    for v in product(range(4),repeat=4):
        if sum(v)<1:
            continue
        limits=[]
        for strict in (False,True):
            values=[extrema(y,z,v,strict) for _,y,z in results]
            limits.extend(sum(groups)/(24 if strict else 26) for groups in zip(*values))
        iid=1-prod((1-F(n,78))**k for n,k in zip(totals,v))
        pos="low" if iid<limits[0] else "high" if iid>limits[1] else "in"
        panels.append([*v,sum(v),*limits,iid,pos])
    emit(out,"panels.csv",panels)
    omissions=[["exclude","arm","n","m","miss_fraction","delta_pp","relative_gain","avoided"]]
    for ex in ["none","20-7"]+sorted(set(k[0] for k,*_ in results),key=int):
        g=[(k,y,r) for k,y,r in results if k[0]!=ex and "-".join(k)!=ex]
        d=sum((12 if r else 6) for k,y,r in g)
        baseline=sum(y[0] for k,y,r in g)
        for a,x in zip(ARMS,map(sum,zip(*(row[1] for row in g)))):
            omissions.append([ex,a,x,d,F(d-x,d),F(100*(x-baseline),d),F(x-baseline,baseline),F(x-baseline,d-baseline)])
    emit(out,"omissions.csv",omissions)
    # Preserve direct component comparisons and rounding extremes only.
    cols=["MT"]+list(ARMS)
    issues=[["target","area","arm","base","minor_change","major_change","minor_plus_major",
            "max_d_major","max_d_all","max_d_major_grid","max_d_all_grid"]]
    for y in source(path,"judgment.csv"):
        for a in ARMS:
            for base in (["MT","N"] if a!="N" else ["MT"]):
                x,z=(int(y[a+q])-int(y[base+q]) for q in ["min","maj"])
                # MT assumed exact. Display ±0.5. Integer thirds imply ±1/3.
                e=1+(base!="MT")
                issues.append([y["target"],y["domain"],a,base,x,z,x+z,
                    z+F(e,2),x+z+e,z+F(e,3),x+z+F(2*e,3)])
    emit(out,"issues.csv",issues)
    return totals

if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("check.py PATH_TO_INPUT_DIR OUTPUT_DIR")
    print(main(*map(Path,sys.argv[1:])))

