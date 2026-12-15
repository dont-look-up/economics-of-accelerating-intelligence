"""Optional large-source rebuild of detailed production by annual scenario.

Compile a small C++17 kernel once, then stream integer input coefficients
and benchmark demands. The default replay uses the published reduced
exposures and requires neither the compiler nor the external downloads.
"""
import argparse
from array import array
import csv
from decimal import Decimal
import io
from math import fsum
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from experiment import SIGMA
from extract import ROOT, YEARS, compress, units, render, put, sectors
from ledger import Accounts,check,demand,dot
from fetch import sources

K=1+len(SIGMA)
N=4050


def send(pipe,kind,values):
    data=array(kind,values)
    check(data.itemsize==8,"unexpected binary element size")
    data.tofile(pipe)


def receive(pipe,n):
    data=array("d")
    data.fromfile(pipe,n)
    return list(data)


def summarize(data, native, base, P, adjustment, x, diagnostics):
    year=base.year
    accounts=[["node","out","va","tls","cost_gap"]]
    pieces={g:[["node","p","x0",*("dx_"+str(s) for s in SIGMA)]] for g in ("goods","rest")}
    for i,n in enumerate(native["nodes"]):
        accounts.append([n,*[native[k][i] for k in ("output","va","tax","gap")]])
        section="goods" if n.split("_",1)[1].startswith("C") else "rest"
        out=x[i*K:(i+1)*K]
        pieces[section].append([n,f"{1.-adjustment[i]:.15f}",f"{out[0]:.15e}",
                                *[f"{v-out[0]:.15e}" for v in out[1:]]])
    data[f"{year}_accounts.csv"]=render(accounts)
    for key,rows in pieces.items():
        data[f"{year}_{key}.csv"]=render(rows)
    mfg=[["area","industry","pay_usd100k","emp_100"]]
    anc=native["ancil"]
    for a in (label[:3] for label in base.node[::3]):
        for s in sorted({k for _,_,k in anc if k.startswith("C") and k!="C"}):
            values=[]
            for metric in ("LABR","EMPN"):
                if (metric,a,s) not in anc:
                    values.append("")
                else:
                    v=Decimal(anc[metric,a,s])*10
                    check(v==int(v) and v>=0,"unsupported detailed cells")
                    values.append(int(v))
            mfg.append([a,s,*values])
    data[f"{year}_satellite.csv"]=render(mfg)
    det=[["year","first_column_norm","power","power_column_norm","price_steps",
          "price_gap_below_1e_15","quantity_steps","quantity_gap_below_1e_14",
          *("P_"+str(s) for s in SIGMA)]]
    a,b,c,d,e,f,g=diagnostics
    det.append([year,f"{a:.12f}",int(b),f"{c:.12f}",int(d),int(e<1e-15),
                int(f),int(g<1e-14),*[f"{p:.12f}" for p in P]])
    data[f"{year}_run.csv"]=render(det)


def run_one(program, source, year):
    base=Accounts.load(year)
    with (source/f"{year}_SML.csv").open(encoding="utf-8-sig") as f:
        labels=f.readline().strip().split(",")[1:N+1]
        for line in f:
            pass
    output=list(map(units,line.strip().split(",")[1:N+1]))
    check(line.startswith("OUT,") and len(output)==N,"gross output row")
    E=[i for i,n in enumerate(labels) if n.endswith("_C26")]
    D=labels.index("USA_C26")
    check([labels[i][:3] for i in E] == [n[:3] for n in base.node[::3]],"origin order")
    cut=base.pay[base.node.index("USA_E")]*1000/(5*output[D])
    w=[v/sum(base.gfcf) for v in base.gfcf[::3]]
    data={}
    native={}
    with subprocess.Popen([str(program)],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as child:
        try:
            send(child.stdin,"q",output)
            send(child.stdin,"d",[cut if i==D else 0 for i in range(N)])
            purchases=[]
            def supply(z):
                purchases.append(z[D])
                send(child.stdin,"q",z)
            coarse=compress(source,year,detail=supply,store=native)
            child.stdin.flush()
            diagnostics=receive(child.stdout,5)
            adjusted=receive(child.stdout,N)
            # Quantity balances depend only on the producer prices of the E origins.
            prices=[1.-adjusted[i] for i in E]
            cases=[demand(w,prices,k,1.) for k in SIGMA]
            q=[w]+[y for y,_ in cases]
            vector=[0.]*(K*N)
            for j,i in enumerate(E):
                for k in range(K):
                    vector[i*K+k]=q[k][j]
            send(child.stdin,"d",vector)
            child.stdin.flush()
            diagnostics+=receive(child.stdout,2)
            x=receive(child.stdout,N*K)
            unit_orders=[]
            for targets in ((n[:3]!="USA" for n in labels),
                            (n[:3]=="USA" for n in labels),
                            (n[:3]!="USA" and n.endswith("_C26") for n in labels)):
                amounts=[v if flag else 0 for v,flag in zip(purchases,targets)]
                order_total=sum(amounts)
                unit_orders.append([u/order_total for u in amounts])
            send(child.stdin,"d",(v for line in zip(*unit_orders) for v in line))
            child.stdin.close()
            extra_steps,extra_gap=receive(child.stdout,2)
            extra=receive(child.stdout,3*N)
            check(child.wait()==0 and not child.stdout.read(),"native kernel")
        except BaseException:
            child.kill()
            raise
    put(coarse,ROOT/"data",False)
    check(native["nodes"]==labels and native["output"]==output,"native labels")
    check(min(x)>=0 and min(adjusted)>=0 and max(adjusted)<1,"price domain")
    check(diagnostics[2]<.95 and diagnostics[4]<1e-15 and diagnostics[6]<1e-14,
          "native norm or residual")
    # The shock is only at US C26. All omitted sources remain in production.
    unit=[(v+t+r)/y if y else 0. for v,t,r,y in
          zip(native["va"],native["tax"],native["gap"],output)]
    for k in range(K):
        net=dot(unit,x[k::K])-(cut*x[D*K+k] if k else 0.)
        check(abs(net-1.)<1e-10,"detailed budget")
    check(extra_gap<1e-14 and min(extra)>=0,"additional production")
    for k in range(3):
        check(abs(dot(unit,extra[k::3])-1.)<1e-10,"extra receipt balance")
    raw=[["node","sales_to_US_E","foreign","domestic","foreign_E"]]
    for i,label in enumerate(labels):
        raw.append([label,purchases[i],*[f"{v:.15e}" for v in extra[3*i:3*i+3]]])
    data[f"{year}_bundles.csv"]=render(raw)
    data[f"{year}_bundles_run.csv"]=render([["year","steps","residual_below_1e_14"],
                                            [year,int(extra_steps),int(extra_gap<1e-14)]])
    summarize(data,native,base,[p for _,p in cases],adjusted,x,diagnostics)
    return data


def compare(files,target):
    for name,content in files.items():
        expected=(target/name).read_bytes()
        if content==expected:
            continue
        if name.endswith(("accounts.csv","satellite.csv")):
            raise ValueError("source mismatch "+name)
        # Allow tiny compiler-dependent differences in floating-point outputs.
        def rows(raw):
            return csv.reader(io.StringIO(raw.decode("utf-8")))
        got,want=list(rows(content)),list(rows(expected))
        check(len(got)==len(want),"native rows")
        for a,b in zip(got,want):
            check(len(a)==len(b),"native columns")
            for v,w in zip(a,b):
                if v==w:
                    continue
                check(abs(float(v)-float(w))<=1e-12*max(1.,abs(float(v)),abs(float(w))),
                      f"{name} mismatch {v} {w}")


def rebuild(source,write):
    sources(source)
    (ROOT/"build").mkdir(exist_ok=True)
    target=ROOT/"detailed"
    with TemporaryDirectory(dir=ROOT/"build") as d:
        program=Path(d)/"multiply"
        subprocess.run([os.environ.get("CXX","c++"),"-O3","-std=c++17","-ffp-contract=off",
                        "-o",str(program),str(ROOT/"solve.cpp")],check=True)
        for y in YEARS:
            files=run_one(program,source,y)
            if write:
                put(files,target,True)
            else:
                compare(files,target)
            print(files[f"{y}_run.csv"].decode(),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,default=ROOT/"build/source")
    p.add_argument("--write",action="store_true")
    opts=p.parse_args()
    rebuild(opts.source,opts.write)
