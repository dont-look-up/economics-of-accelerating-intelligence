"""Recompute detailed exposure, allocation alternatives and sharp loading bounds."""
from collections import defaultdict
from dataclasses import dataclass
import argparse
from math import fsum

from extract import ROOT, YEARS, put, sectors, tim_group
from experiment import SIGMA, table
from ledger import Accounts, check, demand, dot, read_csv


@dataclass
class Cell:
    area:str
    industry:str
    out:int
    va:int
    tax:int
    gap:int
    p:float
    x:float
    dx:list

    def value(self,k):
        return self.dx[k] if self.out else 0.


def load(y):
    def csv(kind):
        return read_csv(ROOT/"detailed",f"{y}_{kind}.csv")
    detail={r["node"]:r for part in ("goods","rest") for r in csv(part)}
    cells=[]
    for row in csv("accounts"):
        a,i=row["node"].split("_",1)
        d=detail[row["node"]]
        c=Cell(a,i,*(int(row[k]) for k in ("out","va","tls","cost_gap")),float(d["p"]),
               float(d["x0"]),[float(d["dx_"+str(s)]) for s in SIGMA])
        check(c.out>=0 and (c.out>0 or not any([c.x,c.va,c.tax,c.gap,*c.dx])),"inactive industry")
        cells.append(c)
    check(len(cells)==len(detail)==4050,"unmatched detailed records")
    sat={(r["area"],r["industry"]):r for r in csv("satellite")}
    return cells,sat,csv("run")[0]


def verify(y,b,cells,run,dy):
    E=[c for c in cells if c.industry=="C26"]
    weights=[m/sum(b.gfcf) for m in b.gfcf[::3]]
    check([c.area for c in E]==[n[:3] for n in b.node[::3]],"coverage")
    check(float(run["power_column_norm"])<.95 and int(run["power"])>0 and
          int(run["quantity_gap_below_1e_14"])==int(run["price_gap_below_1e_15"])==1,
          "solver diagnostics")
    c0=next(r for r in E if r.area=="USA")
    saving=b.pay[b.node.index("USA_E")]*1000/(5*c0.out)
    for k,sigma in enumerate(SIGMA):
        q,p=demand(weights,[r.p for r in E],sigma,1.)
        check(abs(p-float(run["P_"+str(sigma)]))<1e-10,"detailed demand")
        x0=fsum((r.va+r.tax+r.gap)*r.x/r.out for r in cells if r.out)
        tax,wedge=[fsum(getattr(r,a)*r.dx[k]/r.out for r in cells if r.out) for a in ("tax","gap")]
        dVA=fsum(r.va*r.dx[k]/r.out for r in cells if r.out)-saving*(c0.x+c0.dx[k])
        check(abs(x0-1)<1e-10 and abs(tax+wedge+dVA)<1e-10,"detailed closure")
        usVA=fsum(r.va*r.dx[k]/r.out for r in cells if r.out and r.area=="USA")-saving*(c0.x+c0.dx[k])
        dy.append([y,sigma,p,c0.p,q[E.index(c0)],c0.x,c0.dx[k],usVA,dVA,tax,wedge])


def clusters(b,cells,satellite,outcome,detailed,diag):
    """Preserve reported three-group totals. Fine manufacturing data partition M."""
    bygroup=defaultdict(list)
    for c in cells:
        bygroup[c.area+"_"+sectors(c.industry)].append(c)
    totals,unit,code=(b.pay,.1,"pay_usd100k") if outcome=="pay" else (b.emp,100.,"emp_100")
    for i,name in enumerate(b.node):
        allcells=bygroup[name]
        check(sum(c.out for c in allcells)==b.X[i],"detailed grouping")
        if totals[i] is None:
            continue
        eligible=[c for c in allcells if c.out]
        area,g=name.split("_")
        if not detailed or g=="R":
            yield area,g,totals[i]*unit,eligible
            continue
        finer=defaultdict(list)
        for c in allcells:
            finer[tim_group(c.industry)].append(c)
        values={k:int(satellite[area,k][code]) for k in finer}
        s=sum(values.values())
        check(abs(s-totals[i])<=9,"fine measures outside common sum tolerance")
        if g=="E":
            check(values["C26"]==totals[i],"C26 discrepancy")
        if s==0:
            check(totals[i]==0,"zero partition")
        factor=totals[i]/s if s else 1.
        diag.append([b.year,outcome,name,totals[i],s,s-totals[i],factor])
        for k,group in finer.items():
            observed=[c for c in group if c.out]
            check(values[k]==0 or observed,"positive satellite for zero industry")
            if observed:
                yield area,k,values[k]*factor*unit,observed


def end(order,weights,ratio):
    """Minimize a weighted mean, given lower and upper density-ratio restrictions."""
    # Divide the mass left over a common floor among the lowest rates.
    if ratio==1:
        return dot(order,weights)
    lower=1./ratio
    left=1.-lower
    answer=lower*dot(order,weights)
    for val,w in sorted(zip(order,weights)):
        add=min(left,(ratio-lower)*w)
        left-=add
        answer+=add*val
        if left<=1e-15:
            break
    check(abs(left)<1e-11,"allocation mass")
    return answer


def allocations(items,k):
    for area,g,total,sub in items:
        if total==0:
            continue
        gross=fsum(c.out for c in sub)
        positive=fsum(max(0,c.va) for c in sub)
        base=[total*1e4*c.x/c.out for c in sub]
        # The technology cut affects the singleton US electronics group only.
        rate=[total*1e4*(c.dx[k]-(.2*(c.x+c.dx[k]) if
                          area=="USA" and c.industry=="C26" else 0.))/c.out for c in sub]
        weights=[c.out/gross for c in sub]
        vw=[max(0,c.va)/positive for c in sub] if positive else weights
        yield area,g,sub,base,rate,weights,vw


def interval(observations,ratio):
    a=[];b=[]
    for _,_,_,_,v,w,_ in observations:
        if len(v)==1:
            a.append(v[0]);b.append(v[0])
        elif ratio is None:
            a.append(min(v));b.append(max(v))
        else:
            a.append(end(v,w,ratio))
            b.append(-end([-x for x in v],w,ratio))
    return fsum(a),fsum(b)


def aggregate(y,kind,scope,metric,sigma,observations):
    low,high=interval(observations,None)
    point=fsum(dot(v,w) for *_,v,w,_ in observations)
    point_va=fsum(dot(v,g) for *_,v,w,g in observations)
    low2,high2=interval(observations,2.)
    initial=fsum(dot(b,w) for _,_,_,b,v,w,_ in observations)
    check(low-1e-11<=low2<=point+1e-11 and point-1e-11<=high2<=high+1e-11,"bounds")
    check(low-1e-11<=point_va<=high+1e-11,"VA allocation")
    # Share of every group total freed from proportional assignment, with
    # the free part otherwise unrestricted within each same reporting group.
    worst=low if point>0 else high
    share=point/(point-worst) if point*worst<0 else None
    return [y,kind,metric,scope,sigma,initial,point,point_va,low2,high2,low,high,share]


def sector(c):
    if c.industry=="C26": return "electronics"
    if c.industry.startswith("C"): return "other_manufacturing"
    if c.industry.startswith("B"): return "mining"
    if c.industry=="D": return "power_gas"
    if c.industry=="J62_63": return "IT_information"
    if c.industry=="M": return "professional"
    if c.industry.startswith("H"): return "transport"
    return "remaining"


def contributions(y,sigma,cells,extra,metric,obs):
    if metric=="pay":
        for c in cells:
            key=y,sigma,("USA" if c.area=="USA" else "foreign"),sector(c)
            extra[key][0].append(c.dx[SIGMA.index(sigma)])
    for area,group,part,base,rate,weight,vw in obs:
        for c,value,w in zip(part,rate,weight):
            key=y,sigma,("USA" if area=="USA" else "foreign"),sector(c)
            extra[key][1 if metric=="pay" else 2].append(value*w)


def joint_limits(y,b,cells,detail):
    """All covered and omitted moments vary jointly. They have disjoint supports."""
    for row in detail[1:]:
        year,partition,metric,scope,sigma=row[:5]
        if y!=year or partition!="fine" or scope not in ("covered","ex_MAR"):
            continue
        if scope=="ex_MAR" and metric=="pay":
            continue
        unknown={n[:3] for n,x in zip(b.node,b.emp if metric=="emp" else b.pay) if x is None}
        if scope=="ex_MAR":
            unknown.add("MAR")
        active=[c for c in cells if c.out and c.area in unknown]
        k=SIGMA.index(sigma)
        z=[c.dx[k] if metric=="emp" else c.dx[k]*c.va/c.out for c in active]
        if metric=="pay":
            check(all(c.va>=0 for c in active),"ROW VA cap")
        pos=fsum(v for v in z if v>0)
        neg=fsum(v for v in z if v<0)
        for j,(rule,lo,hi) in enumerate((("output",row[6],row[6]),("twofold",row[8],row[9]),
                                          ("unrestricted",row[10],row[11]))):
            if lo<=0<=hi:
                limit=0.
            elif lo>0 and neg<0:
                limit=-lo/neg
            elif hi<0 and pos>0:
                limit=-hi/pos
            else:
                limit=None
            cap=10000 if metric=="emp" else 1
            yield [year,metric,scope,sigma,rule,len(active),sum(v>0 for v in z),sum(v<0 for v in z),
                   pos,neg,lo,hi,limit,cap,lo+neg*cap,hi+pos*cap]



def generate():
    diag=[["year","metric","node","group_total","detail_sum","gap","factor"]]
    detail=[["year","partition","metric","block","sigma","initial","output_weighted",
             "positive_VA_weighted","twofold_low","twofold_high","unrestricted_low",
             "unrestricted_high","free_share_to_tie"]]
    macro=[["year","sigma","P","p_USA_E","q_USA_E","x0_USA_E","dx_USA_E","va_USA",
            "va_covered","tax","residual"]]
    joint=[["year","metric","block","sigma","rule","active_unknown","n_pos","n_neg","sum_pos","sum_neg",
            "low","high","cap_to_tie","test_cap","joint_low","joint_high"]]
    extra=defaultdict(lambda:[[],[],[]])
    for y in YEARS:
        b=Accounts.load(y)
        cells,satellite,run=load(y)
        verify(y,b,cells,run,macro)
        for fine in (False,True):
            for metric in ("pay","emp"):
                groups=list(clusters(b,cells,satellite,metric,fine,diag))
                for k,sigma in enumerate(SIGMA):
                    obs=list(allocations(groups,k))
                    if fine:
                        contributions(y,sigma,cells,extra,metric,obs)
                    for scope in ("USA","E","foreign","covered","ex_MAR"):
                        def include(area,g):
                            return (scope=="covered" or (scope=="USA" and area=="USA") or
                                    (scope=="foreign" and area!="USA") or
                                    (scope=="ex_MAR" and area!="MAR") or
                                    (scope=="E" and area=="USA" and g in ("C26","E")))
                        subset=[r for r in obs if include(*r[:2])]
                        detail.append(aggregate(y,"fine" if fine else "pooled",scope,
                                                metric,sigma,subset))
        joint.extend(joint_limits(y,b,cells,detail))
    industry=[["year","sigma","region","sector","dx","pay","emp"]]
    for keys,series in sorted(extra.items()):
        industry.append([*keys,*[fsum(v) for v in series]])
    return {"joint.csv":table(joint),"allocation.csv":table(detail),"composition.csv":table(diag),
            "detail.csv":table(macro),"industries.csv":table(industry)}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    opts=p.parse_args()
    put(generate(),ROOT/"results",opts.write)
    print("detailed exposure tables OK")
