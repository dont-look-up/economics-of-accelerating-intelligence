#!/usr/bin/env python3
"""Regenerate sealed audit outputs and compare against the main calculations.

Run python3 -B review/verify.py from the chapter, or supply its path as argument.
"""
import csv
import math
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys
import independent as audit
import challenge
from independent import HERE, F, HALF, need, read, stock, levels


def check_hashes(root, name):
    for line in (HERE/name).read_text(encoding="utf-8").splitlines():
        expected,file = line.split(maxsplit=1)
        need(sha256((root/file).read_bytes()).hexdigest()==expected, f"Input changed: {file}")


class Comparison:
    def __init__(self, results):
        self.path = results
        self.cells = self.rows = self.tables = 0

    def check(self, name, keys, expected):
        # Numeric columns follow the printed results' order. Keys are strings.
        path = self.path/(name+".csv")
        missing = {tuple(str(k) for k in key):tuple(row) for key,row in expected.items()}
        with path.open(newline="",encoding="utf-8") as src:
            table = csv.DictReader(src)
            cols = [c for c in table.fieldnames if c not in keys.split()]
            for row in table:
                key = tuple(row[c] for c in keys.split())
                need(key in missing,f"Unexpected {name} {key}")
                values = missing.pop(key)
                need(len(cols)==len(values),f"Columns in {name}")
                for field, value in zip(cols,values):
                    ok = math.isclose(float(row[field]),float(value),rel_tol=0,abs_tol=1e-8)
                    need(ok, f"{name} {key} {field}: {row[field]} vs {value}")
                    self.cells += 1
                self.rows+=1
        need(not missing,f"Missing {name} {list(missing)[:3]}")
        self.tables+=1


def compare_jp(inputs,report):
    for kind in ("duration","industry"):
        base = list(read(HERE/f"current_{kind}.csv"))
        update = list(read(inputs/f"jp_{kind}_update.csv"))
        need(base==update,f"Japanese {kind} update")
    sectors = list(csv.DictReader((inputs/"jp_residual.csv").read_text().splitlines()))
    need(len(set(d["sector"] for d in sectors))==len(sectors)==17,"sector frame")
    S,_,_,_,_=audit.jp_data(inputs,2026)
    allrows, diff, gaps, tests, series, slopes = ({} for _ in range(6))
    for v in (2025,2026):
        s,loss,_,m,recon = audit.jp_data(inputs,v)
        for _,y,h,p,q,d in recon:
            z=sum(s[y])
            tests[v,y,h]=[int(m[y]==h),z,p,q,d,z-p,z-q,100*d/z]
        for (y,h),ls in loss.items():
            if h==0:
                continue
            for g,agg in [("all",sum),("information",min),("rest",max)]:
                # The same element must be selected in both pairs. This shortcut
                # relies on the information group being smaller at every cutoff.
                need(s[y][0]<s[y][1] and ls[0]<ls[1],"industry order")
                z,d=agg(s[y]),agg(ls)
                allrows[v,y,g,h]=[y+m[y],z,d,z-d,100*(z-d)/z]
                refs = ([y-2] if (y-2,h) in loss else [])+([2024] if y==2025 else [])
                for ref in refs:
                    a,b=agg(s[ref]),agg(loss[ref,h])
                    ratio0,ratio1=(a-b)/a,(z-d)/z
                    se,ce=audit.midpoint(a,z,ratio0,ratio1)
                    diff[v,ref,y,g,h]=[z-a,d-b,z-d-a+b,100*(z/a-1),
                                        100*((z-d)/(a-b)-1),100*(ratio1-ratio0),se,ce]
            for ref in refs:
                i,r = [diff[v,ref,y,g,h] for g in ("information","rest")]
                gaps[v,ref,y,h]=[i[k]-r[k] for k in (3,4,5)]
        for h,category in ((0,"S"),(1,"K")):
            def lr(y):
                return math.log(float((s[y][0]-loss[y,h][0])/(s[y][1]-loss[y,h][1])))
            observed = 100*(lr(2024)-lr(2022))
            for a,b in (("",""),(2015,2019),(2019,2022)):
                target = 200*(lr(b)-lr(a))/(b-a) if a else 0
                slopes[v,category,a,b]=[observed,target,observed-target]
    for y in (2023,2024,2025):
        for h in range(2026-y+1):
            key = ("S" if not h else f"L{h}")+f"_{y}"
            total = sum(int(d[key]) for d in sectors)
            reference = S[y][1] if h==0 else allrows[2026,y,"rest",h][2]
            need(total==reference,"industry sum")
            series[y,key] = [reference,total,0]
    report.check("jp_cohorts","vintage march group h",allrows)
    report.check("jp_changes","vintage start end group h",diff)
    report.check("jp_gaps","vintage start end h",gaps)
    report.check("jp_table_checks","vintage march h",tests)
    report.check("jp_reconciliation","march field",series)
    report.check("jp_trend","vintage outcome benchmark_start benchmark_end",slopes)


def compare_kr(inputs,report):
    def rows(name):
        return {int(x["may"]):x for x in read(inputs/f"kr_{name}.csv")}
    youth,wide,five,totals = [rows(n) for n in ("15_29","15_34","five_year","ages")]
    old={}
    for y,d in wide.items():
        for key in "PT":
            d[key]=totals[y]["wide_"+key]
        old[y]={k:d[k]-youth[y][k] for k in d if k not in ("mean_months","may","edition")}
    for row in read(inputs/"kr_edition_checks.csv"):
        need(all(youth[row["may"]][k]==row[k] for k in "GEUHN"),"Korean overlap")
    level,windows,wait,split,work,groups,profile,mix,margin = ({} for _ in range(9))
    for age,panel in [("15_29",youth),("15_34",wide),("30_34",old)]:
        width=1 if age=="30_34" else HALF
        for y,d in panel.items():
            g,n,u,e,h,r,w,p,t=(d[k] for k in "GNUEHRWPT")
            level[y,age]=[g,e,g-u,n,u-n,r,g-u-r,t-g+u,100*t/p,100*g/p,*levels(d),
                          100*(g-u)/g,100*w/g,100*(h-w)/g,100*r/w,100*r/g,100*(g-u-r)/g,
                          100*d["below_N"]/d["below_G"],100*d["tertiary_N"]/d["tertiary_G"]]
            pairs=[("G",("H","N")),("G",("E","U")),("W",("left","R")),("W",audit.BINS)]
            pairs.extend((k,("below_"+k,"tertiary_"+k)) for k in "GNH")
            pairs.extend((k+"_G",(k+"_H",k+"_N")) for k in ("below","tertiary"))
            for base,key in pairs:
                label=age+"_"+"+".join(key)+"_vs_"+base
                margin[y,label]=[sum(d[z] for z in key)-d[base],(len(key)+1)*width]
            if age=="15_29":
                for c in audit.CUTS:
                    num,f,prob,allrate=audit.cuts(d,c)
                    wait[y,c]=[num,100*f,100*allrate,100*prob,d["mean_months"]]
                for key in "PGT":
                    margin[y,"5yr_"+key]=[sum(challenge.group(five[y],key))-d[key],2]
            if age=="30_34":
                for key in "PTG":
                    margin[y,"older_direct_"+key]=[totals[y]["direct_"+key]-d[key],3*HALF]
            for yy in (y-1,y-4):
                if yy not in panel:
                    continue
                a=panel[yy]
                def interval(z):
                    return list(zip(*(stock(z["G"]+i,z["U"]+j,z["N"]+k)
                                      for i,j,k in product((-width,width),repeat=3))))
                def alternate(z):
                    return stock(z["G"],z["G"]-z["E"],z["G"]-z["H"])
                names=("nonemployment","never","experienced_out","gap")
                for idx,(before,after) in enumerate(zip(interval(a),interval(d))):
                    windows[age,yy,y,names[idx]]=[levels(d)[idx]-levels(a)[idx],
                        min(after)-max(before),max(after)-min(before),alternate(d)[idx]-alternate(a)[idx]]
                if age!="15_29":
                    continue
                work[yy,y]=[t-a["T"],g-u-a["G"]+a["U"],e-a["E"],*audit.allocation(a,d)]
                for j,c in enumerate(audit.CUTS,1):
                    k0,f0,p0,z0=audit.cuts(a,c)
                    k1,f1,p1,z1=audit.cuts(d,c)
                    limits = [(k1+j*sign)/(g-sign)-(k0-j*sign)/(a["G"]+sign)
                              for sign in (-HALF,HALF)]
                    parts=audit.midpoint(p0,p1,f0,f1)
                    split[yy,y,c]=[100*z for z in (f1-f0,z1-z0,*limits,*parts)]
    for age,pop,rad in [("youth",youth,3*HALF),("older",old,3)]:
        x=pop[2026]["G"]-pop[2025]["G"]-totals[2026][age+"_change_G"]
        margin[2026,age+"_published_delta_G"]=[x,rad]
    def groups_at(y,m):
        if m=="N":
            heads,base,top = ("below","tertiary"),[youth[y][k+"_G"] for k in ("below","tertiary")],[
                                youth[y][k+"_N"] for k in ("below","tertiary")]
        else:
            heads=challenge.AGES
            base=challenge.group(five[y],"P")
            top=challenge.group(five[y],m)
        return {k:(a/sum(base),100*b/a) for k,a,b in zip(heads,base,top)}
    def raw(y,m):
        return 100*youth[y][m]/youth[y]["G" if m=="N" else "P"]
    for y in youth:
        record=[]
        for m in ("G","T"):
            fixed=groups_at(2022,m)
            same_age=sum(fixed[key][0]*val[1] for key,val in groups_at(y,m).items())
            record.extend((raw(y,m),same_age))
        profile[y,]=record
    for a,b in work:
        for m in "NGT":
            oldcell,newcell=groups_at(a,m),groups_at(b,m)
            composition,within=F(0),F(0)
            for key,(p0,r0) in oldcell.items():
                p1,r1=newcell[key]
                x,z=audit.midpoint(p0,p1,r0,r1)
                groups[a,b,m,key]=[p0,p1,r0,r1,z,x]
                composition+=x
                within+=z
            delta=raw(b,m)-raw(a,m)
            mix[a,b,m]=[delta,within,composition,delta-within-composition]
    report.check("kr_changes","age start end indicator",windows)
    report.check("kr_levels","may age",level)
    report.check("kr_waits","may cutoff",wait)
    report.check("kr_wait_changes","start end cutoff",split)
    report.check("kr_employment","start end",work)
    report.check("kr_groups","start end measure group",groups)
    report.check("kr_age_profile","may",profile)
    report.check("kr_composition","start end measure",mix)
    report.check("kr_margins","may check",margin)


def main():
    root = Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent
    for f in ("SCOPE","FIRST","CHALLENGE","DECISION"):
        check_hashes(HERE,f+".sha256")
    check_hashes(root,"BASE.sha256")
    check_hashes(root,"EXTRA.sha256")
    inputs = root/"inputs"
    outputs = {}
    audit.korea(inputs,outputs)
    audit.japan(inputs,outputs)
    for name,data in outputs.items():
        audit.expect_bytes(HERE/"first"/name,data)
    extras = challenge.build(inputs)
    for name,data in extras.items():
        audit.expect_bytes(HERE/"second"/name,data)
    report=Comparison(root/"results")
    compare_jp(inputs,report)
    compare_kr(inputs,report)
    print(f"Review rebuilt {len(outputs)} initial and {len(extras)} supplementary tables")
    print(f"Compared {report.cells} numeric cells in {report.rows} rows of {report.tables} main tables")


if __name__=="__main__":
    main()
