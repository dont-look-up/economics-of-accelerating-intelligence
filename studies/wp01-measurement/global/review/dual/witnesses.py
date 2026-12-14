from independent import *
from collections import defaultdict
full,groups=frame()
with (BASE/'results/witnesses.csv').open() as f:
    certs=list(csv.DictReader(f))
with (BASE/'results/pools.csv').open() as f:
    stats=list(csv.DictReader(f))
fields=['estimate_weight','scenario','remove','pool_weight','assumption']
key=lambda row:tuple(row[k] for k in fields)
cert=defaultdict(dict)
for r in certs:
    pair=(key(r),r['bound'])
    assert r['code'] not in cert[pair]
    cert[pair][r['code']]=r
assert len(cert)==2*len(stats)
tol=F(51,10**12)
for s in stats:
    for side,target in [('lower','minimum'),('upper','maximum')]:
        rr=cert[key(s),side]
        chosen={'example':['C2'],'all':list(groups),'except_missing':[g for g in groups if g!='C4']}[s['scenario']]
        assert set(rr)=={r['code'] for g in chosen for r in groups[g]}
        for g in chosen:
            members=groups[g]
            m=[F(r['age'] or 0) if s['pool_weight']=='age' else F(1) for r in members]
            for t,field in [('q1_26','possible_start'),('q2_26','possible_end')]:
                values=[F(rr[r['code']][field]) for r in members]
                assert min(values)>=0 and max(values)<=100
                if min(m)>0:
                    assert abs(sum(i*j for i,j in zip(m,values))/sum(m)-F(members[0][t])) < tol
        d={k:F(r['possible_end'])-F(r['possible_start']) for k,r in rr.items()}
        if s['assumption']=='monotone': assert min(d.values())>=0
        mode=s['estimate_weight']
        k=len(full)//4
        gap=0
        for sign,tail in [(-1,full[:k]),(1,full[-k:])]:
            wt={r['code']:F(1) if mode=='equal' else F(r[mode] or 0) for r in tail if r['code']!=s['remove']}
            gap+=sign*sum(wt.get(r['code'],0)*d.get(r['code'],r['d']) for r in tail)/sum(wt.values())
        assert abs(gap-F(s[target]))<5*tol
print(len(certs),'witness records checked,',len(cert),'extrema')
