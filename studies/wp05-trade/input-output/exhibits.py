"""Generate article tables and plot data from the released accounts and results."""
import argparse
from decimal import Decimal, ROUND_FLOOR, ROUND_CEILING
from extract import ROOT, put, render
from experiment import SIGMA
from ledger import Accounts, Table, Shock, read_csv, check, dot, demand
from rivals import content


def records(name,year=2022):
    return [r for r in read_csv(ROOT/"results",name+".csv") if int(r["year"])==year]


def one(rows,**items):
    data=[r for r in rows if all(str(v)==r[k] for k,v in items.items())]
    check(len(data)==1,f"no single record for {items}")
    return data[0]


def n(x,places=3,factor=1):
    return "$"+f"{float(x)*factor:.{places}f}"+"$"


def outward(x,upper):
    d=Decimal(x).quantize(Decimal("0.0001"),rounding=ROUND_CEILING if upper else ROUND_FLOOR)
    return "$"+str(d)+"$"


def grid(head,rows,left=1):
    count=len(head)
    check(all(len(row)==count for row in rows),"uneven table")
    fmt="@{\\extracolsep{\\fill}}"+"l"*left+"r"*(count-left)+"@{}"
    out=["\\begin{tabular*}{\\linewidth}{"+fmt+"}",r"\toprule",
         " & ".join(head)+r"\\",r"\midrule"]
    for row in rows:
        out.append(" & ".join(row)+r"\\")
    out+=[r"\bottomrule",r"\end{tabular*}"]
    return ("\n".join(out)+"\n").encode()


def figures():
    t=Table(Accounts.load(2022))
    s=Shock(t)
    m=[["sigma","producer","uspay","pay","usemp","emp","price"]]
    selectors=(("pay","USA"),("pay","covered"),("emp","USA"),("emp","covered"))
    series=[content(s,*f) for f in selectors]
    for step in range(121):
        sigma=step/10
        q,p=demand(t.b,s.pE,sigma,1.)
        funds=[a*b for a,b in zip(q,s.pE)]
        producer=.8*dot(t.LE[t.D],q)/s.x0[t.D]-1.
        ratios=[dot(u,funds)/base-1. for base,u in series]
        m.append([f"{sigma:.1f}",*[f"{100*v:.8f}" for v in (producer,*ratios,p-1.)]])
    a=[["gamma","US","covered","without","us_upper","floor"]]
    rows=records("retained")
    incoming=[one(rows,technology=tech,metric="emp",block=block,bundle="foreign")
              for tech,block in (("main","USA"),("main","covered"),("main","ex_MAR"),
                                 ("fine","USA"),("fine","ex_MAR"))]
    def value(r,key,z):
        h,mu,old,required=map(float,(r["saving"],r["mu"],r["x0_US_E"],r["required"]))
        return h*old*(z*float(r[key])-required)/(1.-z*h*mu)
    for j in range(101):
        z=j/100
        inputs=("center","center","center","free_high","free_low")
        a.append([f"{z:.2f}",*[f"{value(r,k,z):.8f}" for r,k in zip(incoming,inputs)]])
    return {"switch.csv":render(m),"bundles.csv":render(a)}


def make():
    files=figures()
    d=records("scenarios")
    rows=[]
    for k in SIGMA:
        r=one(d,case="main",sigma=k)
        rows.append([str(k),n(r["share_USA_E"],2,100),n(r["pay_USA"],2,1000),
                     n(r["pay_covered"],2,1000),n(r["emp_E"]),n(r["emp_USA"]),
                     n(r["emp_covered"]),n(r["va_USA"],2,1000)])
    files["orders.tex"]=grid([r"$\sigma$",r"US \%",r"$\Delta W_U$",r"$\Delta W_{80}$",r"$\Delta N_D$",r"$\Delta N_U$",
                              r"$\Delta N_{68}$",r"$\Delta V_U$"],rows)
    rows=[]
    for metric,label in (("pay","Compensation"),("emp","Persons"),("va","Value added")):
        for year in (2022,2019):
            c=records("certificate",year)
            def print_cross(block):
                row=one(c,measure=metric,block=block)
                k=row["crossing"]
                if k in ("up","down"):
                    center=(int(row["sigma_lo_ticks"])+.5)/8388608
                    return "$"+f"{center:.4f}"+("\\"+k+"arrow")+"$"
                return "$+$" if k=="positive" else "$-$"
            rows.append([label,str(year),*[print_cross(g) for g in
                                          ("E","suppliers","USA","foreign","covered")]])
    files["signs.tex"]=grid(["Outcome","Year","US E","US M+R","US","Foreign","Chain"],rows,2)
    rows=[]
    for region,name in [("E","US E"),("USA_M","US M"),("USA_R","US R"),
                        ("USA","United States"),("foreign_E","Foreign E"),("foreign_M","Foreign M"),
                        ("foreign_R","Foreign R"),("covered","Covered chain")]:
        r=one(records("channels"),block=region,metric="emp",sigma=4)
        w=one(records("channels"),block=region,metric="pay",sigma=4)
        rows.append([name,*[n(r[c]) for c in ("intensity","scale","switch","change")],
                     n(w["change"],2,1000)])
    files["channels.tex"]=grid(["Scope","Intensity","Scale","Switching",r"$\Delta N$",r"$\Delta W$"],rows)
    rows=[]
    for k in (1,4,8):
        for metric,block,name in [("emp","USA","US persons"),("emp","covered","Persons, 68"),
                                  ("pay","USA","US pay"),("pay","covered","Pay, 80")]:
            s=one(d,case="main",sigma=k)
            r=one(records("allocation"),metric=metric,block=block,partition="fine",sigma=k)
            p=one(records("allocation"),metric=metric,block=block,partition="pooled",sigma=k)
            def value(v):
                return n(v,3,1000 if metric=="pay" else 1)
            def interval(label):
                return "["+value(r[label+"_low"])+", "+value(r[label+"_high"])+"]"
            rows.append([str(k),name,value(s[metric+"_"+block]),value(p["output_weighted"]),
                         value(r["output_weighted"]),interval("twofold"),interval("unrestricted")])
    files["allocation.tex"]=grid([r"$\sigma$","Scope","Main","Pooled","Finer","Half to twice",
                                  "Only totals"],rows,2)
    rows=[]
    for case,label in (("main","US only"),("a10","10\\% cut"),("a40","40\\% cut"),
                       ("tau50","Half passed"),("eta0","Fixed index"),("eta2","Elastic index"),
                       ("joint","80 producers"),("local","Local only"),("merged","Foreign pooled"),
                       ("local_rounds","Local rounds")):
        row=[label]
        for k in (4,8):
            u=one(d,case=case,sigma=k)
            row.extend([n(u["pay_USA"],2,1000),n(u["emp_USA"]),n(u["emp_covered"])])
        rows.append(row)
    files["variants.tex"]=grid(["Alternative",r"$\Delta W_U(4)$",r"$\Delta N_U(4)$",r"$\Delta N_{68}(4)$",
                              r"$\Delta W_U(8)$",r"$\Delta N_U(8)$",r"$\Delta N_{68}(8)$"],rows)
    rows=[]
    for k in SIGMA:
        s=one(d,case="main",sigma=k)
        row=[str(k),n(s["va_USA"],2,1000),n(float(s["va_USA"])-float(s["pay_USA"]),2,1000)]
        for mobile in (.5,1):
            cells=[v for v in records("claims") if int(v["sigma"])==k and float(v["mobile"])==mobile]
            row+=[n(min(float(v["claim_US_low"]) for v in cells),2,1000),
                  n(max(float(v["claim_US_high"]) for v in cells),2,1000)]
        rows.append(row)
    files["claims.tex"]=grid([r"$\sigma$",r"$\Delta V_U$",r"$\Delta B_U$",
                              r"Low, $\theta=.5$",r"High, $.5$",r"Low, $\theta=1$",r"High, $1$"],rows)
    rows=[]
    for year in (2022,2019):
        for bundle,label in (("foreign","Foreign"),("domestic","Domestic"),("foreign_E","Foreign E")):
            r=one(records("retained",year),metric="emp",technology="main",block="covered",bundle=bundle)
            u=one(records("retained",year),metric="emp",technology="main",block="USA",bundle=bundle)
            p=one(records("retained",year),metric="pay",technology="main",block="covered",bundle=bundle)
            rows.append([str(year),label,n(r["center"]),n(r["tie_center"],2,100),n(u["all"]),
                         n(r["quarter"]),n(r["all"]),n(p["all"],2,1000)])
    files["pair.tex"]=grid(["Year","Bundle",r"$n^\top Lm$",r"$\gamma^*$ \%",r"$\Delta N_U(1)$",
                            r"$\Delta N_{68}(.25)$",r"$\Delta N_{68}(1)$",r"$\Delta W_{80}(1)$"],rows,2)
    rows=[]
    for year in (2022,2019):
        for bundle,partition,label in (("foreign","pooled","Foreign, pooled"),
                        ("foreign","fine","Foreign, finer"),("foreign_E","fine","Foreign E, finer"),
                        ("domestic","fine","Domestic, finer")):
            r=one(records("bundle_bounds",year),bundle=bundle,partition=partition)
            rows.append([str(year),label,outward(r["US_upper"],True),outward(r["direct_low"],False),
                         outward(r["direct_high"],True),outward(r["ex_MAR_lower"],False),
                         outward(r["sufficient_share_strictly_above"],True)])
    files["proof.tex"]=grid(["Year","Bundle and totals",r"$U^+$",r"$d^-$",r"$d^+$",
                            r"$C^-$",r"$d^+/C^-$"],rows,2)
    return files


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    options=p.parse_args()
    put(make(),ROOT/"tables",options.write)
    print("article tables and plots OK")
