"""Audit written against design and inputs before inspecting predecessor methods.

Use general two-dimensional linear constraint intersections. No imports from
the implementation being reviewed. The date histories are constructed from
integer cohorts. No individual records are involved.
"""
import csv
import hashlib
import itertools
import json
from decimal import Decimal
from fractions import Fraction as Q
from pathlib import Path

ROOT=Path(__file__).resolve().parent
Z=Q(0)
O=Q(1)
GROUPS=(Q(1,20),Q(1,10),Q(1,4))
KAPPAS=(1,3,10,None)
EPS=Q(1,2000)


def read(name):
    with (ROOT/name).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))


def range_rates(f, d, cap=None):
    """Min and max first-cell rate using the moment f*u+(1-f)*v = d."""
    if not (Z < f < O and Z <= d <= O and (cap is None or cap>=1)):
        raise ValueError("invalid audit inputs")
    inequalities=[(1,0,1),(-1,0,0),(0,1,1),(0,-1,0)]
    if cap is not None:
        inequalities += [(1,-cap,0),(-cap,1,0)]
    eq=(f,1-f,d)
    feasible=[]
    for a,b,c in inequalities:
        det=eq[0]*b-a*eq[1]
        if det==0:
            continue
        u=(d*b-c*eq[1])/det
        v=(f*c-a*d)/det
        if all(aa*u+bb*v<=cc for aa,bb,cc in inequalities):
            assert f*u+(1-f)*v==d
            feasible.append(u)
    if not feasible:
        raise ArithmeticError("empty interval")
    return min(feasible),max(feasible)


def endpoint(f,d,cap=None):
    return tuple(f*x/d for x in range_rates(f,d,cap))


def uncovered(p,q):
    return tuple(1-u for u in reversed(range_rates(q,p)))


def exhaustive(nmax=14):
    """Check exact continuous intervals against all integer mass allocations."""
    cells=0
    supports=0
    for n in range(2,nmax+1):
        for nf in range(1,n):
            for nd in range(1,n+1):
                for k in KAPPAS:
                    observed=[]
                    for a in range(nf+1):
                        for b in range(n-nf+1):
                            if a+b!=nd: continue
                            u,v=Q(a,nf),Q(b,n-nf)
                            if k is not None and (u>k*v or v>k*u): continue
                            cells+=1
                            observed.append(a)
                    lo,hi=endpoint(Q(nf,n),Q(nd,n),k)
                    valid=[x for x in range(nd+1) if lo*nd<=x<=hi*nd]
                    assert sorted(observed)==valid, (n,nf,nd,k,observed,valid)
                    if k is None:
                        assert lo*nd==min(observed) and hi*nd==max(observed)
                        assert uncovered(Q(nd,n),Q(nf,n))==(1-Q(max(observed),nf),1-Q(min(observed),nf))
                    supports+=1
    return {"n_max":nmax,"integer_tables":cells,"support_comparisons":supports}


def delivery(z):
    """Pay a common fraction of one unit to every reachable person."""
    potential=Q(4,5)*z
    budget=Q(2,5)
    markup=Q(21,20)
    amount=min(O,budget/(potential*markup)) if potential else Z
    return (potential,amount,1-potential*amount,markup*potential*amount)


def histories():
    """Ten new jobless each month. One in ten is in the focal subgroup."""
    out=[]
    for delay in (0,9):
        paid=set()
        entered=set()
        stock=[]
        for month in range(12):
            cohort={(t,i) for i in range(10) for t in range(month-9,month+1)}
            new={(month,i) for i in range(10)}
            received={(t,i) for t,i in cohort if t==month-delay}
            target={(t,i) for t,i in cohort if i==0}
            paid |= received
            entered |= new
            stock.append((len(cohort),len(received),len(target),len(target&received),len(new&received)))
        assert len(set(stock))==1
        out.append({"delay_months":delay,"unemployed":stock[0][0],"recipients":stock[0][1],
                    "target_unemployed":stock[0][2],"target_recipients":stock[0][3],
                    "new_paid_immediately":stock[0][4],"annual_distinct_recipients":len(paid),
                    "annual_entering":len(entered)})
    assert out[0]["annual_distinct_recipients"]==out[1]["annual_distinct_recipients"]==120
    assert [o["new_paid_immediately"] for o in out]==[10,0]
    return out


def decimal(x):
    return round(float(x),10)


def run():
    raw=read("inherited-inputs.csv")
    audit=[]
    for row in raw:
        p=Q(row["unemployment_2023_pct"])/100
        f=1-Q(row["informal_2024_pct"])/100
        for q in GROUPS:
            for k in KAPPAS:
                z=endpoint(f,q,k)
                w=[delivery(x) for x in z]
                right=min(O,p+EPS)
                lo,hi=uncovered(p,q)
                stress=[uncovered(min(O,v),q)[0] for v in
                        (right,right*Q(6,5),right/Q(4,5),right/Q(6,5))]
                audit.append([row["area"],decimal(q),k or "free",
                     *map(decimal,[lo,hi,*stress,*z,w[0][0],w[1][0],w[1][2],w[0][2]])])
    inr=[]
    for r in read("inherited-india.csv"):
        inr.append((r["fiscal_year"],Q(int(r["rupees"]),int(r["beneficiaries"]))))
    payments=read("inherited-payments.csv")
    for row,(year,v) in zip(payments,inr,strict=True):
        assert row["fiscal_year"]==year
        assert abs(Q(row["INR_per_beneficiary"])-v)<=Q(1,10**8)
    return {"format":["area","mass","factor","stock_uncov_min","stock_uncov_max",
                     "min_display","min_120pct_display","min_if_observed_80pct_true",
                     "min_if_observed_120pct_true","formal_min","formal_max",
                     "reach_min","reach_max","residual_min","residual_max"],
            "endpoints":audit,"indian_means":[[yr,decimal(v)] for yr,v in inr],
            "exhaustive":exhaustive(),"paired_histories":histories()}


def main():
    import sys
    s=json.dumps(run(),ensure_ascii=False,indent=1,sort_keys=True)+"\n"
    path=ROOT/"independent.json"
    if "--write" in sys.argv:
        path.write_text(s,encoding="utf-8")
    if path.read_text(encoding="utf-8")!=s:
        raise SystemExit("independent reference changed")
    print("PASS independent reference")


if __name__=="__main__":
    main()
