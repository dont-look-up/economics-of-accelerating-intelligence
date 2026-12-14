"""G4. Sharp nonadaptive disclosure costs when the pooling rule is hidden."""
from fractions import Fraction as F
from itertools import product
from math import lcm
from pathlib import Path
import argparse
import csv

from analyze import read, ranked, bins, weights, groups, write
from information import keep, combine

HERE=Path(__file__).resolve().parent
RAD=F(2)
ERRORS=(F(0),F(1,20),F(1,4),F(1))
CASES=('age','revealed','hidden')


def prices(c,w,v):
    """Vertices of the line arrangement for the two-price support function."""
    if w==v:
        return sorted({(z/x,z/x) for z,x in zip(c,w)})
    vertical={z/x for z,x in zip(c,w)}
    horizontal={z/y for z,y in zip(c,v)}
    slopes={x/y for x,y in zip(w,v)}
    return sorted({(F(0),F(0))} | set(product(vertical,horizontal)) |
                  {(a,a*t) for a,t in product(vertical,slopes)} |
                  {(b/t,b) for b,t in product(horizontal,slopes)})


def pieces(c,w,v):
    """For query set S the envelope is min [R*b - (R-e)*sum_S savings_i]."""
    for a,b in prices(c,w,v):
        base=[abs(z-a*x)+abs(z-b*y) for z,x,y in zip(c,w,v)]
        saving=[u-abs(a*x-b*y) for u,x,y in zip(base,w,v)]
        if min(saving)<0:
            raise ArithmeticError('triangle inequality violated')
        yield sum(base),saving,(a,b)


def envelope(c,w,v,errors=ERRORS):
    """Exact integer support over every local mask and error bound.

    The least common denominator avoids placing rounded numbers in the
    design problem. Only binary integers are used in the inner loop.
    """
    if not (len(c)==len(w)==len(v)>0) or any(e<0 or e>RAD for e in errors):
        raise ValueError('invalid domain')
    planes=list(pieces(c,w,v))
    den=lcm(*(z.denominator for base,save,_ in planes for z in [base]+save))
    unit=lcm(*(e.denominator for e in errors))
    result=[None]*len(errors)
    for base,save,_ in planes:
        start=int(base*den*RAD*unit)
        delta=[0]
        for x in save:
            q=int(x*den)
            delta+=[s+q for s in delta]
        for k,e in enumerate(errors):
            factor=int(unit*(RAD-e))
            if result[k] is None:
                result[k]=[start-factor*z for z in delta]
            else:
                old=result[k]
                for m,z in enumerate(delta):
                    y=start-factor*z
                    if y<old[m]:
                        old[m]=y
    return [[F(x,den*unit) for x in row] for row in result]


def pairs(mass):
    if None in mass:
        # The equal-weight set is contained in the unconstrained age relaxation.
        zero=(F(0),)*len(mass)
        return [('free',zero,zero)]
    eq=(F(1),)*len(mass)
    return [('age',mass,mass),('equal',eq,eq),('mixed',mass,eq)]


def candidate(c,w,v,s,e):
    if not any(w):
        return 2*sum(abs(z)*(e if hit else RAD) for z,hit in zip(c,s)),(F(0),F(0))
    return min((RAD*base-(RAD-e)*sum(q for q,t in zip(save,s) if t),tag)
               for base,save,tag in pieces(c,w,v))


def local(c,mass):
    calc=[]
    for name,w,v in pairs(mass):
        if name=='free':
            vals=[[2*sum(abs(z)*(e if m&(1<<i) else RAD) for i,z in enumerate(c))
                   for m in range(1<<len(c))] for e in ERRORS]
        else:
            vals=envelope(c,w,v)
        calc.append(vals)
    return {(mode,e):[max(row[ei][mask] for row in calc[:k+1]) for mask in range(1<<len(c))]
            for k,mode in enumerate(CASES) for ei,e in enumerate(ERRORS)}


def hull(choices):
    """Convex hull in the two balance coordinates, retaining feasible histories."""
    by={(x,y):(x,y,h) for x,y,h in choices}
    pts=[by[p] for p in sorted(by)]
    if len(pts)<2:
        return pts
    def side(seq):
        stack=[]
        for p in seq:
            while len(stack)>1:
                a,b=stack[-2:]
                if (b[0]-a[0])*(p[1]-a[1])>(b[1]-a[1])*(p[0]-a[0]):
                    break
                stack.pop()
            stack.append(p)
        return stack[:-1]
    return side(pts)+side(reversed(pts))


def mix_origin(poly):
    """Recover the zero-mass point by convex combinations of support vertices."""
    for a in poly:
        if a[:2]==(0,0):
            return [(F(1),a)]
    def cross(a,b):
        return a[0]*b[1]-b[0]*a[1]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if cross(a,b)==0 and a[0]*b[0]+a[1]*b[1]<=0:
            k=0 if a[0]!=b[0] else 1
            t=b[k]/(b[k]-a[k])
            return [(t,a),(1-t,b)]
    a=poly[0]
    for b,c in zip(poly[1:],poly[2:]):
        q=(cross(b,c),cross(c,a),cross(a,b))
        if min(q)>=0 and sum(q)>0:
            return [(t/sum(q),p) for t,p in zip(q,(a,b,c))]
    raise ArithmeticError('no attaining histories')


def witness(c,w,v,s,e,price):
    """Assemble a primal certificate from the exposed faces of the member polygons."""
    a,b=price
    poly=[(F(0),F(0),[])]
    for z,l,r,hit in zip(c,w,v,s):
        eps=e if hit else RAD
        cap=RAD-2*eps
        points={(RAD,RAD),(-RAD,-RAD),(RAD,cap),(cap,RAD),(-RAD,-cap),(-cap,-RAD)}
        val=lambda t:(z-a*l)*t[0]-(z-b*r)*t[1]
        best=max(map(val,points))
        face=[p for p in points if val(p)==best]
        poly=hull([(x+l*p,y+r*q,h+[(p,q)]) for x,y,h in poly for p,q in sorted(face)])
    mix=mix_origin(poly)
    hist=[tuple(sum(t*p[2][i][j] for t,p in mix) for j in range(2)) for i in range(len(c))]
    for j,weights_j in enumerate((w,v)):
        if sum(m*u[j] for m,u in zip(weights_j,hist)):
            raise ArithmeticError('primal conservation')
    for (x,y),obs in zip(hist,s):
        if max(abs(x),abs(y))>RAD or (obs and abs(x-y)>2*e):
            raise ArithmeticError('infeasible transcript')
    return hist


def problem(data,target):
    lo,hi=[weights(data,t,target) for t in bins(ranked(data))]
    out={}
    for group,subset in sorted(groups(data).items()):
        ids=tuple(sorted(subset))
        c=tuple(hi.get(k,F(0))-lo.get(k,F(0)) for k in ids)
        mass=tuple(data[k]['age'] for k in ids)
        if not all(RAD<=data[k]['q2_26']<=100-RAD for k in ids):
            raise ArithmeticError('infeasible symmetric deviation')
        out[group]=(ids,c,mass)
    return out


def certify(groups_,target,mode,e,chosen):
    result=[]
    total=0
    for name,(ids,c,mass) in groups_.items():
        mask=tuple(int(i in chosen) for i in ids)
        options=[]
        for rule,w,v in pairs(mass)[:CASES.index(mode)+1]:
            val,price=candidate(c,w,v,mask,e)
            options.append((val,rule,price,w,v))
        val,rule,price,w,v=max(options)
        hist=witness(c,w,v,mask,e,price)
        if sum(z*(x-y) for z,(x,y) in zip(c,hist))!=val:
            raise ArithmeticError('duality gap')
        total+=val
        for k,(x,y),selected in zip(ids,hist,mask):
            result.append(dict(target=target,mode=mode,error=e,group=name,rule=rule,code=k,
                               selected=selected,x_exact=str(x),y_exact=str(y),
                               answer_exact=str((x+y)/2) if selected else '',
                               price_x=str(price[0]),price_y=str(price[1])))
    return total,result


def labelset(ids,mask):
    return tuple(k for i,k in enumerate(ids) if mask&(1<<i))


def solve(data,target):
    groups_=problem(data,target)
    slots={group:local(c,mass) for group,(_,c,mass) in groups_.items()}
    with (HERE/'results/information.csv').open() as f:
        original={int(r['budget']):r for r in csv.DictReader(f)
                  if r['target']==target and r['pool_weight']=='age'}
    history={}
    rows=[]
    certificates=[]
    def evaluate(choice,mode,e):
        def group_value(group,ids):
            mask=sum(1<<i for i,k in enumerate(ids) if k in choice)
            return slots[group][mode,e][mask]
        return sum(group_value(group,ids) for group,(ids,_,_) in groups_.items())
    for mode in CASES:
        for e in ERRORS:
            table={0:(F(0),(),1)}
            for group,(ids,_,_) in groups_.items():
                options={}
                for m,x in enumerate(slots[group][mode,e]):
                    keep(options,m.bit_count(),x,labelset(ids,m),1)
                table=combine(table,options)
            for b,(v,ids,n) in sorted(table.items()):
                if b:
                    assert table[b-1][0]>=v
                assert v==evaluate(ids,mode,e)
                assert len(set(ids))==b
                if mode!='age':
                    assert v>=history[CASES[CASES.index(mode)-1],e,b]
                if e!=0:
                    assert v>=history[mode,ERRORS[ERRORS.index(e)-1],b]
                history[mode,e,b]=v
                base=original[b]
                if mode=='age' and e==0:
                    assert n==int(base['minimizers']) and '+'.join(ids)==base['one_best']
                    assert abs(v-F(base['width_at_2pp']))<F(6,10**11)
                old=evaluate(set(base['one_best'].split('+')),mode,e)
                biggest=evaluate(set(base['largest_age_first'].split('+')),mode,e)
                assert min(old,biggest)>=v
                rows.append(dict(target=target,mode=mode,error=e,budget=b,diameter=v,
                                 minimizers=n,best='+'.join(ids),prior_plan=old,
                                 population_first=biggest))
                if b==7:
                    val,w=certify(groups_,target,mode,e,ids)
                    assert val==v
                    certificates.extend(w)
    return rows,certificates


def run(out):
    data=read()
    results=[]
    cert=[]
    for target in ('age','equal'):
        vals,wit=solve(data,target)
        results.extend(vals)
        cert.extend(wit)
    assert len(results)==888 and len(cert)==864
    out.mkdir(exist_ok=True,parents=True)
    write(out/'robust.csv',results)
    write(out/'certificates.csv',cert)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=HERE/'disclosure')
    run(p.parse_args().out)
