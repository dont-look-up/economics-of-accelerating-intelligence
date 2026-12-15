"""Minimum common input cap for the two sufficient mixed-bundle inequalities.

All economics of this final diagnostic is in mix-design.md and methods.md.
Integer residuals from witness.py. The cap and sign calculations
use exact arithmetic on the supplied integer bounds.
"""
import argparse
from fractions import Fraction as Q
from collections import defaultdict
from extract import ROOT,YEARS,sectors,tim_group,put,render
from ledger import Accounts,check,read_csv
from witness import S,load,groups,ceil

def dec(q,up=False):
    check(q>=0,"unsigned rate")
    d=10**9
    n=ceil(q.numerator*d,q.denominator) if up else q.numerator*d//q.denominator
    return f"{n//d}.{n%d:09d}"

def bounds(year,fine):
    acc,X,B,trials=load(year)
    rows={r["bundle"]:r for r in read_csv(ROOT/"results","bundle_bounds.csv")
          if int(r["year"])==year and r["partition"]==("fine" if fine else "pooled")}
    def whole(row,key):
        v=Q(row[key])*S
        check(v.denominator==1,"input scale")
        return int(v)
    errors=[whole(rows[k],"order_error_max") for k in ("foreign","domestic")]
    lo,hi=[whole(rows["foreign"],k) for k in ("direct_low","direct_high")]
    check(max(whole(rows[k],"feedback_max") for k in ("foreign","domestic"))<S,
          "convex combination is productive")
    data=defaultdict(list)
    for i,r in enumerate(acc):
        if X[i]:
            a,g=r["node"].split("_",1)
            code=tim_group(g) if fine and sectors(g)=="M" else sectors(g)
            data[a,code].append([(z[i],ceil(e,X[i])) for z,e in zip(trials,errors)])
    lower=[]
    upper=[]
    for a,g,nlo,nhi in groups(year,fine):
        options=data[a,g]
        if not options:
            check(nlo==0,"inactive population")
            continue
        lower.append([tuple(10000*nlo*max(0,x-e) for x,e in pair) for pair in options])
        if a=="USA":
            upper.append([tuple(10000*nhi*(x+e) for x,e in pair) for pair in options])
    for i,k in enumerate(("foreign","domestic")):
        cn=sum(min(v[i] for v in candidates) for candidates in lower)
        un=sum(max(v[i] for v in candidates) for candidates in upper)
        check((cn,un)==(whole(rows[k],"ex_MAR_lower"),whole(rows[k],"US_upper")),
              "endpoint agreement")
    b=Accounts.load(year)
    save=(2*b.pay[b.node.index("USA_E")]+1)*100
    return lo,hi,upper,lower,save,sum(B[0]),sum(B[1])

def envelope(groups,choose,t):
    # The pair of integer slopes comes from a full supporting assignment.
    n,d=t.numerator,t.denominator
    x=y=0
    for options in groups:
        a,b=choose(options,key=lambda v:v[0]*d+v[1]*n)
        x+=a
        y+=b
    return x,y

def planes(problem,t):
    lo,hi,upper,lower=problem[:4]
    a,b=envelope(upper,max,t)
    c,d=envelope(lower,min,t)
    # At t, both affine functions must be strictly positive.
    return [(c-hi,d-hi),(lo*c-hi*a,lo*d-hi*b)],a+b*t,c+d*t

def available(conditions,t):
    return all(a+b*t>0 for a,b in conditions)

def limiting(problem):
    _,hi,_,_,save,F,D=problem
    t=Q(D,F)
    count=0
    while True:
        # For t beyond D/F the cap weakly increases. All restrictions hold
        # strictly at zero, and each violated supporting line provides
        # an exact upper bound for all feasible t.
        conditions,u,c=planes(problem,t)
        roots=[]
        for a,b in conditions:
            check(a>0,"the imported-only endpoint must work")
            if a+b*t<0:
                roots.append(Q(a,-b))
        if not roots:
            return t,1+Q(save*hi,F)/c,count
        count+=1
        new=min(roots)
        check(0<new<t and count<1000,"finite supporting planes")
        t=new

def purchase(problem,t,cap):
    lo,hi,_,_,save,F,D=problem
    conditions,u,c=planes(problem,t)
    if available(conditions,t):
        usmax=Q(lo,1)/u
        ceiling=min(usmax,1/(1+t),(cap-1)*F/save)
        if t:
            ceiling=min(ceiling,(cap-1)*D/save/t)
        floor=Q(hi,1)/c
        if floor<ceiling:
            x=(ceiling+floor)/2
            check(x>0 and x*(1+t)<=1 and max(x/F,t*x/D)*save<=cap-1
                  and x*u<lo and x*c>hi,"witness")
            return x,x*t
    return None

def result(problem):
    lo,hi,_,_,save,F,D=problem
    old=Q(D,F)
    constraints,us,chain=planes(problem,old)
    current=available(constraints,old)
    t,cap,count=limiting(problem)
    check(0<t<=old and (not current or t==old),"feasible region")
    strict_cap=Q(1+int(cap*1000),1000)
    point=None
    for power in range(32):
        point=purchase(problem,t*(1-Q(1,2**power)),strict_cap)
        if point:
            break
    check(point is not None,"strict witness")
    x,y=point
    check(not current,"old mix now works, extend the search past the observed ratio")
    x,y=Q(dec(x)),Q(dec(y))
    _,u,c=planes(problem,y/x)
    check(x>0 and y>0 and x+y<=1 and max(x/F,y/D)*save<=strict_cap-1
          and x*u<lo and x*c>hi,"displayed strict example")
    _,a,b=planes(problem,Q(1,18))
    common=1+max(Q(9,10*F),Q(1,20*D))*save
    min_share=1/(1+t)
    foreign=1+Q(save*hi,F)/planes(problem,Q(0))[2]
    return [dec(Q(F,F+D)),dec(us/(S*(1+old)),True),dec(chain/(S*(1+old))),
            int(current),dec(min_share),dec(foreign,True),dec(cap),dec(cap,True),
            int(cap<2),count,dec(strict_cap),dec(x),dec(y),
            dec(common,True),dec(9*a/(10*S),True),dec(9*b/(10*S)),
            int(9*a<10*lo and 9*b>10*hi)]

def generate():
    rows=[["year","partition","old_foreign","old_US_upper","old_67_lower","old_pass_any_share",
           "least_foreign_among_extra_inf","foreign_only_cap_upper","best_cap_lower",
           "best_cap_upper","strict_below_double","cuts","example_cap","example_F",
           "example_D","cap_90_05","US_upper_90_05","lower_67_90_05","opposite_90_05"]]
    for y in YEARS:
        for fine in (False,True):
            rows.append([y,"fine" if fine else "pooled",*result(bounds(y,fine))])
    return {"mix.csv":render(rows)}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    put(generate(),ROOT/"results",args.write)
    print("common input cap and strict examples OK")
