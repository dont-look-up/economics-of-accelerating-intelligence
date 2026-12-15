"""Auditing printed edit ratios and partial identification of repeated human review.

Data: Sarti et al. (TACL 2025) Tables 5, 12, attributed with population in design.md.
No source, translated, participant, or activity-level material. All counts aggregate.
"""
import argparse
import csv
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
from math import comb, prod
from pathlib import Path


BASE = Path(__file__).resolve().parent
ARMS = "NHUS"
ALL = (3,3,3,3)
MENUS = [r for r in product(range(4),repeat=4) if sum(r)]
FLAG = {"both":2, "ita":1, "nld":1, "none":0}


def load(name):
    with (BASE/"input"/(name+".csv")).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))


def write(dst, name, records):
    def printval(x):
        if isinstance(x,bool):
            return int(x)
        if isinstance(x,F):
            return format(float(x),".10f").rstrip("0").rstrip(".")
        return x
    rows = list(records)
    with (dst/(name+".csv")).open("w",newline="",encoding="utf-8") as f:
        w = csv.writer(f,lineterminator="\n")
        w.writerow(rows[0])
        for r in rows:
            assert tuple(r)==tuple(rows[0])
            w.writerow(map(printval,r.values()))


def candidates(p,n):
    return [v for v in range(n+1) if 2*abs(v*100-int(p)*n)<=n]


def unique(p,n):
    v, = candidates(p,n)
    return v


def recover():
    r = load("seed")
    printed = r.pop()
    assert printed["doc"]=="total" and len(r)==13
    segments = {}
    for x in r:
        u = x["doc"]+"."+x["segment"]
        segments.setdefault(u,[]).append(x)
    assert [a for a,q in segments.items() if len(q)>1]==["20.7"]
    entries, reconstruction = [], []
    for label, group in segments.items():
        count = len(group)
        assert count in (1,2)
        row = group[0]
        amounts = []
        for a in ARMS:
            pct, = {s[a] for s in group}
            nominal = candidates(pct,6)
            amount = unique(pct,6*count)
            amounts.append(amount)
            reconstruction.append(dict(segment=label,mode=a,problems=count,printed=pct,
                    six_person_count=nominal[0] if nominal else None,assumed_den=6*count,
                    edits=amount,recovered_pct=F(amount*100,6*count),
                    marked_directions=sum(FLAG[x["flag_"+a]] for x in group) if a!="N" else 0))
        entries.append((label,count,tuple(amounts)))
    totals = []
    for i,a in enumerate(ARMS):
        marked = sum(x["marked_directions"] for x in reconstruction if x["mode"]==a)
        total = sum(x[2][i] for x in entries)
        marked_ref = int(printed["flag_"+a]) if a!="N" else None
        totals.append(dict(mode=a,marks=marked,mark_pct=F(100*marked,26),
             printed_mark=marked_ref,mark_agreement=marked in candidates(marked_ref,26) if a!="N" else None,
             edits=total,edit_pct=F(100*total,78),printed_edit=printed[a],printed_implies=unique(printed[a],78),
             edit_agreement=total in candidates(printed[a],78)))
    return entries,reconstruction,totals


def cuts(rows):
    yield "pooled",rows
    yield "single",[r for r in rows if r[1]==1]
    for doc in sorted(set(a.split(".")[0] for a,b,c in rows),key=int):
        yield "drop_"+doc,[r for r in rows if r[0].split(".")[0]!=doc]


def comparisons(entries):
    for name,r in cuts(entries):
        n = 6*sum(v[1] for v in r)
        a = sum(v[2][0] for v in r)
        for j in range(1,4):
            b = sum(v[2][j] for v in r)
            yield dict(basket=name,mode=ARMS[j],slots=n,N=a,other=b,edit_pct=F(100*b,n),
                       gain_pp=F(100*(b-a),n),gain_rel_pct=F(100*(b-a),a),
                       avoided_miss_pct=F(100*(b-a),n-a))


@lru_cache(None)
def optimum(cells,counts,k):
    """Sum of missed cells across all equally likely panel draws, min and max.

    Each cell has three possible reviewers per arm. The allocations of edits to
    cells are unknown. Use exact dynamic programming over remaining arm totals.
    """
    assert len(k)==len(counts) and all(0<=n<=3*cells for n in counts)
    if cells==1:
        miss = prod(comb(3-n,take) for n,take in zip(counts,k))
        return miss,miss
    low,high = None,None
    for split in product(*(range(max(0,x-3*(cells-1)),min(3,x)+1) for x in counts)):
        rest = tuple(v-x for x,v in zip(split,counts))
        one = optimum(1,split,k)[0]
        mi,ma = optimum(cells-1,rest,k)
        low = one+mi if low is None else min(low,one+mi)
        high = one+ma if high is None else max(high,one+ma)
    return low,high


def endpoints(d,totals,k,whole):
    """A double-error segment has six potential whole-output reviewers per arm."""
    selected = tuple(j for j,r in enumerate(k) if r)
    seats = tuple(k[j] for j in selected)
    counts = tuple(totals[j] for j in selected)
    draws = prod(comb(3,x) for x in seats)
    cells = 2 if whole else 2*d
    # For d=2, q edits among 6 professionals imply max(0,q-6) to floor(q/2)
    # professionals who edited both. Either extremum can be placed anywhere.
    lowest = tuple(max(0,x-6*(d-1)) for x in counts) if whole else counts
    highest = tuple(x//d for x in counts) if whole else counts
    lower = cells*draws-optimum(cells,lowest,seats)[1]
    upper = cells*draws-optimum(cells,highest,seats)[0]
    assert 0<=lower<=upper<=cells*draws
    if all(x==3 for x in seats):
        # Concentrate all hits in the same cells, or spread first hits first.
        assert lower==(max(lowest)+2)//3 and upper==min(cells,sum(highest))
    if len(selected)==1:
        assert (lower,upper)==by_person(d,counts[0],seats[0],whole)
    return cells,draws,lower,upper


@lru_cache(None)
def by_person(d,m,k,whole):
    """Independent enumeration of six-person binary edit records within one arm."""
    results = []
    samples = list(combinations(range(3),k))+list(combinations(range(3,6),k))
    for subset in combinations(range(6*d),m):
        outcomes = [set() for _ in range(6)]
        for i in subset:
            outcomes[i//d].add(i%d)
        if whole:
            results.append(sum(any(len(outcomes[i])==d for i in group) for group in samples))
        else:
            results.append(sum(len(set.union(*(outcomes[i] for i in group))) for group in samples))
    return min(results),max(results)


def panels(entries):
    fixed = [k for k in MENUS if len([v for v in k if v])==1 or k==ALL]
    for label,rows in cuts(entries):
        menu = MENUS if label in ("pooled","single") else fixed
        slots = 6*sum(x[1] for x in rows)
        hits = tuple(sum(r[2][j] for r in rows) for j in range(4))
        for k in sorted(menu,key=lambda t:(sum(t),t)):
            naive = 1-prod(F(slots-h,slots)**n for h,n in zip(hits,k))
            for whole in (False,True):
                blocks = [endpoints(d,m,k,whole) for name,d,m in rows]
                cells = sum(b[0] for b in blocks)
                draws, = {b[1] for b in blocks}
                den = cells*draws
                a,b = sum(t[2] for t in blocks),sum(t[3] for t in blocks)
                small,large = F(a,den),F(b,den)
                if sum(k)==1 and not whole:
                    assert small==large==naive
                yield dict(basket=label,criterion="intact" if whole else "problem",
                    code="".join(str(v) for v in k),N=k[0],H=k[1],U=k[2],S=k[3],
                    prior_human_signal=k[1]>0,panel=sum(k),cases=cells,draws=draws,hit_min=a,hit_max=b,
                    low_pct=small*100,high_pct=large*100,low95=small*20>=19,high95=large*20>=19,
                    iid_pct=naive*100 if not whole else None,
                    iid_minus_low_pp=(naive-small)*100 if not whole else None,
                    iid_minus_high_pp=(naive-large)*100 if not whole else None,
                    outside_iid=(naive>large or naive<small) if not whole else None)


def severity():
    x = load("judgment")
    methods = ("MT",)+tuple(ARMS)
    for lang in ("ita","nld"):
        rows = [r for r in x if r["target"]==lang]
        assert len(rows)==4 and rows[-1]["domain"]=="all"
        for column in (p+q for p in methods for q in ("min","maj")):
            assert sum(int(y[column]) for y in rows[:-1])==int(rows[-1][column])
    for r in x:
        for base in ("MT","N"):
            for k in ARMS if base=="MT" else ARMS[1:]:
                fall,maj_fall = [int(r[base+suffix])-int(r[k+suffix]) for suffix in ("min","maj")]
                for policy in ("printed","thirds","half"):
                    w = {"printed":F(0),"thirds":F(1,3),"half":F(1,2)}[policy]
                    lower,upper = [],[]
                    for suffix in ("min","maj"):
                        orig,ed = int(r[base+suffix]),int(r[k+suffix])
                        left = w if base!="MT" else 0
                        lower.append(max(0,orig-left)-ed-w)
                        upper.append(orig+left-max(0,ed-w))
                    # L1 + lambda L2, lambda >= 1. Signs when lambda=1 and at infinity.
                    yield dict(target=r["target"],domain=r["domain"],base=base,mode=k,precision=policy,
                         minor_fall=fall,major_fall=maj_fall,fall_at_one=fall+maj_fall,
                         low_minor=lower[0],high_minor=upper[0],low_major=lower[1],high_major=upper[1],
                         always_no_worse=sum(lower)>=0 and lower[1]>=0,
                         always_better=sum(lower)>0 and lower[1]>=0,
                         always_no_better=sum(upper)<=0 and upper[1]<=0,
                         always_worse=sum(upper)<0 and upper[1]<=0,
                         printed_tie=F(-fall,maj_fall) if maj_fall and F(-fall,maj_fall)>=1 else None)


def run(out):
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    for line in (BASE/"DESIGN.sha256").read_text().splitlines():
        digest,f = line.split("  ")
        assert sha256((BASE/f).read_bytes()).hexdigest()==digest
    out = Path(out)
    out.mkdir(parents=True,exist_ok=True)
    rows,counts,totals = recover()
    write(out,"reconstruction",counts)
    write(out,"totals",totals)
    write(out,"comparisons",comparisons(rows))
    write(out,"panels",panels(rows))
    write(out,"severity",severity())


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    run(parser.parse_args().folder)
