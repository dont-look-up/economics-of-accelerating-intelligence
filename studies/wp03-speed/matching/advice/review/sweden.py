"""Ex-post compatibility review of the Swedish Panel A ambiguity."""
import argparse
from fractions import Fraction as Q
from math import isqrt,ceil,floor
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256

from arithmetic import HERE, read, save, half, verify


def bounds(r,k):
    v=r[k]
    return Q(v)-half(v),Q(v)+half(v)


def variance(y):
    return y*(1-y)


def controls(r):
    low,high=bounds(r,"control")
    a,b=bounds(r,"effect")
    return (low,high),(low+a,high+b)


def lower_sqrt(a):
    base=10**24
    return Q(isqrt(a.numerator*base**2//a.denominator),base)


def gap(r,p,c):
    # Conditional mean m leaves at most m(1-m) for the variance.
    n=int(r["n"])
    x,y=bounds(r,"se")
    v=[sorted(variance(z) for z in ends) for ends in controls(r)]
    assert all((a-Q(1,2))*(b-Q(1,2))>0 for a,b in controls(r))
    # The min of A/p+B/(1-p) on (0,1) is (sqrt(A)+sqrt(B))^2.
    a,b=v[0][0],v[1][0]
    small=a+b+2*lower_sqrt(a*b)-n*y*y/c
    lo=max(Q(),small)*p*p
    hi=Q(1,4)
    if p:
        largest=max(v[0][1]/t+v[1][1]/(1-t) for t in (p,1-p))
        hi=min(hi,(largest-n*x*x/c)*(1-p)**2)
    assert 0<=lo<=hi<=Q(1,4)
    return lo,hi,small


def evaluate(rows,delta,factor):
    p=Q(1,2)-delta
    a,b,z1=gap(rows[0],p,factor)
    c,d,z3=gap(rows[1],p,factor)
    g=bounds(rows[0],"control")[0]-bounds(rows[1],"control")[1]
    g+=p*(bounds(rows[0],"effect")[0]-bounds(rows[1],"effect")[1])
    r=c-b
    assert z3>0 and g>0
    broad=max(g,4*r)
    if g>2*r>0:
        broad=max(broad,g*g/(g-r))
    narrower=max(0,4*c-min(1,225*b/14))
    assert broad>=narrower
    return dict(r1_min=a,r1_max=b,r3_min=c,r3_max=d,z1_floor=z1,z3_floor=z3,
                middle1_upper=min(1,25*b/4),partial1_upper15=min(1,225*b/14),
                partial3_lower=4*c,nested_lower15=narrower,
                mean_gap=g,curvature_gap=r,any_difference_lower=broad)


def check_in(r,k,x):
    lo,hi=bounds(r,k)
    assert lo<=x<=hi,(k,float(lo),float(x),float(hi))


def stats(pair,r):
    means=[]
    hc=0
    for counts in pair:
        assert all(isinstance(v,int) and v>=0 for v in counts)
        n=sum(counts)
        m=Q(sum(q*j for j,q in enumerate(counts)),6*n)
        means.append(m)
        # Directly sum squared influence contributions with denominator n^2.
        hc+=sum(q*(Q(j,6)-m)**2 for j,q in enumerate(counts))/n**2
    n=sum(map(sum,pair))
    m0,m1=means
    check_in(r,"control",m0)
    check_in(r,"effect",m1-m0)
    check_in(r,"impact_pct",100*(m1-m0)/m0)
    lo,hi=bounds(r,"se")
    assert lo*lo<=hc<=hc*n/(n-2)<=hi*hi
    return m0,m1-m0,100*(m1-m0)/m0,hc


def compatible(r,n,m):
    low,high=bounds(r,"control")
    a,b=bounds(r,"effect")
    e,f=bounds(r,"impact_pct")
    i,j=n*m[0],n*m[1]
    for q in range(ceil(low*i),floor(high*i)+1):
        u=Q(q,i)
        low_next=max(u+a,u*(1+e/100))
        high_next=min(u+b,u*(1+f/100))
        for y in range(ceil(low_next*j),floor(high_next*j)+1):
            yield q,y


def example(n,k,s,v):
    # k positives. Totals in ticks on 1,4,6. Sum k+3u+5w,
    # square sum k+15u+35w=5s-4k+10w.
    target=36*n*(v+Q(s,6*n)**2)
    center=(target-5*s+4*k)/10
    rem=(2*(s-k))%3
    w=3*round((center-rem)/3)+rem
    u=(s-k-5*w)//3
    assert 3*u+5*w==s-k and min(w,u,k-u-w)>=0
    return [n-k,k-u-w,0,0,u,0,w]


def new_example(rows,n,first,last):
    # Inspect the first compatible pair of aggregate column 1 counts,
    # then the first column 3 total on sixths. No use of fitted outcomes.
    for n0 in range(first,last+1):
        sizes=(n0,n-n0)
        k=next(compatible(rows[0],1,sizes),None)
        if k is not None:
            s=next(compatible(rows[1],6,sizes),None)
            if s is not None:
                break
    else:
        raise AssertionError("No common example in group-count band")
    v=Q(rows[1]["se"])**2*sizes[0]*sizes[1]/n
    alt=[]
    binary=[]
    continuous=[]
    secondary=[]
    for arm,group,positive,months in zip(("control","offer"),sizes,k,s):
        y3=example(group,positive,months,v)
        y1=[group-positive,0,0,0,0,0,positive]
        y1f=[y1[0]-1,1,0,0,0,1,positive-1]
        assert y3[1]>0 and y3[0]>0
        # One (0,0) -> (1,0) and one (6,1) -> (5,1) in fractional case.
        # All other positive Y3 records have 6 in Y1.
        binary.append(y1)
        continuous.append(y1f)
        secondary.append(y3)
        for label,data in (("1_binary",y1),("1_fraction",y1f),("3",y3)):
            alt.append(dict(arm=arm,column=label,n=group,**{"ticks"+str(j):z for j,z in enumerate(data)}))
    stats(binary,rows[0])
    stats(continuous,rows[0])
    stats(secondary,rows[1])
    return alt


def run(chapter,target):
    for line in (HERE/"SE-INPUTS.sha256").read_text().splitlines():
        digest,src=line.split(maxsplit=1)
        assert sha256((chapter/src).read_bytes()).hexdigest()==digest
    rows=read(chapter,"printed")
    assert [tuple(r.values()) for r in rows]==[
        ("1","245209","0.606","0.00389","0.00197","0.641"),
        ("3","245209","0.389","0.00265","0.00158","0.681")]
    n=int(rows[0]["n"])
    # Closed nearest-thousand bands, ignoring any special rule at ties.
    low=max(121500,n-123500)
    high=min(122500,n-122500)
    assert low<=high<n/2
    table=[]
    for name,f in (("HC0",Q(1)),("HC1",Q(n,n-2))):
        for label,delta in (("half",Q(1,2*n)),("T2_possible",Q(1,2)-Q(low,n)),
                         ("1pp",Q(".01")),("2.5pp",Q(".025")),("5pp",Q(".05")),
                         ("10pp",Q(".1")),("arbitrary",Q(".5"))):
            table.append(dict(variance=name,band=label,delta=delta,**evaluate(rows,delta,f)))
    save(target,"outer",table)
    save(target,"joint",new_example(rows,n,low,high))
    # Verify the separate chapter example after deriving the arithmetic.
    main=read(chapter/"results","ticks")
    first=[]
    third=[]
    for x in main:
        zero=int(x["zero"])
        first.append([zero,0,0,0,0,0,int(x["n"])-zero])
        third.append([zero,0,int(x["months2"]),int(x["months3"]),0,0,int(x["months6"])])
        assert sum(first[-1])==sum(third[-1])
    for r,pair in zip(rows,[first,third]):
        stats(pair,r)
    other=read(chapter/"results","outcomes")
    for x,y in zip((t for t in table if t["band"]!="T2_possible"),other,strict=True):
        assert x["variance"]==y["variance"]
        for k in set(y)-{"variance"}:
            assert abs(x[k]-Q(y[k]))<=Q("6e-12"),(k,x[k],y[k])


def replay(chapter):
    for f in ("SE-PLAN.sha256","SE-CODE.sha256","SE.sha256"):
        verify(HERE,f)
    with TemporaryDirectory() as d:
        p=Path(d)
        run(chapter,p)
        for f in (HERE/"sweden").glob("*.csv"):
            assert f.read_bytes()==(p/f.name).read_bytes()
    print("Swedish discordance bounds and two simultaneous examples verified")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--chapter",type=Path,default=HERE.parent)
    p.add_argument("--save",type=Path)
    a=p.parse_args()
    if a.save:
        a.save.mkdir(exist_ok=False)
        run(a.chapter,a.save)
    else:
        replay(a.chapter)
