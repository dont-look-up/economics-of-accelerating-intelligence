from parse import read
from fractions import Fraction as Q
from itertools import product,combinations
from math import prod
from collections import defaultdict

data = {d['code']:d for d in read('frame.csv')}
frame = sorted([k for k,d in data.items() if d['status']=='in frame'],
               key=lambda k:Q(data[k]['gdp'])/Q(data[k]['population']))
assert len(frame)==141
groups={g:sorted(k for k,d in data.items() if d['repeated']==g) for g in ['C1','C2','C3','C4','C5','C6']}
assert sum(map(len,groups.values()))==36
def age(k):
    return int(data[k]['age'] or 0)


def solve(group,c,protection):
    names=groups[group]
    w={k:(1 if protection=='equal' else 0 if group=='C4' else age(k)) for k in names}
    ratios={c[k]/w[k] for k in names if w[k]} or {Q(0)}
    choices=[]
    for b in range(len(names)+1):
        solutions=set()
        best=Q(1000)
        for u in ratios:
            loss={k:abs(c[k]-u*w[k]) for k in names}
            cutoff=sorted(loss.values(),reverse=True)[max(0,b-1)]
            required=[k for k in names if loss[k]>cutoff]
            tied=[k for k in names if loss[k]==cutoff]
            val=sum(loss.values())-sum(loss[k] for k in required)-(b-len(required))*cutoff
            if val>best:continue
            if val<best:
                best=val
                solutions.clear()
            solutions.update(tuple(sorted(required+list(z))) for z in combinations(tied,b-len(required)))
        choices.append((best,len(solutions),min(solutions)))
    return choices


def compute(target,protection):
    c=defaultdict(Q)
    for sign,tail in [(-1,frame[:35]),(1,frame[-35:])]:
        weights={k:(age(k) if target=='age' else 1) for k in tail}
        for k in tail:c[k]=Q(sign*weights[k],sum(weights.values()))
    pools=[solve(g,c,protection) for g in groups]
    result={}
    for alloc in product(*(range(len(p)) for p in pools)):
        b=sum(alloc)
        picked=[p[i] for p,i in zip(pools,alloc)]
        val=2*sum(u[0] for u in picked)
        if b in result and result[b][0]<val:continue
        ways=prod(u[1] for u in picked)
        names=tuple(sorted(k for row in picked for k in row[2]))
        if b in result and result[b][0]==val:
            ways+=result[b][1]
            names=min(names,result[b][2])
        result[b]=val,ways,names
    return result


if __name__=='__main__':
    for t,p in product(['equal','age'],repeat=2):
        for b,(cost,count,names) in sorted(compute(t,p).items()):
            print(t,p,b,f'{float(cost):.12f}',count,*([','.join(names)] if names else []))
