"""Independent C4f checks. Run python3 -B verify.py from the review folder."""
import csv
from decimal import Decimal as D, localcontext
import hashlib
import io
from itertools import product
from pathlib import Path
import sys

from enclose import BASE, Q, STARTS, DATES, kernels, window, post, low, high
from witness import TARGETS, population, five_states, simulate, fixed
from critical import DEN, UNIT, OBJECTIVES, NANO, calendar, signed_slack, full_cover
from cross import check_source
from small import check_small


def verify_hashes():
    for name in ("FIRST.sha256","SHA256SUMS"):
        count=0
        for line in (BASE/name).read_text(encoding="utf-8").splitlines():
            digest,file=line.split(maxsplit=1)
            assert hashlib.sha256((BASE/file).read_bytes()).hexdigest()==digest,file
            count+=1
        print("Verified",count,"hashes in",name,flush=True)


def exhaustive(K,margin,a):
    """For the limiting separate-control start, do not prune any N sequence."""
    i=TARGETS[True]
    rows=K[i:i+59]
    prefix=(0,0)
    for row in rows[:24]:
        x=high(prefix,row[-1,1]); y=high(prefix,row[1,1])
        prefix=tuple(map(max,zip(x,y)))
    options=[]
    for signs in product((-1,1),repeat=11):
        h,f=prefix,(0,0)
        for t,n in enumerate(signs,start=24):
            table=rows[t][1,n]
            h=high(h,table,0)
            f=low(f,table)
        options.append((post(rows,True,[h],f),signs))
    options.sort()
    assert options[0][1]==tuple(n for u,n in a[i+24:i+35])
    assert signed_slack(options[0][0],margin)>0
    return options[1][0]


def make():
    with localcontext() as ctx:
        ctx.prec=72
        return _make()


def _make():
    output=io.StringIO()
    out=csv.writer(output,lineterminator="\n")
    out.writerow(("family","margin_billionths","lower_n","upper_n","budget_denominator",
                  "start","lower_slack_n","upper_slack_n","slack_denominator",
                  "minimum_pre","minimum_overlap","minimum_late","gap_denominator",
                  "minimum_dominance","Q","nodes","max_pre_vertices",
                  "second_overlap_choice_floor","negative_fixed","ties_1e9_fixed"))
    cases=set()
    for row in (BASE/"pilots.txt").read_text().splitlines():
        flag,m,l,u,*rest=row.split()
        wide=flag=="True"
        margin,lo,hi=map(int,(m,l,u))
        assert hi-lo==1
        cases.add((wide,margin))
        i=TARGETS[wide]
        a=calendar(wide,margin)
        K=kernels(lo,DEN)
        data=full_cover(K,wide,margin)
        best=min(STARTS,key=lambda j:data[j][0])
        assert best==i
        lower=signed_slack(data[i][0],margin)
        nodes=sum(z[-1] for z in data)
        second=""
        if wide and margin in (0,10**7):
            second=exhaustive(K,margin,a)
        K=kernels(hi,DEN)
        _,h,path=simulate(K,i,a)
        upper=signed_slack(h,margin)
        assert lower>0>upper
        assert [lower,upper,nodes]==list(map(int,rest))
        for order,peak in ((0,59),(2,35)):
            assert all(v[order+1]<path[peak][order] for j,v in enumerate(path) if j!=peak)
        if margin in (0,10**7):
            probs,err=population(hi,DEN,a)
            actual,_=five_states(i,probs,path)
            assert actual+D(margin)/NANO<0
        direct=fixed(K,a)
        opposite=sum(r[-2]<0 for r in direct)
        ties=sum(r[-1]==0 for r in direct)
        assert min(row[4] for row in data)>0
        out.writerow(("separate" if wide else "common",margin,lo,hi,DEN,DATES[i],lower,upper,
                      UNIT*NANO,*(min(v[k] for v in data) for k in range(1,4)),UNIT,
                      min(v[4] for v in data),Q,nodes,max(v[5] for v in data),second,opposite,ties))
        if margin==0:
            for n,d,num,ambiguous in ((61298 if wide else 78319,10**5,1,0),(1,1,9 if wide else 3,0)):
                reports=fixed(kernels(n,d),a)
                assert sum(r[-2]<0 for r in reports)==num
                assert sum(r[-1]==0 for r in reports)==ambiguous
    assert cases==set(product((True,False),OBJECTIVES))
    return output.getvalue()


def main():
    if not __debug__:
        raise RuntimeError("Assertions must remain enabled")
    verify_hashes()
    check_small()
    print("Small exact tests passed.",flush=True)
    expected=(BASE/"bounds.csv").read_bytes()
    assert make().encode("utf-8")==expected
    print("Eight independent covers and upper schedules checked.",flush=True)
    n,h,error=check_source()
    print(f"Matched {n} transport rows and {h} hazard rows, largest hazard discrepancy {error:.4e} pp.")


if __name__=="__main__":
    main()
