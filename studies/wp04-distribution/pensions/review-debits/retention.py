"""Post-disclosure note retention via affine cuts and explicit completion."""
import argparse
import csv
from itertools import combinations, permutations
from math import lcm
from pathlib import Path
from tempfile import TemporaryDirectory

from balance import F, HERE, TYPES, Y0, inputs, ledger, lock, portfolio, save
import note
import transport

MARK={"VOO":F("612.38"),"VTV":F("186.49"),"VUG":F("479.61")}
RATE={j:d for j,d in note.ISSUERS.values()}


def marks(rows,one,cautious):
    z={}
    for r in rows:
        i=(r["manager"],r["fund"])
        j=r["etf"]
        if one and i[0]!="Habitat":
            continue
        if i[0]=="Habitat":
            u=F(r["usd"])-(F(".01") if cautious else 0)
        else:
            u=1000*(F(r["clp_k"])-int(cautious))/F("961.25" if cautious else "961.24")
        amount=max(F(),u)/(RATE[j]+F(".000001")*cautious)
        z[i,j]=amount*MARK[j]/10**6
    return z


def bound(x,h,typ,caps,limit,z):
    """Enumerate the tightest family of symmetric-cap residual cuts.
    At a candidate parameter, each min selects an actual affine inequality.
    If violated, replace the parameter by that inequality's exact root.
    """
    local={i:sum(z.get((i,j),0) for j in x) for i in h}
    group={t:sum(local[i] for i in h if typ[i]==t) for t in caps}
    wraps={j:sum(z.get((i,j),0) for i in h) for j in x}
    limits=[]
    for stock,pending,tag in ((h,local,"cell"),(caps,group,"type"),(x,wraps,"wrapper")):
        limits.extend((stock[k]/v,tag+" "+str(k)) for k,v in pending.items() if v)
    if limit:
        limits.extend((limit*h[i]/v,"ceiling "+str(i)+" "+j) for (i,j),v in z.items() if v)
    theta,label=min(limits)
    assert theta>=0
    if not limit:
        # No individual arc upper bounds remain after deducting the floors.
        # Residual type room exactly equals total residual ETF mass.
        assert all(sum(v for i,v in h.items() if typ[i]==t)>=c for t,c in caps.items())
        return theta,label,0
    # The affine pair (A,B) means A-theta*B. A negative slack at theta
    # always has a positive B, since every zero-floor cut is feasible.
    for iteration in range(100):
        def best(l,r):
            return min(l,r,key=lambda z:z[0]-theta*z[1])
        improve=[]
        for k in range(1,len(x)+1):
            for terms in combinations(x,k):
                left=sum(x[j] for j in terms)
                slope=sum(wraps[j] for j in terms)
                right={t:[0,0] for t in caps}
                for i in h:
                    fixed=sum(z.get((i,j),0) for j in terms)
                    u,v=best((h[i],local[i]),(k*limit*h[i],fixed))
                    right[typ[i]][0]+=u
                    right[typ[i]][1]+=v
                for t in caps:
                    u,v=best(right[t],(caps[t],group[t]))
                    left-=u
                    slope-=v
                assert left<=0
                if left>theta*slope:
                    assert slope<0
                    improve.append((F(left,slope),"cut "+"+".join(terms)))
        if not improve:
            return theta,label,iteration
        changed,name=min(improve)
        assert 0<=changed<theta
        theta,label=changed,name
    raise ArithmeticError("Unexpectedly long cut sequence")


def solve(x,w,h,typ,caps,limit,z,score,upper):
    """Remove the lower bounds, route residuals including other funds,
    add back, and compare the reconstituted value with the dual objective.
    """
    sign=-1 if upper else 1
    x={**x,transport.UNNAMED:sum(caps.values())-sum(x.values())}
    w={**w,transport.UNNAMED:F()}
    money=lcm(*(F(v).denominator for v in [*h.values(),*x.values(),*caps.values(),
                       *z.values(),*((limit or 1)*b for b in h.values())]))
    unit=lcm(*(F(v).denominator for v in w.values()))*lcm(*(F(v).denominator for v in score.values()))
    def whole(v):
        q=v*money
        assert q>=0 and int(q)==q
        return int(q)
    graph=transport.Network()
    link={}
    used={i:sum(z.get((i,j),0) for j in x) for i in h}
    for j,mass in x.items():
        graph.add("s",("asset",j),whole(mass-sum(z.get((i,j),0) for i in h)))
        for i in h:
            k=z.get((i,j),0)
            cost=sign*w[j]*score[i]*unit
            assert int(cost)==cost
            available=h[i] if j==transport.UNNAMED or not limit else limit*h[i]
            link[i,j]=graph.add(("asset",j),("fund",i),whole(available-k),int(cost))
    for i,a in h.items():
        graph.add(("fund",i),("type",typ[i]),whole(a-used[i]))
    for t,c in caps.items():
        graph.add(("type",t),"t",whole(c-sum(used[i] for i in h if typ[i]==t)))
    bill,_=graph.solve(whole(sum(caps.values())-sum(z.values())))
    final={key:F(graph.arcs[edge+1][3],money)+z.get(key,0) for key,edge in link.items()}
    assert all(v>=z.get(key,0) for key,v in final.items())
    assert all(sum(final[i,j] for i in h)==x[j] for j in x)
    used={i:sum(final[i,j] for j in x) for i in h}
    assert all(used[i]<=h[i] for i in h)
    assert all(sum(used[i] for i in h if typ[i]==t)==c for t,c in caps.items())
    if limit:
        assert all(v<=limit*h[i] for (i,j),v in final.items() if j!=transport.UNNAMED)
    value=sum(w[j]*score[i]*k for (i,j),k in final.items())
    cost=sum(w[j]*score[i]*k for (i,j),k in z.items())
    assert value==cost+F(sign*bill,unit*money)
    return value


def test():
    x={"a":F(3),"b":F(1)}
    w={"a":F(1),"b":F(0)}
    h={0:F(4),1:F(4),2:F(4)}
    typ={0:0,1:0,2:1}
    caps={0:F(3),1:F(2)}
    score={0:F(-1),1:F(0),2:F(1)}
    q={(0,"b"):F(1),(1,"a"):F(1)}
    for lim in (F(),F(1,2)):
        assignments=[]
        for available in set(permutations((0,0,0,1,1))):
            # 3 a's, 1 b, 1 residual. Cells 0 and 1 share type 0.
            for bits in range(8):
                it=iter([(bits>>k)&1 for k in range(3)])
                cells=[next(it) if t==0 else 2 for t in available]
                if cells[3]!=0 or 1 not in cells[:3]:
                    continue
                if lim and max(cells[:3].count(i) for i in h)>2:
                    continue
                assignments.append(sum(score[i] for i in cells[:3]))
        assert bound(x,h,typ,caps,lim,q)[0]==1
        for up,fn in ((False,min),(True,max)):
            assert solve(x,w,h,typ,caps,lim,q,score,up)==fn(assignments)
    # A single cap is feasible for the fixed b floor at one, but
    # type 0 must leave at least two slots for a (at most one in type 1).
    y={"a":F(3),"b":F(2)}
    u={0:F(6),1:F(2)}
    names={0:0,1:1}
    direct={0:F(3),1:F(2)}
    floors={(0,"b"):F(2)}
    top,tag,steps=bound(y,u,names,direct,F(1,2),floors)
    assert (top,tag,steps)==(F(1,2),"cut a",1)


def run(chapter,root):
    test()
    raw=inputs(chapter)
    lock(chapter,"ENTITLED.sha256","f694c066d652a9bacf8e394eea97874914d3cedf4715c96e779268f20cea03d2")
    with (chapter/"extra/entitlements.csv").open(newline="") as f:
        entries=list(csv.DictReader(f))
    with TemporaryDirectory() as d:
        firms,monthly,bal,flow,panel,usd,clp=ledger(raw,Path(d))
        x,w,_=portfolio(raw,Path(d))
    typ={(m,t):t for m in [*firms,"Uno"] for t in TYPES}
    caps={t:F(panel[t]["etf"]) for t in TYPES}
    h={(m,t):(F(monthly[Y0,m][t]) if m=="Uno" else F(bal[Y0,m,t]["total_assets"])/1000)
          *usd/clp for m,t in typ}
    debit={(m,t):F() if m=="Uno" else F(flow[Y0,m,t]["programmed"]) for m,t in typ}
    amount=sum(debit.values())
    stock=sum(w[j]*x[j] for j in x)
    scores={"programmed_bp":{i:10000*debit[i]/amount/h[i] for i in h},
            "cde_pct":{i:100*int(typ[i] in "CDE")/stock for i in h}}
    records=[]
    computed=[]
    for lim in (F(),F(".05")):
        ref={}
        for k,score in scores.items():
            ref[k]=[transport.solve(x,w,h,h,typ,caps,score,lim or None,u)[0] for u in (False,True)]
        for one in (True,False):
            for cautious in (False,True):
                floors=marks(entries,one,cautious)
                ceiling,reason,steps=bound(x,h,typ,caps,lim,floors)
                labels=dict(scope="Habitat" if one else "four",cap=lim,stress=int(cautious))
                records.append(dict(**labels,maximum=ceiling,condition=reason,updates=steps))
                for r in (F(),F(".01"),F(".5"),F(1),ceiling):
                    fixed={key:r*v for key,v in floors.items()}
                    feasible=r<=ceiling
                    values={}
                    for k,score in scores.items():
                        pair=[solve(x,w,h,typ,caps,lim,fixed,score,u)
                              for u in (False,True)] if feasible else [None,None]
                        if feasible:
                            assert ref[k][0]<=pair[0]<=pair[1]<=ref[k][1]
                        if not r:
                            assert pair==ref[k]
                        values["low_"+k],values["high_"+k]=pair
                    computed.append(dict(**labels,retention=r,feasible=int(feasible),**values))
    save(root,"maximum",records)
    save(root,"sensitivity",computed)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--chapter",type=Path,default=HERE.parent)
    p.add_argument("--save",type=Path)
    a=p.parse_args()
    lock(HERE,"RETENTION.sha256")
    if a.save:
        a.save.mkdir(exist_ok=False)
        run(a.chapter,a.save)
    else:
        with TemporaryDirectory() as d:
            run(a.chapter,Path(d))
            for path in Path(d).glob("*.csv"):
                assert path.read_bytes()==(HERE/"retention"/path.name).read_bytes()
        print("Conditional placement checks passed")
