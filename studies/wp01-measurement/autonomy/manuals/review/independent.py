"""Independent Japanese public summary checks. No retrieval required."""
import csv
import hashlib
from pathlib import Path
from decimal import Decimal as D, localcontext
from itertools import product
from math import comb
from fractions import Fraction as F
import sys

def dump(out,name,rows):
    with (out/(name+'.csv')).open("w",newline="",encoding="utf-8") as h:
        w=csv.writer(h,lineterminator="\n")
        w.writerows(rows)

def intervals(N,E,den,rule):
    # All distributions across three documents up to permutations.
    tuples=[]
    keep={}
    for a in range(E+1):
        for b in range(a,E+1):
            c=E-a-b
            if c<b:
                continue
            e=(a,b,c)
            for bits in product((False,True),repeat=3):
                weak=[max(1,j) for j in e]
                end=[N]*3
                if rule=="strict":
                    for i,(ok,j) in enumerate(zip(bits,e)):
                        if ok:
                            weak[i]=max(weak[i],j*den+1)
                        else:
                            end[i]=min(end[i],j*den)
                elif rule=="zero":
                    if bits!=tuple(j==0 for j in e):
                        continue
                else:
                    raise ValueError(rule)
                if any(x>y for x,y in zip(weak,end)) or not sum(weak)<=N<=sum(end):
                    continue
                s=lambda vector,sel:sum(x for x,t in zip(vector,bits) if t==sel)
                left=max(s(weak,True),N-s(end,False))
                right=min(s(end,True),N-s(weak,False))
                assert 0<=left<=right<=N
                for mark,bound in (("lower",left),("upper",right)):
                    sizes=weak[:]
                    for target,count in ((True,bound),(False,N-bound)):
                        remaining=count-s(sizes,target)
                        for i,ok in enumerate(bits):
                            if ok==target:
                                d=min(remaining,end[i]-sizes[i])
                                sizes[i]+=d
                                remaining-=d
                        assert remaining==0
                    check=tuple((j*den<n if rule=="strict" else j==0) for j,n in zip(e,sizes))
                    assert sum(sizes)==N and check==bits
                    tuples.append([E,rule,sum(bits),bound,mark,*e,*sizes])
                keep.setdefault(sum(bits),[]).append((left,right))
    for k,v in keep.items():
        merged=[]
        for start,stop in sorted(v):
            if not merged or start>merged[-1][1]+1:
                merged.append([start,stop])
            else:
                merged[-1][1]=max(merged[-1][1],stop)
        keep[k]=merged
    return keep,tuples

def cdf(N,k,p):
    # Sum individual binomial masses, avoiding large factorials.
    q=1-p
    return sum(D(comb(N,i))*p**i*q**(N-i) for i in range(k+1))

def upper(N,k,alpha=D(".05")):
    lo,hi=D("1e-70"),D("0.5")
    for _ in range(174):
        mid=(lo+hi)/2
        if cdf(N,k,mid)>alpha:
            lo=mid
        else:
            hi=mid
    assert hi-lo<D("1e-50")
    return (lo+hi)/2

def main(root,out):
    assert __debug__
    assert hashlib.sha256((root/'DESIGN.sha256').read_bytes()).hexdigest()=='e816f65fc5dd2b38c03156a5c8429a8a370e9bae5811196c4b54830e45a68d69'
    for line in (root/"DESIGN.sha256").read_text().splitlines():
        want,f=line.split("  ")
        assert hashlib.sha256((root/f).read_bytes()).hexdigest()==want
    with (root/'reported.csv').open(newline='') as g:
        a,b=csv.DictReader(g)
    N,E=int(a['sentences']),int(a['flagged'])
    assert (N,E,int(a['documents']))==(100000,3,3)
    assert (int(b['sentences']),int(b['flagged']))==(19648,0)
    den=1/F(a['cutoff_fraction'])
    assert den==10000
    den=int(den)
    out.mkdir(exist_ok=True)
    rng=[["errors","gate","passed","min_sentences","max_sentences"]]
    wit=[["errors","gate","passed","sentences","side","e1","e2","e3","n1","n2","n3"]]
    weight=[["errors","gate","aggregate_ok","docs_min","docs_max","least_pass","r1","r2","r5","r10","limit","strict_r"]]
    for e,mode in product([E,E+1,E*2,(N+den-1)//den],["strict","zero"]):
        f,w=intervals(N,e,den,mode)
        for k,g in sorted(f.items()):
            for low,high in g:
                rng.append([e,mode,k,low,high])
        wit.extend(w)
        m=min(x[0] for v in f.values() for x in v)
        rate=lambda r:F(m,m+r*(N-m))
        weight.append([e,mode,int(e*den<N),min(f),max(f),m,*map(rate,[1,2,5,10]),int(m==N),
                       F(N-e,e*(den-1))])
    dump(out,'bounds',rng)
    dump(out,'witnesses',wit)
    dump(out,'weight',weight)
    infer=[["case","errors","n","p_upper","prob_at_threshold","critical_sensitivity","zero_need"]]
    with localcontext() as ctx:
        ctx.prec=72
        p=D(1)/den
        n=1
        while (1-p)**n>=D('.05'):
            n+=1
        assert upper(n,0)<p<upper(n-1,0)
        for z in [a,b]:
            m,k=int(z['sentences']),int(z['flagged'])
            u=upper(m,k)
            infer.append([z['case'],k,m,u,cdf(m,k,p),u/p,n])
    dump(out,'iid',infer)

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))

