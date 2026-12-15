"""Independent manager-level placement and overlap reconstruction."""
from __future__ import annotations
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import defaultdict
from balance import (F,HERE,Y0,Y1,TYPES,PROXIES,PRICED,inputs,lock,save,ledger,portfolio)
import transport


def minimum_slack(cells,assets,room,required):
    """Uniform extra fraction of each reporter's gross assets."""
    if sum(room[i] for i in cells)>=required:
        return F()
    if sum(assets[i] for i in cells)<required:
        return None
    active=sorted((i for i in cells if room[i]<assets[i]),
                  key=lambda i:1-room[i]/assets[i])
    gap=required-sum(room[i] for i in cells)
    pool=sum(assets[i] for i in active)
    for i in active:
        if gap/pool<=1-room[i]/assets[i]:
            return gap/pool
        gap-=assets[i]-room[i]
        pool-=assets[i]
    raise ArithmeticError("Breakpoints exhausted")


def model(raw,folder):
    firms,month,bal,flow,panel,usd,clp=ledger(raw,folder)
    fx=clp/usd
    caps={t:F(panel[t]["etf"]) for t in TYPES}
    x,weights,adverse=portfolio(raw,folder)
    stock=sum(x[j]*weights[j] for j in x)
    benchmark=10000*stock/usd
    typ={}
    gross={}
    net={}
    broad={}
    cells=[]
    w={"programmed25":{},"programmed26":{},"premium25":{}}
    proxy={}
    for t in TYPES:
        for firm in [*firms,"Uno"]:
            i=firm+"."+t
            typ[i]=t
            if firm=="Uno":
                gross[i]=F(month[Y0,firm][t])/fx
                broad[i]=gross[i]
                continue
            a=bal[Y0,firm,t]
            f=flow[Y0,firm,t]
            h=gross[i]=F(a["total_assets"])/(1000*fx)
            p=net[i]=F(f["patrimony"])/(1000*fx)
            proxy[i]=sum(F(a[k]) for k in PROXIES)/(1000*fx)
            broad[i]=min(h,proxy[i])
            w["programmed25"][i]=F(f["programmed"])
            w["programmed26"][i]=F(flow[Y1,firm,t]["programmed"])
            w["premium25"][i]=F(f["premiums"])
            cells.append(dict(manager=firm,fund=t,H=h,P=p,broad=broad[i],ratio=p/h,
                               **{k:a[i] for k,a in w.items()}))
    save(folder,"reporters",cells)
    coefficients={}
    for den,amounts in (("H",gross),("P",net)):
        for k,values in w.items():
            tot=sum(values.values())
            coefficients[den,k]={i:10000*values[i]/(amounts[i]*tot) if i in values else F()
                                  for i in typ}
        coefficients[den,"difference"]={i:coefficients[den,"programmed25"][i]-
                                       coefficients[den,"premium25"][i] for i in typ}
    # Uniform lower certificate allowing adverse last-digit errors.
    fmin=(clp-1)/(usd+1)
    residual=[]
    marks=[]
    widen=F()
    for t in TYPES:
        members=[i for i in gross if typ[i]==t]
        bound=minimum_slack(members,gross,broad,caps[t])
        assert bound is not None
        widen=max(widen,bound)
        for width in (F(),F(1,2),F(1)):
            rate=(clp-width)/(usd+width)
            favorable=0
            for i in members:
                if i in proxy:
                    high=min(gross[i]*fx+width/1000,proxy[i]*fx+4*width/1000)
                else:
                    high=gross[i]*fx+width
                favorable+=high/rate
            c=caps[t]-width
            marks.append(dict(type=t,width=width,cap_low=c,broad_high=favorable,
                              deficit=c-favorable,minimum_relaxation_unrounded=bound))
    save(folder,"room",marks)
    for limit in (None,F(".05")):
        missing=sum(min(caps[t]+1,(F(month[Y0,"Uno"][t])+1)/fmin*
                          (3*limit if limit else 1)) for t in TYPES)
        named_low=sum(x[j]-1 for j in PRICED)
        least=max(F(),named_low-missing)
        values=w["programmed25"]
        high_total=sum(z+1 for z in values.values())
        density=min((z-1)/((gross[i]*fx+F(".001"))/fmin*high_total)
                    for i,z in values.items())
        rate=min(adverse.values())
        residual.append(dict(limit=limit,unobserved_max=missing,named_min=named_low,
                   observed_min=least,weight_min=rate,density_min=density,
                   simple_lower_bp=10000*least*rate*density))
    save(folder,"positive",residual)
    # Include residual ETFs explicitly. Named feasibility alone is weaker.
    cuts=[]
    checks=[]
    results=[]
    assignments=[]
    repairs={i:min(gross[i],broad[i]+widen*gross[i]) for i in gross}
    settings=[("gross",gross),("broad",broad)]
    if widen:
        settings.append(("relaxed",repairs))
    settings.append(("proportional",gross))
    for scope,room in settings:
        for limit in ([None] if scope=="proportional" else [None,F(".05")]):
            if scope=="proportional":
                kind={t:t for t in TYPES}
                base={t:sum(gross[i] for i in gross if typ[i]==t) for t in TYPES}
                limits=base
            else:
                kind=typ
                base=gross
                limits=room
            hall=transport.cuts(x,limits,base,kind,caps,limit)
            label=dict(scope=scope,per_wrapper=limit)
            for n,need,capacity,gap in hall:
                cuts.append(dict(**label,k=n,need=need,capacity=capacity,gap=gap))
            gaps={t:sum(limits[i] for i in limits if kind[i]==t)-caps[t] for t in TYPES}
            violation=sum(max(0,-z) for z in gaps.values())
            named_feasible=min(s for n,m,g,s in hall)>=0
            feasible=named_feasible and not violation
            checks.append(dict(**label,fx=fx,stock=stock,benchmark=benchmark,
                 type_sum=sum(caps.values()),system=panel["All"]["etf"],named=sum(x.values()),
                 extra=widen if scope=="relaxed" else F(),**gaps,shortage=violation,
                 named_possible=int(named_feasible),full_possible=int(feasible)))
            if not feasible:
                continue
            for (den,name),co in coefficients.items():
                score=co
                if scope=="proportional":
                    score={t:sum(gross[i]*co[i] for i in gross if typ[i]==t)/base[t]
                           for t in TYPES}
                targets=[]
                for upper in (False,True):
                    val,slots,count=transport.solve(x,weights,limits,base,kind,caps,score,limit,upper)
                    targets.append(val)
                    for i in limits:
                        assignments.append(dict(**label,den=den,metric=name,upper=int(upper),
                           cell=i,iterations=count,**{j:str(slots.get((i,j),0))
                                 for j in [*x,transport.UNNAMED]}))
                left,right=targets
                assert left<=right
                if name!="difference":
                    assert left>=0
                results.append(dict(**label,den=den,metric=name,lo_bp=left,hi_bp=right,
                        zero=int(left<=0<=right),
                        system_inside=int(left<=benchmark<=right) if name!="difference" else None,
                        positive10_lo=left/10,positive10_hi=right/10,
                        negative10_lo=-right/10,negative10_hi=-left/10))
    for label,content in (("cuts",cuts),("feasibility",checks),("overlap",results)):
        save(folder,label,content)
    for scope,_ in settings:
        group=[r for r in assignments if r["scope"]==scope]
        if group:
            save(folder,"witness_"+scope,group)
    links=[]
    idx={(r["scope"],r["per_wrapper"],r["den"],r["metric"]):r for r in results}
    for r in results:
        if r["metric"]!="difference":
            continue
        k=(r["scope"],r["per_wrapper"],r["den"])
        a,b=(idx[k+(v,)] for v in ("programmed25","premium25"))
        lo=a["lo_bp"]-b["hi_bp"]
        hi=a["hi_bp"]-b["lo_bp"]
        assert lo<=r["lo_bp"]<=r["hi_bp"]<=hi
        links.append(dict(scope=k[0],per_wrapper=k[1],den=k[2],relaxed_lo=lo,
                joint_lo=r["lo_bp"],joint_hi=r["hi_bp"],relaxed_hi=hi))
    save(folder,"paired",links)


def tests():
    transport.tests()
    h={0:F(4),1:F(2),2:F(1)}
    r={0:F(3),1:F(0),2:F(1)}
    assert minimum_slack(h,h,r,4)==0
    assert minimum_slack(h,h,r,5)==F(1,6)
    assert minimum_slack(h,h,r,6)==F(1,2)
    assert minimum_slack(h,h,r,8) is None


def main():
    if not __debug__:
        raise RuntimeError("Use unoptimized Python")
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument("--chapter",type=Path,default=HERE.parent)
    args.add_argument("--save",type=Path)
    a=args.parse_args()
    for name in ("PLAN.sha256","BEFORE.sha256","FIRST.sha256","SHA256SUMS"):
        if (HERE/name).exists():
            lock(HERE,name)
    tests()
    raw=inputs(a.chapter)
    if a.save:
        a.save.mkdir(exist_ok=False)
        model(raw,a.save)
        return
    with TemporaryDirectory() as d:
        root=Path(d)
        model(raw,root)
        files=sorted(f.name for f in (HERE/"first").glob("*.csv"))
        assert files==sorted(f.name for f in root.glob("*.csv"))
        for file in files:
            assert (root/file).read_bytes()==(HERE/"first"/file).read_bytes(),file
        print("Replayed",len(files),"independent tables and all synthetic tests")


if __name__=="__main__":
    main()
