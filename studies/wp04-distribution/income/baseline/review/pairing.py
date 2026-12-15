"""Referee sensitivity to the extra assumption of matched direct/retirement ranks."""
from check import *
import math
wage=[v/100 for v in (8,13,19,25,35)]
direct=list(permutations((0.,0.,.03,.07,.90)))
pension=list(permutations((0.,.05,.15,.30,.50)))
summary={}
with Path(__file__).with_name('unbundled.csv').open('w',newline='') as fp:
    writer=csv.writer(fp,lineterminator='\n')
    writer.writerow(['markup','elasticity','payout','budget','min','max','min_unbundled','max_unbundled'])
    cases={}
    for row in read('synthetic_income.csv'):
        m,e,l,b=[float(row[k]) for k in ('markup','elasticity','payout','budget')]
        key=(m,l)
        if key not in cases:
            ratios=[]
            for da,pa in product(set(direct),pension):
                g=[.4*(v+l*u) for v,u in zip(da,pa)]
                x=sorted(.8*w+.2*h for w,h in zip(wage,g))
                y=sorted(.42*w+.55*(m-1)*h for w,h in zip(wage,g))
                ratios.append(y[2]/x[2])
            cases[key]=(min(ratios),max(ratios))
        lo,hi=[float(row['median_'+k]) for k in ('min','max')]
        low,high=[100*(v*(.55*m)**(-e-b)-1) for v in cases[key]]
        assert low<=lo+1e-10 and high>=hi-1e-10
        writer.writerow([m,e,l,b,lo,hi,low,high])
        flag=lambda a,b: 'negative' if b<0 else 'positive' if a>0 else 'both'
        key=flag(lo,hi),flag(low,high)
        summary[key]=summary.get(key,0)+1
        if key[0]!=key[1]: print(m,e,l,b,lo,hi,low,high)
print(summary)
