"""Reconcile rounded GDPval Table 2 and bound a two-attempt calculation."""
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import argparse
import csv

BASE=Path(__file__).resolve().parent


def save(p,x):
    def shown(v):
        if isinstance(v,F):
            return format(float(v),".11g")
        if isinstance(v,bool):
            return int(v)
        return v
    x=list(x)
    with p.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(x[0])
        for r in x:
            assert tuple(r)==tuple(x[0])
            w.writerow(map(shown,r.values()))


def interval(x,h):
    return x-h,x+h


@dataclass(frozen=True)
class Row:
    i:int
    j:int
    model:str
    dimension:str
    H:F
    R:F
    win:F
    raw:F
    once:F
    many:F


def inputs():
    with (BASE/"table.csv").open(newline="",encoding="utf-8") as f:
        data=list(csv.DictReader(f))
    assert len(data)==4
    for i,row in enumerate(data):
        for j,(dim,unit) in enumerate((("time","minutes"),("cost","dollars"))):
            yield Row(i,j,row["system"],dim,F(row["H_"+unit]),F(row["R_"+unit]),
                      F(row["win_percent"])/100,F(row["raw_"+dim]),
                      F(row["once_"+dim]),F(row["many_"+dim]))


def evaluate(a,w):
    assert 0<a<1 and 0<w<1
    q=1-w
    # Resource cost after one failure, second attempt, then full human redo.
    def resources(v):
        return (1+q)*a+v
    low=resources(max(0,2*q-1))
    iid=resources(q*q)
    high=resources(q)
    assert low<=iid<=high
    assert resources(q*q+w*q)==high
    for v in [max(0,2*q-1),q*q,q]:
        joint=(v,q-v,q-v,1-2*q+v)
        assert min(joint)>=0 and sum(joint)==1
        assert v+(q-v)*a+v*a+a==resources(v)
    incremental=a
    equality=((1+q)*a-w)/q
    assert resources(q*(1-incremental))==a+q and resources(q*(1-equality))==1
    floor=a*q/(1-a)
    assert a*(1+q/floor)==1
    if floor<=w:
        heavy=(1-w)/(1-floor)
        assert 0<=heavy<=1 and heavy*floor+1-heavy==w
        assert a*(heavy/floor+1-heavy)==1
    return dict(charge=a,one=1/(a+q),many=w/a,two_best=1/low,two_iid=1/iid,
                two_concordant=1/high,conditional_to_beat_one=incremental,
                conditional_to_beat_human=equality,
                correlation_at_parity=(1-iid)/(q*w),minimum_success_for_limit=floor)


def estimates(rows):
    metrics=("one","many","two_best","two_iid","two_concordant","conditional_to_beat_human")
    for r in rows:
        point=evaluate(r.R/r.H+1/r.raw,r.win)
        out=dict(model=r.model,unit=r.dimension,win=r.win,**point)
        variations=[evaluate(R/H+1/raw,w) for R,H,raw,w in
                    product(interval(r.R,F(1,2)),interval(r.H,F(1,2)),interval(r.raw,F(1,2)),
                            interval(r.win,F(1,2000)))]
        for k in metrics:
            mn,mx=min(x[k] for x in variations),max(x[k] for x in variations)
            out[k+"_min"]=mn
            out[k+"_max"]=mx
            if k in ("one","many"):
                target=r.once if k=="one" else r.many
                lower,upper=interval(target,F(1,200))
                out[k+"_point_match"]=lower<=point[k]<=upper
                out[k+"_compatible"]=mn<=upper and mx>=lower
        yield out


def constraints(rows):
    """Represent each inequality as c dot vector <= b."""
    def line(b,parts):
        return tuple(F(parts.get(i,0)) for i in range(14)),F(b)
    def bounds(i,low,high):
        yield line(high,{i:1})
        yield line(-low,{i:-1})
    for r in rows:
        x,y,w=12+r.j,2*r.i+r.j,8+r.i
        yield from bounds(x,(2*r.R-1)/(2*r.H+1),(2*r.R+1)/(2*r.H-1))
        yield from bounds(y,2/(2*r.raw+1),2/(2*r.raw-1))
        yield from bounds(w,*interval(r.win,F(1,2000)))
        ll,ul=interval(r.once,F(1,200))
        yield line(1/ll-1,{x:1,y:1,w:-1})
        yield line(1-1/ul,{x:-1,y:-1,w:1})
        ll,ul=interval(r.many,F(1,200))
        yield line(0,{x:ll,y:ll,w:-1})
        yield line(0,{x:-ul,y:-ul,w:1})


def reduce_rows(rows):
    constraints={}
    for c,b in rows:
        first=next((abs(x) for x in c if x),None)
        if first is None:
            if b<0:
                return None
            continue
        v=tuple(x/first for x in c)
        constraints[v]=min(constraints.get(v,b/first),b/first)
    return list(constraints.items())


def joint(rows):
    """Fourier-Motzkin exact elimination and substitution."""
    stages=[]
    current=reduce_rows(constraints(rows))
    for i in range(14):
        stages.append(current)
        plus=[x for x in current if x[0][i]>0]
        minus=[x for x in current if x[0][i]<0]
        remain=[x for x in current if x[0][i]==0]
        for (a,b),(u,v) in product(plus,minus):
            assert a[i]==-u[i]==1
            remain.append((tuple(l+r for l,r in zip(a,u)),b+v))
        current=reduce_rows(remain)
        if current is None:
            return None
    guess=[F(0)]*14
    for i in reversed(range(14)):
        left,right=[],[]
        for c,b in stages[i]:
            if c[i]:
                y=(b-sum(u*v for u,v in zip(c,guess)))/c[i]
                (left if c[i]<0 else right).append(y)
        assert max(left)<=min(right)
        guess[i]=(max(left)+min(right))/2
    assert all(sum(a*b for a,b in zip(c,guess))<=d for c,d in constraints(rows))
    return guess


def witness(rows):
    values=joint(rows)
    for r in rows:
        out=dict(model=r.model,unit=r.dimension,joint_feasible=values is not None)
        if values is not None:
            x,y,w=values[12+r.j],values[2*r.i+r.j],values[8+r.i]
            # A feasible interior deck of mean completion and review values.
            H=(max((r.R-F(1,2))/x,r.H-F(1,2))+min((r.R+F(1,2))/x,r.H+F(1,2)))/2
            R=x*H
            a=x+y
            first,limit=1/(a+1-w),w/a
            checks=[2*abs(H-r.H),2*abs(R-r.R),2*abs(1/y-r.raw),
                    2000*abs(w-r.win),200*abs(first-r.once),200*abs(limit-r.many)]
            assert max(checks)<=1
            out.update(H_exact=str(H),R_exact=str(R),win_exact=str(w),naive_exact=str(1/y),
                       H=H,R=R,win=w,naive=1/y,one=first,many=limit,interior=max(checks)<1)
        yield out


def run(dst):
    if not __debug__:
        raise SystemExit("Requires Python assertions")
    for log in ("DESIGN","JOINT"):
        for line in (BASE/(log+".sha256")).read_text().splitlines():
            digest,f=line.split("  ")
            assert sha256((BASE/f).read_bytes()).hexdigest()==digest
    dst=Path(dst)
    dst.mkdir(exist_ok=True,parents=True)
    rows=list(inputs())
    assert len(rows)==8
    save(dst/"ratios.csv",estimates(rows))
    save(dst/"joint.csv",witness(rows))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("destination",type=Path)
    run(p.parse_args().destination)
