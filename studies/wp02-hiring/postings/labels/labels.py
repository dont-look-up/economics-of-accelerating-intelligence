"""Audit reported interactions and binary classification summaries, IZA DP 18723."""
import json,csv,math
from decimal import Decimal,localcontext
from fractions import Fraction as Q
from pathlib import Path
from itertools import product
import argparse

HERE = Path(__file__).resolve().parent
CELLS = json.loads((HERE/'cells.json').read_text())
C = CELLS['table_C1']
J,S = C['junior'][3],C['senior'][3]
N = J+S
assert C['accuracy'][1]==C['macro'][3]==C['weighted'][3]==N


def compatible(x,y,v):
    return (2*v-1)*y <= 200*x <= (2*v+1)*y


def feasible_recall(key):
    v = C[key][1]
    n = C[key][3]
    return range(((2*v-1)*n+199)//200, (2*v+1)*n//200+1)


def metrics(a,b):
    j,s = a+S-b,b+J-a
    return [(a,j,b,s),(a,J,b,S),(2*a,J+j,2*b,S+s)]


def feasible(a,b):
    # Cumulative screens after the two recalls.
    rows = metrics(a,b)
    for k,(x,y,z,t) in enumerate(rows):
        if not compatible(x,y,C['junior'][k]) or not compatible(z,t,C['senior'][k]):
            return 0
    if not compatible(a+b,N,C['accuracy'][0]):
        return 1
    if not all(compatible(x*t+y*z,2*y*t,C['macro'][k]) for k,(x,y,z,t) in enumerate(rows)):
        return 2
    if not all(compatible(J*x*t+S*y*z,N*y*t,C['weighted'][k]) for k,(x,y,z,t) in enumerate(rows)):
        return 3
    return 4


def recover():
    """Return all feasible integer diagonals. Class margins fix both off-diagonals."""
    counts = [0]*5
    pairs = []
    for a,b in product(feasible_recall('junior'),feasible_recall('senior')):
        n = feasible(a,b)
        counts[n]+=1
        if n==4:
            pairs.append((a,b))
    return [sum(counts[k:]) for k in range(5)],pairs


def intersect():
    """Alternative enumeration. Fix the number h of predicted senior ads.
    Every reported rate or average now has a fixed denominator, so every
    restriction is an integer interval for b, the correct senior count.
    """
    out = []
    x,y = feasible_recall('junior'),feasible_recall('senior')
    for h in range(J-x[-1]+y[0],J-x[0]+y[-1]+1):
        # a=b+J-h. Form (value at b=0, slope, denominator).
        u = J-h
        j = [(u,1,N-h),(u,1,J),(2*u,2,J+N-h)]
        s = [(0,1,h),(0,1,S),(0,2,S+h)]
        bounds = [((u,2,N),C['accuracy'][0])]
        for k,((A,B,D),(E,F,G)) in enumerate(zip(j,s)):
            bounds.extend([((A,B,D),C['junior'][k]),((E,F,G),C['senior'][k])])
            for name,n,m in [('macro',1,1),('weighted',J,S)]:
                bounds.append(((n*A*G+m*E*D,n*B*G+m*F*D,(n+m)*D*G),C[name][k]))
        lo,hi = 0,S
        for (a,b,d),v in bounds:
            lo = max(lo,-((200*a-(2*v-1)*d)//(200*b)))
            hi = min(hi,((2*v+1)*d-200*a)//(200*b))
        out.extend((b+u,b) for b in range(lo,hi+1))
    return sorted(out)


def interval(a,b,u,e):
    f,s = Q(J-a,J),Q(b,S)
    assert 0<=e<=(s-f)/2 and s+e<=1 and e<=f
    return max(Q(0),(u-f-e)/(s-f)),min(Q(1),(u-f+e)/(s-f))


def csvtable(out,name,rows):
    out.mkdir(exist_ok=True,parents=True)
    with (out/(name+'.csv')).open('w',newline='') as fp:
        w = csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:f'{float(v):.9f}' if isinstance(v,(float,Q)) else v for k,v in r.items()})


def regress(out):
    t = CELLS['table_1']
    rs = []
    for i,(b,se) in enumerate(zip(t['beta'],t['se']),1):
        pc = lambda x: 100*math.expm1(x)
        with localcontext() as ctx:
            ctx.prec = 34
            for h in [-1,0,1]:
                val = (Decimal(str(b))+h*Decimal('1.96')*Decimal(str(se))).exp()
                assert abs(pc(b+h*1.96*se)-float((val-1)*100))<1e-11
        rs.append(dict(column=i,log_coefficient=b,se=se,percent=pc(b),low=pc(b-1.96*se),
                       high=pc(b+1.96*se),neutralizing_pct=pc(-b)))
    csvtable(out,'log_effects',rs)
    binom = [dict(n=n,p=p,normal95_pp=196*math.sqrt(p*(1-p)/n))
             for n,p in product(CELLS['appendix_C']['monthly_N'],[.42,.74])]
    csvtable(out,'binomial',binom)


def run(out):
    regress(out)
    counts,pairs = recover()
    assert pairs==intersect(), 'matrix enumeration mismatch'
    csvtable(out,'counts',[dict(through=test,matrices=n) for test,n in
            zip(['recalls','class','accuracy','macro','weighted'],counts)])
    if not pairs:
        raise ArithmeticError('no jointly feasible counts')
    groups = {}
    for a,b in pairs:
        groups.setdefault(a,[]).append(b)
    csvtable(out,'diagonal',[dict(junior_correct=a,min_senior_correct=min(bs),max_senior_correct=max(bs),
                                       count=len(bs)) for a,bs in groups.items()])
    transfer(out,pairs)
    return counts,pairs


def transfer(out,pairs):
    # Integer probabilities in units of 1/(2000*J*S). Fixed supports.
    unit = J*S
    scale = 2000*unit
    ratios = [(a,b,(J-a)*2000*S,b*2000*J) for a,b in pairs]
    assert all(scale//10<=f<=scale*3//10 and scale*6//10<s<=scale*9//10
               for _,_,f,s in ratios)
    class Box:
        def __init__(self,**meta):
            self.fields = meta
            self.low,self.high = (2,1,None,None),(-2,1,None,None)
        def add(self,n,d,m,k,a,b):
            assert d>0 and k>0 and n*k<=m*d
            if n*self.low[1]<self.low[0]*d:
                self.low = n,d,a,b
            if m*self.high[1]>self.high[0]*k:
                self.high = m,k,a,b
        def build(self):
            u,v,a,b = self.low
            w,y,c,d = self.high
            return dict(**self.fields,low=Q(u,v),high=Q(w,y),junior_low=a,senior_low=b,
                        junior_high=c,senior_high=d)
    appendix = CELLS['appendix_C']
    spans = [tuple(2*x for x in appendix[key]) for key in (
            'printed_51_predicted_senior_per_mille','printed_52_predicted_senior_per_mille')]
    levels = [u for span in spans for u in span]+[840]
    prevalence,delta = [],[]
    for drift in [0,50,100,200]:
        e = drift*unit
        for p in levels:
            for r in ([0,1] if p!=840 else [0]):
                box = Box(p=p/2000,allowance=drift/2000,rounding=r/2000)
                y,z = (p-r)*unit,(p+r)*unit
                for a,b,f,s in ratios:
                    # Equal shifts in both rates realize any offset in [-e,e].
                    g = s-f
                    box.add(max(0,y-f-e),g,min(g,z-f+e),g,a,b)
                prevalence.append(box.build())
        for low,hi in spans:
            y,z = low*unit,hi*unit
            settings = dict(first=low/2000,second=hi/2000,allowance=drift/2000)
            stable = Box(**settings,laws='constant')
            variable = Box(**settings,laws='varying')
            for a,b,f,s in ratios:
                g = s-f
                # Both shares must remain attainable for one common pair of rates.
                stable.add(z-y,g+2*e,z-y,max(s-e,z)-min(f+e,y),a,b)
                variable.add(max(0,z-f-e)-min(g,y-f+e),g,
                             min(g,z-f+e)-max(0,y-f-e),g,a,b)
            delta.extend([stable.build(),variable.build()])
    csvtable(out,'transfer',prevalence)
    csvtable(out,'gaps',delta)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=HERE/'audit')
    counts,pairs=run(parser.parse_args().out)
    print('Screens',counts)
