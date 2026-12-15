"""Minimum debit weight in occupied reporting cells. Supplementary check."""
from __future__ import annotations
import argparse
from tempfile import TemporaryDirectory
from collections import Counter
from itertools import combinations
from pathlib import Path
from balance import HERE,Y0,Y1,F,inputs,ledger,portfolio,TYPES,PRICED,save,lock
from transport import Network,UNNAMED


def minimum(h,cost,typ,caps,loads,restricted):
    """Integer branch and bound. Inputs are in a common integer mass unit.
    All room and demand use one further factor 20 to handle the 5% cap.
    """
    items=sorted(cost,key=lambda i:(F(cost[i],h[i]),i))
    n=len(items)
    hidden=set(h)-set(items)
    gains=(1,2,3) if restricted else (20,)
    needed=([20*sum(sorted(loads,reverse=True)[:k]) for k in gains]
            if restricted else [20*sum(loads)])
    areas=sorted(caps)
    available=[sum(h[i] for i in hidden if typ[i]==t) for t in areas]
    where=[areas.index(typ[i]) for i in items]
    checks=Counter()
    suffix=[[0]*len(areas)]
    for i in reversed(items):
        z=suffix[-1].copy()
        z[areas.index(typ[i])]+=h[i]
        suffix.append(z)
    suffix.reverse()
    def gap(total,k,need):
        return need-sum(min(20*caps[t],k*a) for t,a in zip(areas,total))
    def minimum_area(total):
        return max((gap(total,k,d)+k-1)//k for k,d in zip(gains,needed))
    best=[sum(cost.values())+1,()]
    def visit(idx,value,selected):
        checks["nodes"]+=1
        if value>=best[0]:
            checks["cost"]+=1
            return
        required=minimum_area(available)
        if required<=0:
            best[:]=[value,selected]
            return
        if idx==n or minimum_area([x+y for x,y in zip(available,suffix[idx])])>0:
            checks["cut"]+=1
            return
        # Fractional fill by increasing cost per unit. Dead type capacity
        # and the need for several separate wrappers are relaxed here.
        low=value
        for k in range(idx,n):
            i=items[k]
            if h[i]>=required:
                low+= (required*cost[i]+h[i]-1)//h[i]
                break
            low+=cost[i]
            required-=h[i]
        if low>=best[0]:
            checks["bound"]+=1
            return
        i=items[idx]
        available[where[idx]]+=h[i]
        visit(idx+1,value+cost[i],selected+(i,))
        available[where[idx]]-=h[i]
        visit(idx+1,value,selected)
    visit(0,0,())
    return best[0],set(best[1]),checks


def witness(h,typ,caps,demands,active,restricted):
    supply={**demands,UNNAMED:sum(caps.values())-sum(demands.values())}
    net=Network()
    arcs={}
    for j,n in supply.items():
        net.add("s",("instrument",j),20*n)
        for i in h:
            if j in PRICED and i not in active:
                continue
            maximum=h[i] if restricted and j!=UNNAMED else 20*h[i]
            arcs[i,j]=net.add(("instrument",j),("cell",i),maximum)
    for i,t in typ.items():
        net.add(("cell",i),("fund",t),20*h[i])
    for t,a in caps.items():
        net.add(("fund",t),"t",20*a)
    assert net.solve(20*sum(caps.values()))[0]==0
    z={key:net.arcs[v+1][3] for key,v in arcs.items()}
    assert all(sum(z.get((i,j),0) for i in h)==20*n for j,n in supply.items())
    assert all(sum(z.get((i,j),0) for j in supply)<=20*a for i,a in h.items())
    return z


def tiny():
    h={"a":20,"b":30,"c":25,"d":30,"e":35,"hidden":20}
    typ={"a":"A","b":"A","c":"B","d":"B","e":"C","hidden":"C"}
    cost={"a":8,"b":6,"c":7,"d":15,"e":9}
    caps={"A":20,"B":23,"C":30}
    for restricted,loads in [(True,[5,3,2]),(False,[30,20,5])]:
        best=minimum(h,cost,typ,caps,loads,restricted)[0]
        candidates=[]
        for n in range(6):
            for q in combinations(cost,n):
                permitted={"hidden",*q}
                good=True
                for k in (1,2,3):
                    value=sum(min(caps[t],sum(h[i] for i in permitted if typ[i]==t)*
                                  (F(k,20) if restricted else 1)) for t in caps)
                    good=good and value>=sum(loads[:k])
                if good:
                    candidates.append(sum(cost[i] for i in q))
        assert best==min(candidates)


def run(chapter,folder):
    tiny()
    raw=inputs(chapter)
    with TemporaryDirectory() as d:
        firms,month,bal,f,panel,usd,clp=ledger(raw,Path(d))
        x,_,_=portfolio(raw,Path(d))
    scale=1000*int(clp)
    caps={t:scale*int(panel[t]["etf"]) for t in TYPES}
    demands={j:int(v)*scale for j,v in x.items()}
    h={}
    typ={}
    scores={}
    for t in TYPES:
        for firm in [*firms,"Uno"]:
            i=firm+"."+t
            typ[i]=t
            if firm=="Uno":
                h[i]=int(month[Y0,firm][t])*1000*int(usd)
                continue
            h[i]=int(bal[Y0,firm,t]["total_assets"])*int(usd)
            for tag,year,k in (("programmed25",Y0,"programmed"),
                     ("programmed26",Y1,"programmed"),("premium25",Y0,"premiums")):
                scores.setdefault(tag,{})[i]=int(f[year,firm,t][k])
    report=[]
    assignments=[]
    for restricted in (False,True):
        for tag,cost in scores.items():
            lower,chosen,stats=minimum(h,cost,typ,caps,[demands[j] for j in PRICED],restricted)
            active=set(h)-set(cost)|chosen
            z=witness(h,typ,caps,demands,active,restricted)
            recipients={i for (i,j),a in z.items() if j in PRICED and a>0}
            assert recipients.intersection(cost)==chosen and sum(cost[i] for i in chosen)==lower
            report.append(dict(cap5=int(restricted),measure=tag,minimum=lower,total=sum(cost.values()),
                share=F(lower,sum(cost.values())),cells=len(chosen),holders="+".join(sorted(chosen)),
                nodes=stats["nodes"],cost=stats["cost"],cut=stats["cut"],bound=stats["bound"]))
            for i in h:
                assignments.append(dict(cap5=int(restricted),measure=tag,cell=i,
                    **{j:str(F(z.get((i,j),0),20*scale)) for j in (*demands,UNNAMED)}))
    save(folder,"support",report)
    save(folder,"assignments",assignments)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use unoptimized Python")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--chapter",type=Path,default=HERE.parent)
    p.add_argument("--save",type=Path)
    a=p.parse_args()
    lock(HERE,"SUPPORT.sha256")
    if a.save:
        a.save.mkdir(exist_ok=False)
        run(a.chapter,a.save)
    else:
        with TemporaryDirectory() as d:
            run(a.chapter,Path(d))
            for path in Path(d).glob("*.csv"):
                assert path.read_bytes()==(HERE/"support"/path.name).read_bytes()
        print("Support checks passed")
