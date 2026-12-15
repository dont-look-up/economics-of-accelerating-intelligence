"""Post-comparison denominator stress. See denominator.md for the domain."""
from __future__ import annotations
from itertools import combinations_with_replacement
from fractions import Fraction as F
from math import ceil, floor
from pathlib import Path
import common

U0=F("28659.11")
U1=F("29695.00")
HALF=F(1,2)


def high(n,s,r,midpoint):
    """Number of median units in the sum lower bound, not a head count."""
    j=max(0,s+r-n)
    k=max(0,j-r//2)
    if midpoint and r%2==0 and k:
        k+=1
    return k


def exhaustive():
    # Independent small enumeration over integer amounts. Saturates the
    # continuous lower bound for central level 2 and support [0,4].
    for n in range(1,8,2):
        for r in range(1,n+1):
            sets=[z for z in combinations_with_replacement(range(5),r)
                  if z[(r-1)//2]+z[r//2]>=4]
            for s in range(1,n+1):
                j=max(0,s+r-n)
                assert min(sum(z[:j]) for z in sets)==2*high(n,s,r,True)
            for m in range(1,20):
                p=F(m,40)
                for scope in ("median_all","mean_all","equal_counts"):
                    for central in (False,True):
                        v=maximum_size(n,p,scope,central)
                        for a in range(max(1,v),n+1):
                            s,r=sizes(n,a,scope)
                            assert (a==v)==(high(n,s,r,central)<=s*p)


def sizes(n,size,scope):
    return {"median_all":(size,n),"mean_all":(n,size),
            "equal_counts":(size,size)}[scope]


def maximum_size(n,p,scope,midpoint):
    """Begin at a necessary upper bound and verify adjacent integers."""
    assert n%2 and 0<=p<=HALF
    if scope=="median_all":
        top=floor(F(n//2)/(1-p))
    elif scope=="mean_all":
        top=2*floor(p*n)
    else:
        assert scope=="equal_counts"
        top=floor(n/(F(3,2)-p))
    for a in range(min(n,top),0,-1):
        s,r=sizes(n,a,scope)
        if high(n,s,r,midpoint)<=s*p:
            return a
    return 0


def generate(chapter,folder):
    inputs=common.load(chapter)
    data={r["band"]:r for r in inputs["cl_requests"]}
    caps=[]
    subset=[]
    exhaustive()
    for band,limit in (("35to350",35),("above1500",150)):
        n=int(data[band]["n"])
        m=F(data[band]["mean_clp"])
        d=F(data[band]["median_clp"])
        M=m+HALF
        D=d-HALF
        right=(n+1)//2
        left=n-right
        assert n%2
        for haircut,margin in ((F(),0),(F(),1),(F(".01"),1)):
            L=limit*U0*(1-haircut)-margin
            U=limit*U1*(1+haircut)+margin
            assert L<=D<d<U
            partial=limit*U0*(1-haircut)/100-margin
            low=(left*L+right*D)/n
            top=(right*(d+HALF)+left*U)/n
            def passes(k):
                return (left-k)*L+k*partial+right*D<=n*M
            assert passes(left)
            # Binary search with direct checks at adjacent integers.
            a,b=-1,left
            while b>a+1:
                j=(a+b)//2
                if passes(j):
                    b=j
                else:
                    a=j
            assert passes(b) and (b==0 or not passes(b-1))
            erosion=max(F(),(left*(limit*U0-margin)+right*D-n*M)/(left*limit*U0))
            caps.append(dict(cap=limit,haircut=haircut,margin=margin,L=L,U=U,mean=m,median=d,
                   lower=low,upper=top,possible=int(low<=M and top>=m-HALF),
                   mean_alone=int(L<=M and U>=m-HALF),same_subset_rejected=int((L+D)/2>M),
                   necessary_underpayment=b,erosion=erosion))
            if limit!=150 or haircut==0:
                continue
            for case,l,e in (("display",L,D),("integer_exact_median",F(ceil(L)),d)):
                assert l<M<(l+e)/2 and U>=2*e-l
                p=(M-l)/(e-l)
                for scope in ("median_all","mean_all","equal_counts"):
                    conservative=maximum_size(n,p,scope,False)
                    sharp=maximum_size(n,p,scope,True)
                    assert 0<sharp<=conservative<n
                    s,r=sizes(n,sharp,scope)
                    k=high(n,s,r,True)
                    # Explicit median set: z values at l, remaining at e.
                    # Assign all n-r other values to l. Use s lowest for mean.
                    z=(r-1)//2
                    assert max(0,s-z-(n-r))==k and (s+r-n)>r//2
                    # Put display witnesses strictly inside rounding windows.
                    center=e+(F(".001") if case=="display" else 0)
                    model=((s-k)*l+k*center)/s
                    assert m-HALF<model<M and d-HALF<center<d+HALF
                    for a in range(sharp+1,conservative+1):
                        u,v=sizes(n,a,scope)
                        assert high(n,u,v,True)>u*p
                    subset.append(dict(interval=case,mode=scope,n=n,threshold=p,
                        omit_at_least_generic=n-conservative,omit_midpoint=n-sharp,
                        s_mean=s,r_median=r,overlap=s+r-n,median_set_at_lower=z,
                        mean_set_at_lower=s-k,lower=l,center=center,witness_mean=model))
    common.save(folder,"denominators",subset)
    common.save(folder,"cap_moments",caps)


if __name__=="__main__":
    import argparse
    from tempfile import TemporaryDirectory
    if not __debug__:
        raise RuntimeError("Run without -O")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chapter",type=Path,default=common.HERE.parent)
    parser.add_argument("--save",type=Path)
    args=parser.parse_args()
    common.lock(common.HERE,"DENOM.sha256")
    if args.save:
        args.save.mkdir(exist_ok=False)
        generate(args.chapter,args.save)
    else:
        with TemporaryDirectory() as tmp:
            generate(args.chapter,Path(tmp))
            for out in Path(tmp).glob("*.csv"):
                assert out.read_bytes()==(common.HERE/"extra"/out.name).read_bytes(),out.name
        print("Supplementary cap moment and denominator checks passed.")
