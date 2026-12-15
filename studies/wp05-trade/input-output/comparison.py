"""Analyst's comparison of the independently frozen output with the main tables."""
from pathlib import Path
import argparse
import csv
import subprocess
import sys
from decimal import Decimal as F

ROOT=Path(__file__).resolve().parent
SCOPE={"US":"USA","otherUS":"suppliers","direct":"E","foreign":"foreign","covered":"covered"}
FAMILY={"people":"emp","pay":"pay"}
SIGNS={"positive":("1","1"),"negative":("-1","-1"),"up":("-1","1"),"down":("1","-1")}


def ensure(ok,msg):
    if not ok:
        raise ValueError(msg)


def read(name):
    with (ROOT/"results"/(name+".csv")).open(newline="",encoding="utf8") as f:
        return list(csv.DictReader(f))


def compare(lines):
    cert={(r["year"],r["measure"],r["block"]):r for r in read("certificate")}
    main={(r["year"],r["sigma"]):r for r in read("scenarios") if r["case"]=="main"}
    controls={r["year"]:r for r in read("checks") if r["method"]=="main"}
    origins=read("origins")
    error=[]
    def near(a,b):
        d=abs(F(a)-F(b))
        ensure(d<=F("0.00000000002"),(a,b,d))
        error.append(d)
    found=set()
    roots=set()
    annual=set()
    cases=set()
    for line in lines.splitlines():
        f=line.split()
        if len(f)>=2 and f[1]=="areas":
            year=f[0]
            annual.add(year)
            sample=[r for r in origins if r["year"]==year]
            ensure(int(f[2])==len(sample) and int(f[4])==sum(int(r["gfcf_usd100"])>0
                   for r in sample),"origin coverage")
            near(f[5].split("=")[1],next(r["weight"] for r in sample if r["origin"]=="USA"))
            near(f[6].split("=")[1],controls[year]["max_column_sum"])
        elif line.startswith("price_USA_E="):
            for token in f[:2]:
                near(token.split("=")[1],main[year,"0"]["p_USA_E"])
            near(f[2].split("=")[1],controls[year]["max_price_1"])
        elif f[0] in FAMILY:
            key=year,FAMILY[f[0]],SCOPE[f[1]]
            v=cert[key]
            found.add(key)
            near(f[2].split("=")[1],v["base_lo"])
            ensure((f[3],f[5])==SIGNS[v["crossing"]],"endpoint signs")
            n=int(f[9])
            ensure(n==int(bool(v["sigma_lo_ticks"])),"root count")
            if n:
                roots.add(key)
                a,b=map(F,f[10].split(".."))
                h=F(controls[year]["ticks_per_unit"])
                c,d=F(v["sigma_lo_ticks"])/h,F(v["sigma_hi_ticks"])/h
                # Independent printed endpoints have ten decimal places.
                margin=F("0.00000000005")
                ensure(max(a-margin,c)<=min(b+margin,d) and
                       max(b-a,d-c)<F("0.000001"),(key,a,b,c,d))
        elif f[0]=="sigma":
            names=f[1:]
        elif f[0].isnumeric():
            cases.add((year,f[0]))
            row=main[year,f[0]]
            values={"P":row["P"],"dOutput":row["dX"],"dVA":row["va_covered"],
                    "dTaxesResidual":F(row["tax"])+F(row["residual"])}
            values.update({a+"_"+b:row[x+"_"+y] for a,x in FAMILY.items() for b,y in SCOPE.items()})
            ensure(len(names)==len(f)-1,"observed columns")
            for k,v in zip(names,f[1:]):
                near(v,values[k])
    ensure(annual=={"2019","2022"} and len(found)==20 and cases==set(main),"missing test")
    print(f"Compared {len(found)} continuous sign tests, {len(roots)} overlapping brackets, "
          f"{len(cases)} scenarios and {len(error)} readings. Largest difference {max(error)}.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--replay",action="store_true")
    options=p.parse_args()
    frozen=(ROOT/"review/first.txt").read_text(encoding="utf8")
    compare(frozen)
    if options.replay:
        current=subprocess.check_output([sys.executable,"-B",str(ROOT/"review/independent.py"),str(ROOT)],
                                        text=True)
        if current!=frozen:
            print("Byte difference across runtimes. Applying the same numerical checks.")
            compare(current)
        else:
            print("Blind program rerun matches its frozen text.")
