"""Compare the study's five released tables without importing its programs."""
import csv
import math
from decimal import Decimal as D, localcontext
from pathlib import Path

from enclose import BASE, DATES, DATA, RATIOS, Q, STARTS, kernels
from witness import TARGETS, simulate
from critical import UNIT, calendar, full_cover, signed_slack

ADVERSE = BASE.parent
if not (ADVERSE/"threshold.csv").exists():
    ADVERSE = (BASE/"../../economics-of-accelerating-intelligence/studies/wp03-speed/calendar/adverse").resolve()


def source(name):
    with (ADVERSE/(name+".csv")).open(newline="",encoding="utf-8") as f:
        return list(csv.DictReader(f))


def compare_hazards(data,wide,margin,k,d):
    a=calendar(wide,margin)
    origin=TARGETS[wide]
    total=sum(map(sum,DATA[0]))
    errors=[]
    for t in range(origin+59):
        total*=math.lcm(*map(sum,DATA[t]))
        if t<origin:
            continue
        grouped=[]
        moved,returns=D(0),D(0)
        for j,(h,v) in enumerate(RATIOS[t]):
            e,u,n=DATA[t+1][j+1]
            p=D(e)/(e+u+n)
            r=D(h)/(h+v)
            w=D(h+v)/total
            c=a[t][j]
            target=min(r,p) if c>0 else max(0,r+p-1)
            diff=D(k)*abs(c)*(target-r*p)/d
            grouped.append((w,r,p,p+diff/r,p-diff/(1-r),w*abs(diff)))
            moved+=w*abs(diff)
            returns+=w*p
        for j,parts in enumerate(grouped):
            r=data[(t-origin)*2+j]
            assert (r["origin"],r["next"],r["status"],int(r["direction"]))==(DATES[t],DATES[t+1],"UN"[j],a[t][j])
            columns="stock_pct recent_pct base_pct hazard_recent_pct hazard_other_pct reallocated_pp total_pp share_returns_pct"
            for name,target in zip(columns.split(),(*parts,moved,moved/returns),strict=True):
                error=abs(D(r[name])-100*target)
                errors.append(error)
                assert error<=D("5.1e-11"),(name,t,j,error)
    return max(errors)


def check_source():
    with localcontext() as ctx:
        ctx.prec=72
        return _check_source()


def _check_source():
    assert (ADVERSE.parent/"data"/"flows.csv").read_bytes()==(BASE/"flows.csv").read_bytes()
    thresholds=source("threshold")
    covers,transport,hazards,counts=map(source,("cover","transport","hazards","counts"))
    assert list(map(len,(thresholds,covers,transport,hazards,counts)))==[4,1004,2008,472,8]
    assert {(r["family"],r["margin_pp"]) for r in thresholds}=={(f,str(j)) for f in ("separate","common") for j in (0,1)}
    errors=[]
    n=0
    for r in thresholds:
        wide=r["family"]=="separate"
        margin=int(r["margin_pp"])*10**7
        def subset(table):
            return [x for x in table if x["family"]==r["family"] and x["margin_pp"]==r["margin_pp"]]
        lo,hi,d,mass=(int(r[k]) for k in ("lower_k","upper_k","denominator","mass_denominator"))
        assert d==2**24 and hi==lo+1
        i=TARGETS[wide]
        assert r["limiting_start"]==r["witness_start"]==DATES[i]
        cap=full_cover(kernels(lo,d),wide,margin)
        chosen=min(STARTS,key=lambda v:cap[v][0])
        assert chosen==i
        tally=subset(covers)
        for j,line in zip(STARTS,tally,strict=True):
            assert line["start"]==DATES[j]
            low=int(line["lower_numerator"])
            assert low==min(int(line["early"]),int(line["late"]))
            assert 100*low+int(r["margin_pp"])*mass>0
            assert signed_slack(cap[j][0],margin)>0
            assert line["aborted"] in (".","0")
        slack=min(int(x["lower_numerator"]) for x in tally)+mass*int(r["margin_pp"])//100
        assert slack==int(r["minimum_slack_num"])
        K=kernels(hi,d)
        a=calendar(wide,margin)
        for mode in ("fixed","shifted"):
            t=[x for x in subset(transport) if x["calendar"]==mode]
            changes=[]
            for j,item in zip(STARTS,t,strict=True):
                assert item["start"]==DATES[j]
                act=a if mode=="fixed" else [(0,0)]*j+a[i:i+59]+[(0,0)]*(368-j-59)
                l,h,path=simulate(K,j,act)
                assert h<0 or l>0
                assert signed_slack(h,margin)<0 or signed_slack(l,margin)>0
                changes.append((h,j))
                for key,mult,offset in (("slow",1,0),("fast",5,2)):
                    v=max(range(60),key=lambda t:path[t][offset])
                    left,right=path[v][offset:offset+2]
                    assert item[key+"_date"]==DATES[j+v]
                    assert all(v==tt or row[offset+1]<left for tt,row in enumerate(path))
                    assert int(item[key+"_lower"])*UNIT<=mult*left*mass
                    assert int(item[key+"_upper"])*UNIT>=mult*right*mass
                assert int(item["gap_lower"])*UNIT<=l*mass
                assert int(item["gap_upper"])*UNIT>=h*mass
                if j==i:
                    assert int(item["gap_upper"])==int(r["witness_gap_upper_num"])
                    assert signed_slack(h,margin)<0
                n+=1
            summary,=[x for x in subset(counts) if x["calendar"]==mode]
            assert int(summary["opposite"])==sum(h<0 for h,j in changes)
            assert int(summary["beyond_margin"])==sum(signed_slack(h,margin)<0 for h,j in changes)
            for label,(value,j) in (("min",min(changes)),("max",max(changes))):
                assert summary[label+"_start"]==DATES[j]
                assert abs(D(summary[label+"_pp"])-D(value)*100/UNIT)<=D("5.01e-11")
        errors.append(compare_hazards(subset(hazards),wide,margin,hi,d))
    return n,len(hazards),max(errors)


if __name__=="__main__":
    print(check_source())
