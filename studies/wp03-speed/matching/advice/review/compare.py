"""Portable crosswalk. Does not import any primary code."""
from pathlib import Path
from fractions import Fraction as Q
from itertools import product
from math import prod,ceil,floor,pi,exp,sqrt,fsum,lgamma
from argparse import ArgumentParser

import arithmetic as a
import replicate,bridge,counter,sweden

HERE=a.HERE
INITIAL=HERE/"first"


class Compare:
    def __init__(self):
        self.values=0
        self.maximum=Q()

    def __call__(self,r,**fields):
        for k,v in fields.items():
            if v is None:
                assert not r[k]
            else:
                difference=abs(Q(r[k])-Q(v))
                assert difference<Q("1e-9"),(k,v,r[k],float(difference))
                self.maximum=max(self.maximum,difference)
            self.values+=1


def index(base,file,key,n):
    lines=a.read(base,file)
    data={tuple(r[k] for k in key.split()):r for r in lines}
    assert len(data)==len(lines)==n,(file,len(lines),n)
    return data


def direct_t():
    # Independent quadrature of the t density. This check does not use
    # the same angular recurrence as both first implementations.
    density=exp(lgamma(49)-lgamma(48.5))/sqrt(97*pi)
    steps=4096
    for r in a.read(INITIAL,"changes"):
        endpoint=abs(float(r["shift"])/float(r["se"]))
        step=endpoint/steps
        integral=step*fsum((1 if j in (0,steps) else 4 if j%2 else 2)
                   *density*(1+(j*step)**2/97)**(-49) for j in range(steps+1))/3
        assert abs(float(r["t97"])-(1-2*integral))<7e-12
    print("Two-sided t references verified by density integration")


def basic(out,check):
    def bounds(row,s):
        check(row,contrast=s["estimate"],se_low=s["se_min"],se_high=s["se_max"],
              rounding=s["round"],se_outer=s["se_max_round"],
              lower_outer=s["lo_round"],upper_outer=s["hi_round"])
    fixed=index(INITIAL,"arms","outcome arm intensity kind",81)
    order={"vs_contemporaneous_control":"direct","vs_treated_in_low":"against_low_treated"}
    for k,r in index(out,"direct","outcome arm intensity comparison",45).items():
        bounds(r,fixed[k[:3]+(order[k[3]],)])
    m={(r["outcome"],r["end"],Q(r["left"]),Q(r["right"])):r
       for r in a.read(INITIAL,"mixtures") if r["start"]=="low"}
    for k,r in index(out,"mixture","outcome intensity share_low share_here",96).items():
        bounds(r,m[k[0],k[1],Q(k[2]),Q(k[3])])
    c={(r["outcome"],r["arm"],Q(r["point"])):r
       for r in a.read(INITIAL,"continuous") if r["kind"]=="direct"}
    roots=index(INITIAL,"roots","outcome arm",9)
    for k,r in index(out,"continuous","outcome arm intensity",27).items():
        bounds(r,c[k[0],k[1],Q(k[2])])
        check(r,crossing=roots[k[:2]]["root"])
    s=index(INITIAL,"changes","outcome arm intensity",18)
    for k,r in index(out,"sensitivity","outcome arm intensity rule",36).items():
        b=s[k[:3]]
        p=Q(b[k[3]])
        high=Q(b[k[3]+"_max"])
        check(r,estimate=b["shift"],se=b["se"],p=p,p_low=b[k[3]+"_min"],p_high=high,
              high9=min(1,9*p) if k[2]=="high" else None,
              high9_upper=min(1,9*high) if k[2]=="high" else None,
              either18=min(1,18*p),either18_upper=min(1,18*high))
    other=index(INITIAL,"other","id",11)
    for k,r in index(out,"comparators","id",11).items():
        b=other[k]
        check(r,estimate=b["estimate"],se=b["se_min"],normal_low=b["lo"],
              normal_high=b["hi"],outer_low=b["lo_round"],outer_high=b["hi_round"])
    response=index(INITIAL,"response","arm",7)
    for k,r in index(out,"follow","arm",4).items():
        b=response[k]
        check(r,baseline=b["randomized"],absent=b["missing"],responded=b["any"])
    print("219 primary rows checked against the initial seal")


def projections(chapter,out,check):
    items=index(chapter,"inputs","estimand arm",12)
    for (outcome,band,cap,order,mix),r in index(out,"weights",
                         "outcome intensity max_assigned ordered free_mix",48).items():
        book={}
        for arm in ("control",*a.NAMES):
            row=items[outcome,arm]
            for tag in ([band] if arm=="control" else ["low",band]):
                book[arm,tag]=a.term(row[tag],row[tag+"_se"])
        # A conditional target mixture is a convex combination of the
        # zero point and pure capped arms. Ordered shares omit low-only.
        c=Q(cap)
        zero=(0,0,0)
        options=[zero,(c/3,)*3] if mix=="0" else [zero,(c,0,0),(0,c,0),(0,0,c)]
        limits=[]
        for first,second in product(options,repeat=2):
            if order=="1" and sum(first)>sum(second):
                continue
            use=[(("control",band),1)]
            for arm,u,v in zip(a.NAMES,first,second):
                use.extend([((arm,"low"),-u),((arm,"low"),v),((arm,band),v)])
            z=a.evaluate(book,use)
            limits.append((z["estimate"],z["estimate"],z["estimate"]-z["round"],
                         z["estimate"]+z["round"],z["lo_round"],z["hi_round"]))
        cols=["printed_min","printed_max","rounded_min","rounded_max","wide_min","wide_max"]
        check(r,**{label:(min if j%2==0 else max)(v[j] for v in limits) for j,label in enumerate(cols)})
    print("Verified six endpoint projections in each of 48 policy sets")


def se_checks(chapter,out,check):
    sweden.replay(chapter)
    rows=a.read(chapter,"printed")
    example=sweden.new_example(rows,245209,121710,122499) # strict group-count interiors
    saved=a.read(HERE,"strict")
    assert [{k:str(v) for k,v in r.items()} for r in example]==saved
    original=a.read(out,"ticks")
    moments=index(out,"moment_check","variance column",4)
    for k in ("1","3"):
        numbers=[]
        for row in original:
            n=int(row["n"])
            d=int(row["zero"])
            numbers.append([d,0,0,0,0,0,n-d] if k=="1" else [
                d,0,int(row["months2"]),int(row["months3"]),0,0,int(row["months6"])])
        values=sweden.stats(numbers,rows[0 if k=="1" else 1])
        for name,f in [("HC0",1),("HC1",Q(245209,245207))]:
            row=moments[name,k]
            check(row,mean=values[0],effect=values[1],pct=values[2],se_squared=f*values[3])
            assert Q(row["se_squared"])==f*values[3]


def printed_counts(chapter):
    activity=index(HERE,"activity","arm wave",16)
    employment=index(HERE,"moments","arm",4)
    q=index(chapter,"summaries","arm wave",16)
    bounds=index(INITIAL,"response","arm",7)
    recovered=index(HERE/"counter","reconstruction","arm",4)
    cols=("employment",*counter.ITEMS)
    for key,s in q.items():
        m,w=key
        t=w if w!="4" else "pool"
        assert s["employment"]==employment[m,]["mean"+t]
        assert all(s[k]==activity[m,t][k] for k in cols[1:])
    for (m,),row in recovered.items():
        options={}
        for w in ("1","2","3","4"):
            marks=q[m,w]
            critical=[(Q(marks[k])-a.half(marks[k]),Q(marks[k])+a.half(marks[k])) for k in cols]
            best=int(bounds[m,]["randomized"])*(3 if w=="4" else 1)
            d={}
            for n in range(1,best+1):
                bands=[range(ceil(lo*n),floor(hi*n)+1) for lo,hi in critical]
                if all(bands):
                    d[n]=bands
            options[w]=d
        feasible=[]
        for cells in product(options["1"],options["2"],options["3"]):
            n=sum(cells)
            if n not in options["4"]:
                continue
            # For each count variable add the integer intervals by wave.
            # Every integer between these endpoints can be attained.
            for j in range(4):
                lower=sum(options[str(i+1)][z][j].start for i,z in enumerate(cells))
                upper=sum(options[str(i+1)][z][j].stop-1 for i,z in enumerate(cells))
                pooled=options["4"][n][j]
                if lower>=pooled.stop or upper<pooled.start:
                    break
            else:
                feasible.append(cells)
        assert feasible==[tuple(int(row["n"+w]) for w in ("1","2","3"))],(m,feasible)
    print("US shared-denominator result also holds at literal displayed precision")


def odds(chapter,out,check):
    printed_counts(chapter)
    support=index(out,"support","arm",4)
    recovered=index(HERE/"counter","reconstruction","arm",4)
    observed=index(INITIAL,"response","arm",7)
    data=[]
    ratios=[]
    for k,r in recovered.items():
        entry=support[k]
        check(entry,enrolled=observed[k]["randomized"],
              **{w:r[w] for w in ("n1","n2","n3","employed1","employed2","employed3")})
        e=int(observed[k]["randomized"])
        n,y=int(r["n1"]),int(r["employed1"])
        data.append((e,n,y))
        z={}
        for j in range(1,e-n):
            factor=Q(j*(n-y),y*(e-n-j))
            z[j]=max(factor,1/factor)
        ratios.append(z)
    c,p,u,v=(Q(x[0]) for x in data)
    weights={"pool":(-c/(c+p),-p/(c+p),u/(u+v),v/(u+v)),
             "half":(Q(-1,2),Q(-1,2),Q(1,2),Q(1,2)),
             "AI_control":(-1,0,1,0),"both_control":(-1,0,0,1),
             "pref_control":(-1,1,0,0),"both_pref":(0,-1,0,1),
             "interaction":(1,-1,-1,1)}
    def extremes(name,g,finite=False):
        small=large=Q()
        for (e,n,y),co,z in zip(data,weights[name],ratios):
            if not g:
                low,hi=0,e-n
            elif finite:
                allowed=[j for j in z if z[j]<=g]
                if not allowed:
                    return None,None
                low,hi=min(allowed),max(allowed)
            else:
                low=(e-n)*y/(y+(n-y)*g)
                hi=(e-n)*y*g/(g*y+n-y)
            a1,a2=[co*Q(y+j,e) for j in (low,hi)]
            small+=min(a1,a2)
            large+=max(a1,a2)
        return small,large
    for (name,level),r in index(out,"odds","contrast gamma",56).items():
        g=Q(level) if level!="free" else None
        lo,hi=extremes(name,g)
        l,h=extremes(name,g,True)
        check(r,lower=lo,upper=hi,lower_grid=l,upper_grid=h)
    candidates=sorted(set(v for z in ratios for v in z.values()))
    for (name,),row in index(out,"critical","contrast",7).items():
        def includes(g,finite):
            left,right=extremes(name,g,finite)
            return left is not None and left<=0<=right
        first=Q(row["low_exact"])
        last=Q(row["high_exact"])
        assert first<last<first+Q("1e-10")
        assert not includes(first,False) and includes(last,False)
        # Integer endpoints only change at one of the enumerated fractions.
        a1,b1=-1,len(candidates)-1
        while b1>a1+1:
            mid=(a1+b1)//2
            if includes(candidates[mid],True):
                b1=mid
            else:
                a1=mid
        assert includes(candidates[b1],True) and Q(row["discrete_exact"])==candidates[b1]
        check(row,discrete=candidates[b1],upper_root=last)
    common=index(out,"common_odds","contrast power",10)
    for name in ("pool","half"):
        # Both sides are polynomials of degree <=4. Five exact function
        # evaluations certify the complete numerator and denominator.
        coefficients=[common[name,str(k)] for k in range(5)]
        for r in coefficients:
            num,den=Q(r["numerator"]),Q(r["denominator"])
            assert num>0 and den>0
            check(r,ratio=num/den)
        for g in range(5):
            def poly(tag):
                return sum(Q(r[tag])*g**j for j,r in enumerate(coefficients))
            d=prod(n-y+g*y for e,n,y in data)
            fitted=sum(co*Q(y+(e-n)*Q(g*y,n-y+g*y),e)
                       for co,(e,n,y) in zip(weights[name],data))
            assert poly("denominator")==d and poly("numerator")==d*fitted
    print("Checked the 56 US odds rows, seven reversal thresholds and common-odds signs")


def main():
    if not __debug__:
        raise RuntimeError("Use standard Python without -O")
    p=ArgumentParser(description=__doc__)
    p.add_argument("--chapter",type=Path,default=HERE.parent)
    chapter=p.parse_args().chapter.resolve()
    out=chapter/"results"
    replicate.replay(chapter)
    bridge.replay(chapter)
    counter.replay(chapter)
    check=Compare()
    direct_t()
    basic(out,check)
    projections(chapter,out,check)
    se_checks(chapter,out,check)
    odds(chapter,out,check)
    print(check.values,"field comparisons, maximum absolute deviation",f"{float(check.maximum):.4g}")


if __name__=="__main__":
    main()
