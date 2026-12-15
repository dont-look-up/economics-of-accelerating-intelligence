"""Arm-by-wave counts implied by shared A.5 denominators alone."""
from itertools import product
from collections import defaultdict
from math import ceil, floor
from fractions import Fraction as Q
from tempfile import TemporaryDirectory
from pathlib import Path
import argparse

from arithmetic import HERE,read,save,verify

ITEMS=("applications","interviews","offers")
W=("1","2","3","pool")


def accepted(n,rates,sd):
    """Intervals for totals per employment and optional count columns."""
    out=[]
    for rate in rates:
        low,high=ceil((rate-Q(1,2000))*n),floor((rate+Q(1,2000))*n)
        if low>high:
            return None
        assert low==high
        out.append(low)
    if sd:
        if n<2:
            return None
        k=out[0]
        if not (sd-Q(1,2000))**2<=Q(k*(n-k),n*(n-1))<=(sd+Q(1,2000))**2:
            return None
    return tuple(out)


def matching(candidates,cols):
    # Restrict to the subset of columns wanted and intersect with pooled totals.
    grouped={}
    for w in W:
        grouped[w]=[(n,tuple(q[k] for k in cols)) for n,q in candidates[w].items()
                    if all(q[k] is not None for k in cols)]
    pooled=dict(grouped["pool"])
    for triple in product(*(grouped[w] for w in W[:3])):
        n=tuple(z[0] for z in triple)
        colsums=tuple(sum(v) for v in zip(*(z[1] for z in triple)))
        if pooled.get(sum(n))==colsums:
            yield n,tuple(z[1][0] for z in triple),colsums


def candidates(m,activity,maximum,with_sd):
    out={}
    for w in W:
        sd=Q(m["sd"+w]) if with_sd else None
        rates=[Q(m["mean"+w])]+[Q(activity[w][item]) for item in ITEMS]
        options={}
        for n in range(1,(maximum if w!="pool" else 3*maximum)+1):
            binary=accepted(n,rates[:1],sd)
            if binary is not None:
                extras=tuple((accepted(n,[r],None) or (None,))[0] for r in rates[1:])
                options[n]=binary+extras
        out[w]=options
    return out


def reconstruct(chapter,root):
    records=read(HERE,"moments")
    counts={r["arm"]:r for r in read(HERE/"first","response")}
    baseline={r["arm"]:int(r["n"]) for r in read(chapter,"response")}
    comparative={r["arm"]:r for r in read(HERE,"margin")}
    extra=read(HERE,"activity")
    summary=[]
    matrix=[]
    for r in records:
        arm=r["arm"]
        activity={a["wave"]:a for a in extra if a["arm"]==arm}
        for mode,with_sd in product(("reached","assigned"),(False,True)):
            top=int(counts[arm]["any"]) if mode=="reached" else baseline[arm]
            samples=candidates(r,activity,top,with_sd)
            counts_by_col={}
            for k,label in enumerate(ITEMS,1):
                counts_by_col[label]=sum(1 for _ in matching(samples,(0,k)))
            survivors=list(matching(samples,(0,1,2,3)))
            summary.append(dict(arm=arm,upper=mode,sample_sd=int(with_sd),
                          **counts_by_col,joint=len(survivors)))
            if len(survivors)==1 and mode=="reached" and not with_sd:
                n,k,totals=survivors[0]
                check=comparative[arm]
                positive=int(check["positive_apps"])
                assert abs(Q(totals[1],positive)-Q(check["positive_app_mean"]))<=Q(1,20)
                matrix.append(dict(arm=arm,n1=n[0],n2=n[1],n3=n[2],
                        employed1=k[0],employed2=k[1],employed3=k[2],
                        pooled_n=sum(n),pooled_employed=sum(k),
                        applications=totals[1],interviews=totals[2],offers=totals[3]))
    save(root,"consistency",summary)
    if len(matrix)!=4:
        return
    save(root,"reconstruction",matrix)
    # Re-run the reversal criterion by brute force over all integer completions.
    def group(which):
        take=[r for r in matrix if (r["arm"] in {"AI","combined"})==which]
        assigned=sum(baseline[r["arm"]] for r in take)
        return assigned,assigned-sum(r["n1"] for r in take),sum(r["employed1"] for r in take)
    t,mt,xt=group(True)
    u,mu,xu=group(False)
    alternatives=[]
    for a,b in product(range(mt+1),range(mu+1)):
        if (xt+a)*u<=(xu+b)*t:
            alternatives.append((Q(b,mu)-Q(a,mt),a,b))
    gap,a,b=min(alternatives)
    assert gap>0
    save(root,"reversal",[dict(no_ai_missing=mu,ai_missing=mt,added_no_ai=b,
        added_ai=a,minimum_rate_gap=gap,integer_completions=(mt+1)*(mu+1),
        with_nonpositive_difference=len(alternatives),new_ai_rate=Q(xt+a,t),
        new_no_ai_rate=Q(xu+b,u))])


def replay(chapter):
    for file in ("COUNTER-PLAN.sha256","COUNTER-CODE.sha256","COUNTER.sha256"):
        verify(HERE,file)
    with TemporaryDirectory() as d:
        root=Path(d)
        reconstruct(chapter,root)
        for f in (HERE/"counter").glob("*.csv"):
            assert f.read_bytes()==(root/f.name).read_bytes()
    print("Replayed A.5 counts without transferring other sample sizes")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--chapter",type=Path,default=HERE.parent)
    p.add_argument("--save",type=Path)
    a=p.parse_args()
    if a.save:
        a.save.mkdir(exist_ok=False)
        reconstruct(a.chapter,a.save)
    else:
        replay(a.chapter)
