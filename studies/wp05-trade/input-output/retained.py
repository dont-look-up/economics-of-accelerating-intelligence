"""Equal prices and final demands with retention or extra current inputs."""
import argparse
from math import fsum
from collections import Counter
from allocation import load, clusters, interval
from experiment import table
from extract import ROOT, YEARS, put, sectors
from ledger import Accounts,Table,Shock,read_csv,multiply,dot,check

BUNDLES=("foreign","domestic","foreign_E")


def summarize(year,resolution,metric,area,bundle,bar,mu,h,initial,raw,
              center,doubled,free,row=0.):
    # Conditional on gamma and identical baseline prices, y denotes
    # measured persons or compensation per additional million of bundle.
    def delta(gamma,y):
        den=1.-gamma*h*mu
        check(den>0,"bundle viability")
        return initial*h*(gamma*y-bar)/den
    check(0.<h<1. and 0.<bar and h*mu<1. and free[0]-1e-10<=doubled[0]
          <=center+1e-10 and center-1e-10<=doubled[1]<=free[1]+1e-10,"rate order")
    points=[center,*doubled,*free]
    crossings=[bar/r if r>0 else None for r in points]
    # A threshold exceeding one is unattainable without outside funding.
    return [year,resolution,metric,area,bundle,bar,mu,h,initial,raw,*points,row,*crossings,
            delta(0.,center),delta(.25,center),delta(1.,center),
            delta(.25,free[0]),delta(.25,free[1]),delta(1.,free[0]),delta(1.,free[1]),
            delta(1.,doubled[1]+row)]


def coarse(t,s):
    i=t.D
    rows=[]
    for name in BUNDLES:
        select=[j for j in t.N if ((name=="domestic" and j in t.US)
                or (name=="foreign" and j not in t.US)
                or (name=="foreign_E" and j not in t.US and j in t.E))]
        raw=sum(t.base.Z[j][i] for j in select)
        u=[t.base.Z[j][i]/raw if j in select else 0. for j in t.N]
        lm=multiply(t.L,u)
        rho_bound=fsum(t.v[j]*lm[j] for j in t.N if t.base.pay[j] is None)
        check(abs(dot(t.v,lm)+dot(t.t,lm)+dot(t.r,lm)-1.)<1e-10,"bundle accounting")
        for metric,unit in (("pay",t.c),("emp",t.n)):
            for area,idx in (("covered",t.N),("USA",t.US),
                             ("ex_MAR",[j for j in t.N if not t.base.node[j].startswith("MAR_")])):
                if metric=="pay" and area=="ex_MAR":
                    continue
                point=fsum(unit[j]*lm[j] for j in idx)
                row=rho_bound if area=="covered" and metric=="pay" else 0.
                rows.append(summarize(t.base.year,"main",metric,area,name,unit[i]/t.c[i],lm[i],
                            s.h[i],s.x0[i],raw,point,(point,point),(point,point),row))
    return rows


def native(b,cells,sat):
    year=b.year
    bundles=read_csv(ROOT/"detailed",f"{year}_bundles.csv")
    info=read_csv(ROOT/"detailed",f"{year}_bundles_run.csv")[0]
    check(int(info["residual_below_1e_14"])==1,"bundle residual")
    check([c.area+"_"+c.industry for c in cells]==[row["node"] for row in bundles],"bundles")
    i=b.node.index("USA_E")
    idx=next(k for k,c in enumerate(cells) if c.area=="USA" and c.industry=="C26")
    h=b.pay[i]*1000/(5*b.X[i])
    present=Counter()
    for c,r in zip(cells,bundles):
        present[c.area+"_"+sectors(c.industry)]+=int(r["sales_to_US_E"])
    check([present[g] for g in b.node]==[z[i] for z in b.Z],"native purchase links")
    rows=[]
    for label in BUNDLES:
        lm=[float(r[label]) for r in bundles]
        check(min(lm)>=0 and abs(fsum((c.va+c.tax+c.gap)*v/c.out for c,v in
              zip(cells,lm) if c.out)-1.)<1e-10,"unit bundle closure")
        byid={(c.area,c.industry):v for c,v in zip(cells,lm)}
        cap=fsum(c.va*v/c.out for c,v in zip(cells,lm) if c.area=="ROW" and c.out)
        raw=sum(z for group,z in present.items() if
                (label=="foreign" and not group.startswith("USA_")) or
                (label=="domestic" and group.startswith("USA_")) or
                (label=="foreign_E" and not group.startswith("USA_") and group.endswith("_E")))
        for metric in ("pay","emp"):
            bar=1. if metric=="pay" else (b.emp[i]*1000/b.pay[i])
            for detailed in (False,True):
                obs=[]
                for area,g,total,sub in clusters(b,cells,sat,metric,detailed,[]):
                    if total==0:
                        continue
                    exposure=[total*1e4*byid[c.area,c.industry]/c.out for c in sub]
                    output=sum(c.out for c in sub)
                    weights=[c.out/output for c in sub]
                    obs.append((area,g,sub,None,exposure,weights,None))
                for block in ("covered","USA","ex_MAR"):
                    if metric=="pay" and block=="ex_MAR":
                        continue
                    select=[r for r in obs if block=="covered" or (r[0]=="USA" and block=="USA")
                            or (r[0]!="MAR" and block=="ex_MAR")]
                    center=fsum(dot(values,w) for *_,values,w,_ in select)
                    double,free=interval(select,2.),interval(select,None)
                    row=cap if metric=="pay" and block=="covered" else 0.
                    rows.append(summarize(year,"fine" if detailed else "pooled",metric,block,
                                          label,bar,lm[idx],h,cells[idx].x,raw,center,double,free,row))
    return rows


def generate():
    rows=[["year","technology","metric","block","bundle","required","mu","saving","x0_US_E",
           "purchases_usd100","center","two_low","two_high","free_low","free_high","ROW_cap",
           "tie_center","tie_at_two_low","tie_at_two_high","tie_at_free_low","tie_at_free_high",
           "retain","quarter","all","quarter_free_low","quarter_free_high","all_free_low",
           "all_free_high","all_two_high_plus_ROW"]]
    for year in YEARS:
        t=Table(Accounts.load(year))
        rows+=coarse(t,Shock(t))
        cells,sat,_=load(year)
        rows+=native(t.base,cells,sat)
    caps=[["year","bundle","purchases_usd100","savings_usd100","a","unit_ratio_all",
           "gamma_at_double","max_gamma_within_double"]]
    for year in YEARS:
        b=Accounts.load(year)
        for bundle in BUNDLES:
            purchases=next(r[9] for r in rows if r[0]==year and r[4]==bundle)
            for a in (.1,.2,.4):
                total=a*b.pay[b.node.index("USA_E")]*1000
                gamma=purchases/total
                caps.append([year,bundle,purchases,round(total),a,1.+1./gamma,gamma,min(1.,gamma)])
    return {"retained.csv":table(rows),"bill.csv":table(caps)}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    put(generate(),ROOT/"results",args.write)
    print("equal-price switches OK")
