"""Post-derivation comparison. No study module imported."""
from parse import BASE,csv
from survey_check import *
from release_check import age,groups,compute,Q
from math import isclose

def rows(name):
    with (BASE/'results'/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))

def close(x,y):
    assert abs(float(x)-float(y))<6e-11,(x,y)


def actual_width(observed,target,protection):
    # Reparametrize h=2u−1; constrained variables form a fractional knapsack.
    tails=sorted([k for k,d in frame.items() if d['status']=='in frame'],
                 key=lambda k:Q(frame[k]['gdp'])/Q(frame[k]['population']))
    weights={}
    for s,ks in [(-1,tails[:35]),(1,tails[-35:])]:
        v={k:age(k) if target=='age' else 1 for k in ks}
        weights.update({k:Q(s*v[k],sum(v.values())) for k in ks})
    support=Q()
    for g,ids in groups.items():
        w={k:age(k) if protection=='age' else 1 for k in ids}
        c={k:weights.get(k,Q()) for k in ids if k not in observed}
        if not all(w.values()):
            support+=sum(abs(x) for x in c.values())
            continue
        left=Q(sum(w[k] for k in c),2)
        for k in sorted(c,key=lambda z:-c[z]/w[z]):
            used=min(w[k],left)
            support+=c[k]*(2*used/w[k]-1)
            left-=used
        assert left==0
    return 4*support


solutions={}
members=sorted((k for v in groups.values() for k in v),key=lambda k:(-age(k),k))
for r in rows('information'):
    key=r['target'],r['pool_weight']
    if key not in solutions:solutions[key]=compute(*key)
    b=int(r['budget'])
    width,n,names=solutions[key][b]
    close(r['radius_per_point'],width/2)
    close(r['width_at_2pp'],width*2)
    assert '+'.join(names)==r['one_best'] and int(r['minimizers'])==n
    assert '+'.join(members[:b])==r['largest_age_first']
    close(r['width_at_2pp'],actual_width(names,*key))
    close(r['largest_age_first_width'],actual_width(members[:b],*key))
assert len(rows('information'))==148
print('all 148 disclosure plans reproduced')
for key,v in solutions.items():
    print(key,'first zero',next(b for b in sorted(v) if not v[b][0]))
for r in read('europe.csv'):
    k=r['code']
    if not (r['persons'] and r['firms'] and frame.get(k,{}).get('h1_25')):continue
    for v in ('persons','firms','small','medium','large'):
        series[v][k]=D(r[v])
    for v in ('h1_25','h2_25'):
        series[v][k]=D(frame[k][v])
    series['income'][k]=D(frame[k]['gdp'])/D(frame[k]['population'])
complete=set(eu)&set(series['h1_25'])
pools={'EU27':set(eu),'complete_EU':complete,'without_NL':complete-{'NLD'},'extended':set(series['h1_25'])}
for r in rows('survey'):
    a,b,pool=r['x'],r['y'],pools[r['sample']]
    n,rho,tau,dis,t1,t2,joint,partial=stats(a,b,pool)
    leave=[stats(a,b,pool-{k})[1] for k in pool]
    for v,col in zip([n,rho,tau,dis,t1,t2,joint,partial,min(leave),max(leave)],
                      'n rho tau_b discordant tie_x tie_y overlap partial rho_min rho_max'.split()):
        close(v,r[col])
for r in rows('ranks'):
    pool=sorted(pools[r['sample']])
    k=r['code']
    for col,name in [('rank_x',r['x']),('rank_y',r['y']),('rank_gdp','income')]:
        close((len(pool)+1+rank(name,pool)[pool.index(k)])/2,r[col])
        if name!='income':
            top=sorted(pool,key=lambda i:(-series[name][i],i))[:len(pool)//4]
            assert int(k in top)==int(r['top_'+col[-1]])
    reduced=set(pool)-{k}
    close(corr(rank(r['x'],sorted(reduced)),rank(r['y'],sorted(reduced))),r['rho_without'])
for r in rows('pairs'):
    for a in ('x','y'):
        v=series[r[a]]
        assert sign(v[r['i']]-v[r['j']])==int(r['s'+a])
for r in rows('work'):
    for col,d in [('rounding_min',-cent/2),('work_population',0),('rounding_max',cent/2)]:
        assert D(r[col])==(D(r['use'])+d)*(D(r['work_given_user'])+d)/100
print('checked',[(k,len(rows(k))) for k in ('survey','ranks','pairs','work')])
