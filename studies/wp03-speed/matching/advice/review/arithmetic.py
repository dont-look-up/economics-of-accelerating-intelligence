"""Independent covariance, display and multiple-testing calculations."""
import csv
from pathlib import Path
from fractions import Fraction as R
from hashlib import sha256
from math import atan, cos, sin, erfc, pi, sqrt
from itertools import product

HERE=Path(__file__).resolve().parent
NAMES=("recommend","vacancy","joint")
LOCALS=("low","medium","high")
SHARES=(R(),R(".6"),R(".9"),R(1))


def verify(base,lock):
    for line in (base/lock).read_text().splitlines():
        digest,key=line.split(maxsplit=1)
        assert sha256((base/key).read_bytes()).hexdigest()==digest,key


def read(base,file):
    with (base/(file+".csv")).open("r",encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def fmt(z):
    if z is None:
        return ""
    if isinstance(z,bool):
        return int(z)
    if isinstance(z,(float,R)):
        if isinstance(z,R) and z.denominator==1:
            return str(z.numerator)
        return f"{float(z):.11f}".rstrip("0").rstrip(".") or "0"
    return z


def save(base,file,rows):
    with (base/(file+".csv")).open("w",encoding="utf-8",newline="") as f:
        out=csv.writer(f,lineterminator="\n")
        out.writerow(rows[0].keys())
        for row in rows:
            assert list(rows[0])==list(row)
            out.writerow([fmt(z) for z in row.values()])


def normal(z):
    return erfc(abs(z)/sqrt(2))


def student(z,df=97):
    # Tangent substitution. The normalized density in the angle is
    # proportional to cos(theta)^(df-1). Recur on the upper integral.
    assert df%2==1 and df>0
    angle=atan(abs(z)/sqrt(df))
    a,b=pi/2-angle,pi/2
    for k in range(2,df,2):
        a=((k-1)*a-sin(angle)*cos(angle)**(k-1))/k
        b=(k-1)*b/k
    return a/b


def half(s):
    return R(1,2*10**len(s.partition(".")[2]))


def term(est,se):
    assert R(se)>0
    return R(est),R(se),half(est),half(se)


def span(parts):
    # Each component length varies independently across [a,b].
    low=max([R()]+[a-(sum(d for c,d in parts)-b) for a,b in parts])
    return low,sum(b for a,b in parts)


def evaluate(book,expression):
    # Coalesce repeated terms *before* any uncertainty calculation.
    coeff={}
    for address,weight in expression:
        coeff[address]=coeff.get(address,0)+weight
    point=error=R()
    lengths=[]
    bands=[]
    for key,q in coeff.items():
        if not q:
            continue
        x,s,dx,ds=book[key]
        point+=q*x
        error+=abs(q)*dx
        lengths.append((abs(q)*s,abs(q)*s))
        bands.append((abs(q)*max(0,s-ds),abs(q)*(s+ds)))
    a,b=span(lengths)
    c,d=span(bands)
    z=R("1.96")
    lo=point-error-z*d
    hi=point+error+z*d
    assert c<=a<=b<=d
    return dict(estimate=point,round=error,se_min=a,se_max=b,
                se_min_round=c,se_max_round=d,lo=point-z*b,hi=point+z*b,
                lo_round=lo,hi_round=hi,sign_separated=int(lo>0)-int(hi<0))


def tests():
    assert student(1,1)==.5 and abs(student(0)-1)<1e-14
    assert abs(student(1.9847231860271193)-.05)<1e-9
    assert abs(normal(1.959963984540054)-.05)<1e-13
    assert span([(0,3),(4,5),(2,2)])==(0,10)
    assert span([(1,3),(6,7),(1,2)])==(1,12)
    b={"x":term("0.01","0.04"),"y":term("-1.0","0.07")}
    q=evaluate(b,[("x",1),("x",-1)])
    assert q["se_max_round"]==q["estimate"]==q["round"]==0
    q=evaluate(b,[("x",1),("y",-1)])
    assert (q["se_min"],q["se_min_round"],q["se_max_round"])==(R(".03"),R(".02"),R(".12"))


def change(v):
    x,s,dx,ds=v
    z=abs(x)/s
    a=max(0,abs(x)-dx)/(s+ds)
    b=(abs(x)+dx)/(s-ds)
    out=dict(shift=x,se=s,abs_t=z)
    for label,fn in (("normal",normal),("t97",student)):
        p=fn(z)
        lo,hi=fn(b),fn(a)
        assert lo<=p<=hi
        out[label]=p
        out[label+"_min"]=lo
        out[label+"_max"]=hi
        for n in (1,9,18):
            out[label+"_nominal"+str(n)]=p*n<=.05
            out[label+"_sure"+str(n)]=hi*n<=.05
            out[label+"_possible"+str(n)]=lo*n<=.05
    return out


def run(base,target):
    tests()
    inputs=read(base,"inputs")
    assert len(inputs)==12
    shifts=[]
    byarm=[]
    blends=[]
    curves=[]
    roots=[]
    for outcome in dict.fromkeys(r["estimand"] for r in inputs):
        rows={r["arm"]:r for r in inputs if r["estimand"]==outcome}
        book={}
        for arm,r in rows.items():
            for key in ("low","medium","high","continuous","slope"):
                x,s=r[key],r[key+"_se"]
                if R(s)>0:
                    book[arm,key]=term(x,s)
                else:
                    assert arm=="control" and key in ("low","continuous") and not R(x)
        def contrast(a,t):
            return [((a,"low"),R(1))]+([] if t=="low" else [((a,t),R(1))])
        def level(t):
            return [] if t=="low" else [(("control",t),R(1))]
        def mix(t,q):
            return level(t)+[(key,g*q/3) for arm in NAMES for key,g in contrast(arm,t)]
        def negate(expr):
            return [(key,-q) for key,q in expr]
        for t in LOCALS:
            for arm in NAMES:
                label=dict(outcome=outcome,arm=arm,intensity=t)
                short=contrast(arm,t)
                long=level(t)+short
                for kind,exp in (("direct",short),("level",long),
                                 ("against_low_treated",long+negate(contrast(arm,"low")))):
                    byarm.append(dict(**label,kind=kind,**evaluate(book,exp)))
                if t!="low":
                    z=change(book[arm,t])
                    if t!="high":
                        z={k:(None if k.endswith("9") else v) for k,v in z.items()}
                    shifts.append(dict(**label,**z))
        for start,end in (("low","medium"),("low","high"),("medium","high")):
            for u,v in product(SHARES,repeat=2):
                e=mix(end,v)+negate(mix(start,u))
                blends.append(dict(outcome=outcome,start=start,end=end,left=u,right=v,
                                   **evaluate(book,e)))
        for arm in NAMES:
            a,d=(arm,"continuous"),(arm,"slope")
            x,_,dx,_=book[a]
            slope,_,ds,_=book[d]
            assert slope+ds<0 and x>dx
            z=-x/slope
            lo=(x-dx)/(-slope+ds)
            hi=(x+dx)/(-slope-ds)
            roots.append(dict(outcome=outcome,arm=arm,root=z,
                        root_round_lo=lo,root_round_hi=hi,
                        in_range=R(".30")<=z<=R(".86"),
                        always_inside=R(".30")<=lo and hi<=R(".86")))
            for q in (R(".30"),R(".65"),R(".86")):
                direct=[(a,R(1)),(d,q)]
                for label,expr in (("direct",direct),
                           ("slope_minus_low",[(d,q-R(".30")),(("control","slope"),q-R(".30"))])):
                    curves.append(dict(outcome=outcome,arm=arm,point=q,kind=label,
                                       **evaluate(book,expr)))
    other=[]
    for r in read(base,"other"):
        x=term(r["estimate"],r["se"])
        other.append(dict(id=r["id"],unit=r["unit"],n=r["reported_n"],
                          **evaluate({"term":x},[("term",1)])))
    for file,data in [("arms",byarm),("changes",shifts),("mixtures",blends),
                      ("continuous",curves),("roots",roots),("other",other)]:
        save(target,file,data)
