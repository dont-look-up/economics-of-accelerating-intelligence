"""Extremal allocations of observed error counts and a hypothetical iid diagnostic."""
import argparse
from collections import defaultdict
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations_with_replacement, product
from math import comb
from pathlib import Path


BASE=Path(__file__).resolve().parent


def save(folder,title,rows):
    def show(x):
        if isinstance(x,D):
            return format(x,".14g")
        if type(x) is bool:
            return int(x)
        if isinstance(x,F):
            return str(x)
        return x
    rows=list(rows)
    with (folder/(title+".csv")).open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(rows[0])
        for x in rows:
            assert tuple(x)==tuple(rows[0])
            w.writerow(map(show,x.values()))


def failures(n,e,tau):
    # Stable direct sum only for a handful of reported events.
    return sum(comb(n,j)*tau**j*(1-tau)**(n-j) for j in range(e+1))


def reference(data,q):
    with localcontext() as ctx:
        ctx.prec=48
        alpha=D("0.05")
        threshold=1/D(q)
        z=1
        while failures(z,0,threshold)>=alpha:
            z+=1
        assert failures(z-1,0,threshold)>=alpha>failures(z,0,threshold)
        for r in data:
            n,e=int(r["sentences"]),int(r["flagged"])
            a,b=D("1e-20"),1/D(10)
            for _ in range(125):
                m=(a+b)/2
                if failures(n,e,m)<alpha:
                    b=m
                else:
                    a=m
            assert failures(n,e,a)>=alpha>=failures(n,e,b)
            if not e:
                assert abs((1-alpha**(1/D(n)))-b)<D("1e-30")
            else:
                assert n==100000 and e==3
                # Check the independent recurrence for the left tail mass.
                mass=(1-b)**n
                tail=mass
                for j in range(e):
                    mass*=b*(n-j)/((1-b)*(j+1))
                    tail+=mass
                assert abs(tail-alpha)<D("1e-30")
            lim=(a+b)/2
            yield dict(series=r["case"],n=n,observed=e,detected_pct=D(e*100)/n,
                       reference_pct=threshold*100,tail_at_cutoff=failures(n,e,threshold),
                       upper95_pct=lim*100,strictly_below=lim<threshold,
                       sensitivity_at_tie=lim/threshold,n_zero=z)


def intervals(e,q,allclear,n,docs=3):
    """Return every feasible combination of lengths as independent integer intervals."""
    for y in combinations_with_replacement(range(e+1),docs):
        if sum(y)!=e:
            continue
        for passed in product((0,1),repeat=docs):
            if allclear:
                if any(bool(v)==bool(p) for v,p in zip(y,passed)):
                    continue
                lo=[max(1,v) for v in y]
                hi=[n]*docs
            else:
                lo=[q*v+1 if p else max(1,v) for v,p in zip(y,passed)]
                hi=[n if p else q*v for v,p in zip(y,passed)]
            if any(l>u for l,u in zip(lo,hi)) or sum(lo)>n or sum(hi)<n:
                continue
            def ss(values,k):
                return sum(v for v,p in zip(values,passed) if k==p)
            low=max(ss(lo,1),n-ss(hi,0))
            high=min(ss(hi,1),n-ss(lo,0))
            assert 0<=low<=high<=n
            def witness(v):
                use=lo.copy()
                for k,need in enumerate([n-v,v]):
                    left=need-ss(use,k)
                    for i,ok in enumerate(passed):
                        if k==ok:
                            plus=min(left,hi[i]-lo[i])
                            use[i]+=plus
                            left-=plus
                    assert not left
                assert sum(use)==n and sum(y)==e and ss(use,1)==v
                for count,size,p in zip(y,use,passed):
                    assert size>=max(1,count) and p==int(count==0 if allclear else q*count<size)
                return "/".join(map(str,use))+" | "+"/".join(map(str,y))
            yield sum(passed),low,high,witness(low),witness(high)


def collect(entries):
    d=defaultdict(list)
    for passed,a,b,left,right in entries:
        d[passed].append((a,b,left,right))
    for k,v in sorted(d.items()):
        lower=upper=None
        for a,b,left,right in sorted(v):
            if lower is None or a>upper+1:
                if lower is not None:
                    yield k,lower,upper,lw,uw
                lower,upper,lw,uw=a,b,left,right
            elif b>upper:
                upper,uw=b,right
        yield k,lower,upper,lw,uw


def certificate():
    # Finite proof test against all ordered three-document instances on small totals.
    checked=0
    for n,q,clear in product(range(3,11),(2,3,4),(True,False)):
        ref=defaultdict(set)
        for i in range(1,n-1):
            for j in range(1,n-i):
                lens=(i,j,n-i-j)
                for v in product(*(range(x+1) for x in lens)):
                    ok=[u==0 if clear else q*u<s for u,s in zip(v,lens)]
                    ref[sum(v)].add((sum(ok),sum(s*t for s,t in zip(lens,ok))))
        for e in range(n+1):
            possible={(k,y) for k,a,b,*rest in collect(intervals(e,q,clear,n)) for y in range(a,b+1)}
            assert possible==ref[e]
            checked+=1
    return checked


def allocations(n,e,q):
    for count in sorted({e,e+1,e*2,(n+q-1)//q}):
        for clear in (True,False):
            for k,l,h,w,y in collect(intervals(count,q,clear,n)):
                yield dict(errors=count,criterion="zero" if clear else "rate",
                           pass_docs=k,sentences_min=l,sentences_max=h,
                           min_sizes_errors=w,max_sizes_errors=y)


def critical(n,e,q):
    for count in sorted({e,e+1,e*2,(n+q-1)//q}):
        tie=F(n-count,count*(q-1))
        assert count*tie/(n-count+count*tie)==F(1,q)
        yield dict(errors=count,sentence_pct=F(count*100,n),passes=q*count<n,
                   omitted_errors=count-e,hour_ratio_at_tie=tie)


def run(dst):
    if not __debug__:
        raise SystemExit("Requires Python assertions")
    for line in (BASE/"DESIGN.sha256").read_text().splitlines():
        digest,f=line.split("  ")
        assert sha256((BASE/f).read_bytes()).hexdigest()==digest
    with (BASE/"reported.csv").open(newline="",encoding="utf-8") as f:
        data=list(csv.DictReader(f))
    a,b=data
    assert a["case"]=="supplier" and b["case"]=="client" and not b["cutoff_fraction"]
    assert int(a["documents"])==3
    n,e=int(a["sentences"]),int(a["flagged"])
    q=int(1/F(a["cutoff_fraction"]))
    assert q*F(a["cutoff_fraction"])==1
    dst=Path(dst)
    dst.mkdir(exist_ok=True,parents=True)
    assert certificate()==360
    save(dst,"allocations",allocations(n,e,q))
    save(dst,"critical",critical(n,e,q))
    save(dst,"reference",reference(data,q))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("destination",type=Path)
    run(ap.parse_args().destination)
