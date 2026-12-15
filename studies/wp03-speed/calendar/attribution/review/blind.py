"""First pass for WP03-C6. No project code imports or reads beyond the four named files."""
from fractions import Fraction as F
from itertools import permutations
from math import comb, fsum, isfinite
from statistics import median
from pathlib import Path
import csv
import hashlib

HERE=Path(__file__).resolve().parent
TOL=1e-10
WIDTH=60
FAST=12
HORIZON=60
DATES=tuple(f'{1995+i//12:04}-{1+i%12:02}' for i in range(369))
NCOHORT=len(DATES)-HORIZON+1
NSTART=NCOHORT-WIDTH+1
LABELS={'first_E':('UE','UU_noE','NE','NU_noE'),
        'first_stay':('UE_move','UU','NE_move','NN')}
PERMS=list(permutations(range(4)))
CHANNELS=tuple(range(4))
CODES=tuple(range(16))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def check_inputs(base):
    hashes={}
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        sha,label=line.split('  ')
        assert label in ('data/flows.csv','design.md','attribution/design.md','attribution/DESIGN.sha256')
        assert digest(base/label)==sha,label
        hashes[label]=sha
    assert len(hashes)==4
    assert (base/'attribution/DESIGN.sha256').read_text().split()==[hashes['attribution/design.md'],'design.md']

def load(base):
    check_inputs(base)
    with (base/'data/flows.csv').open(encoding='utf-8',newline='') as f:
        table=csv.DictReader(f)
        assert set(table.fieldnames)=={'month'}|{a+b for a in 'EUN' for b in 'EUN'}
        rows=[r for r in table if DATES[0]<=r['month']<=DATES[-1]]
    assert tuple(row['month'] for row in rows)==DATES
    def triple(r,y):
        v=tuple(int(r[y+x]) for x in 'EUN')
        assert min(v)>=0 and sum(v)>0
        return v
    return [{o:triple(r,o) for o in 'EUN'} for r in rows]

def pool(rows):
    return {o:tuple(map(sum,zip(*(r[o] for r in rows)))) for o in 'EUN'}

def emit(folder,label,rows):
    assert rows
    def render(x):
        if isinstance(x,float):
            assert isfinite(x)
            return f'{x:.12e}' if label=='tests' else f'{x:.12f}'
        return x
    target=folder/(label+'.csv')
    with target.open('w',newline='',encoding='utf-8') as f:
        out=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        out.writeheader()
        for row in rows:
            assert set(row)==set(rows[0])
            out.writerow({k:render(v) for k,v in row.items()})
    assert target.stat().st_size<500000,target

def mean(a):
    return fsum(a)/len(a)

def sign(x):
    return int(x>TOL)-int(x< -TOL)

def roles(values):
    maxabs=max(abs(v) for v in values)
    return tuple(i for i,v in enumerate(values) if maxabs-abs(v)<=TOL)

def components(counts,o,rule):
    e,u,n=counts[o]
    if rule=='first_E':
        return F(e,e+u+n),F(u,u+n)
    stay,other=(u,n) if o=='U' else (n,u)
    return F(e,e+other),F(stay,e+u+n)

def live(x,y,o,rule):
    assert 0<=x<=1 and 0<=y<=1
    if rule=='first_E':
        u,n=(1-x)*y,(1-x)*(1-y)
    elif o=='U':
        u,n=y,(1-y)*(1-x)
    else:
        u,n=(1-y)*(1-x),y
    assert min(u,n)>=0 and u+n<=1
    return u,n

def kernels(rows,ref,rule):
    choice={}
    for o in 'UN':
        a,b=components(ref,o,rule)
        choice[o]=[]
        for row in rows:
            x,y=components(row,o,rule)
            opts=[live(x if i&1 else a,y if i&2 else b,o,rule) for i in range(4)]
            assert opts[0]==tuple(F(k,sum(ref[o])) for k in ref[o][1:])
            assert opts[3]==tuple(F(k,sum(row[o])) for k in row[o][1:])
            choice[o].append([tuple(map(float,q)) for q in opts])
    # Order within a row is U then N. Destination E is absorbing in first-passage questions.
    for code in CODES:
        yield [(u[code&3],n[code>>2]) for u,n in zip(choice['U'],choice['N'])]

def backward(kernel,h=HORIZON):
    # B_t(h) counts the live observation now and integrates over only the following row.
    assert 1<=h<=len(kernel)
    old=[(1.,1.)]*len(kernel)
    for _ in range(1,h):
        old=[(1+a*u+b*n,1+c*u+d*n)
             for ((a,b),(c,d)),(u,n) in zip(kernel[1:],old[1:])]
    return [v[0] for v in old]

def forward(kernel,t,h=HORIZON):
    assert 1<=h<=len(kernel)-t
    u,n=1.,0.
    alive=[1.]
    for (a,b),(c,d) in kernel[t+1:t+h]:
        u,n=a*u+c*n,b*u+d*n
        assert min(u,n)>=0 and u+n<=alive[-1]+1e-14
        alive.append(u+n)
    assert len(alive)==h and 1<=fsum(alive)<=h+1e-12
    return fsum(alive)

def direct(rows):
    return [tuple(tuple(v/sum(r[o]) for v in r[o][1:]) for o in 'UN') for r in rows]

# Each block is 12 observations. Scale all signed and curvature weights by 60.
SIGNED=tuple(4 if 24<=j<36 else -1 for j in range(60))
KAPPA=tuple(sum(max(d-abs(j-i),0) for i in range(24,36) for d in (12,24)) for j in range(60))
def weights_test():
    assert sum(SIGNED)==sum(j*a for j,a in enumerate(SIGNED))==0
    assert KAPPA[0]==KAPPA[-1]==0 and min(KAPPA[1:-1])>0
    assert KAPPA==KAPPA[::-1] and KAPPA[29]==KAPPA[30]==max(KAPPA)==360
    assert sum(KAPPA)==60*144
    def two(z):
        x=sum(a*w for a,w in zip(SIGNED,z))
        y=-sum(KAPPA[j]*(z[j+1]-2*z[j]+z[j-1]) for j in range(1,59))
        assert x==y
        return F(x,60)
    assert two([1]*60)==two([3*i-87 for i in range(60)])==0
    assert two([i*i for i in range(60)])==-288
    for i in range(60):
        assert two([int(j==i) for j in range(60)])==F(SIGNED[i],60)

def gaps(w):
    assert len(w)==NCOHORT
    # Average of 5 blocks reproduces the slow schedule. Use symmetric contrasts to compute it.
    block=[mean(w[i:i+FAST]) for i in range(len(w)-FAST+1)]
    return [fsum(2*block[i+24]-block[i+24-d]-block[i+24+d] for d in (12,24))/5 for i in range(NSTART)]

def from_curvature(w):
    diff=[w[i-1]-2*w[i]+w[i+1] for i in range(1,len(w)-1)]
    return [-fsum(k*d for k,d in zip(KAPPA[1:-1],diff[i:i+58]))/60 for i in range(NSTART)]

def signed(w):
    return [fsum(a*z for a,z in zip(SIGNED,w[i:i+60]))/60 for i in range(NSTART)]

def compare(a,b):
    assert len(a)==len(b)
    return max(abs(v-w) for v,w in zip(a,b))

def decomposition(v):
    # Möbius dividends on all coalitions, then equal splitting within each interaction.
    d=list(v)
    for k in CHANNELS:
        mask=1<<k
        for j in CODES:
            if j&mask:
                d[j]-=d[j-mask]
    shares=[fsum(d[j]/j.bit_count() for j in CODES if j&(1<<k)) for k in CHANNELS]
    # Independent formula using marginal increments on subsets.
    marginal=[fsum((v[j|(1<<k)]-v[j])/(4*comb(3,j.bit_count()))
                   for j in CODES if not j&(1<<k)) for k in CHANNELS]
    orders=[]
    for perm in PERMS:
        path=[0.]*4
        visited=0
        for k in perm:
            path[k]=v[visited|(1<<k)]-v[visited]
            visited|=1<<k
        assert visited==15
        orders.append(path)
    means=list(map(mean,zip(*orders)))
    target=v[15]-v[0]
    errors=[compare(shares,marginal),compare(shares,means),abs(fsum(shares)-target),
            max(abs(fsum(row)-target) for row in orders)]
    group=[((v[m]-v[0])+(v[15]-v[15-m]))/2 for m in (3,12)]
    # Difference between grouping first and adding the two single-coordinate allocations.
    triple=(d[7]+d[11]-d[13]-d[14])/6
    errors.extend([abs(fsum(group)-target),abs(shares[0]+shares[1]-group[0]-triple)])
    return shares,orders,group,triple,max(errors)

def self_test():
    weights_test()
    job=((0.,0.),(0.,0.))
    stuck=((1.,0.),(0.,1.))
    leave=((0.,1.),(0.,0.))
    assert backward([job]*60)==[1.]
    assert backward([stuck]*60)==[60.]
    assert backward([leave]*60)==[2.]
    assert backward([stuck]+[job]*59)==[1.]
    assert backward([job]+[stuck]*59)==[60.]
    for t in range(60):
        path=[stuck]*60
        path[t]=job
        assert t==0 and backward(path)==[60.] or t>0 and backward(path)==[float(t)]
        assert backward(path)==[forward(path,0)]
    assert backward([job,leave,stuck],1)==[1.,1.,1.]
    # Coalition unanimity games form a linear basis. Verify signs and every interaction rank.
    for k in CODES:
        v=[float(j&k==k) for j in CODES]
        parts,orders,group,_,err=decomposition(v)
        assert err<TOL
        assert parts==[1/k.bit_count() if k&(1<<i) else 0. for i in CHANNELS]
        assert all(group[i]==(0. if not k&m else (1. if not k&(15-m) else .5)) for i,m in enumerate((3,12)))
    assert NCOHORT==310 and NSTART==251

def analyse(base,out):
    self_test()
    out.mkdir(parents=True,exist_ok=True)
    rows=load(base)
    actual=direct(rows)
    observed=backward(actual)
    target=signed(observed)
    assert max(compare(gaps(observed),target),compare(from_curvature(observed),target))<TOL
    starts={'all':list(range(NSTART)), 'material':[i for i,x in enumerate(target) if abs(x)>=.1]}
    assert starts['material']==[i for i,x in enumerate(target) if abs(x)>=.1-TOL]
    extremes=(target.index(min(target)),target.index(max(target)))
    emit(out,'waits',[dict(cohort=DATES[i],last=DATES[i+59],wait=w) for i,w in enumerate(observed)])
    emit(out,'extremes',[dict(start=DATES[s],offset=j,cohort=DATES[s+j],wait=observed[s+j],
                signed_x60=SIGNED[j],curvature_x60=KAPPA[j],
                second=None if j in (0,59) else observed[s+j-1]-2*observed[s+j]+observed[s+j+1],
                signed_term=SIGNED[j]*observed[s+j]/60,
                curvature_term=None if j in (0,59) else -KAPPA[j]*(observed[s+j-1]-2*observed[s+j]+observed[s+j+1])/60)
              for s in extremes for j in range(60)])
    refs={'full':pool(rows),'pre08':pool(rows[:156])}
    assert DATES[155]=='2007-12'
    pooled=[]
    for ref,counts in refs.items():
        for o in 'UN':
            x,y=components(counts,o,'first_E')
            a,b=components(counts,o,'first_stay')
            e,u,n=counts[o]
            pooled.append(dict(reference=ref,origin=o,E=e,U=u,N=n,job=float(x),U_given_no_job=float(y),
                                job_given_move=float(a),stay=float(b)))
    emit(out,'pooled',pooled)
    summaries=[]; route=[]; vertices=[]; groups=[]; tests=[]; all_results={}
    for rname,ref in refs.items():
        for rule,labels in LABELS.items():
            header={'reference':rname,'factorisation':rule}
            check={'forward':0.,'weights':0.,'curvature':0.,'endpoints':0.,'shapley':0.,'origin_invariance':0.}
            game=[]; atstart=[]; terms=[]
            for mask,kernel in enumerate(kernels(rows,ref,rule)):
                w=backward(kernel)
                validate=[forward(kernel,t) for t in range(NCOHORT)]
                gg=gaps(w)
                check['forward']=max(check['forward'],compare(w,validate))
                check['weights']=max(check['weights'],compare(gg,signed(w)))
                check['curvature']=max(check['curvature'],compare(gg,from_curvature(w)))
                if mask==0:
                    fixed=backward(direct([ref]*len(rows)))
                    check['endpoints']=max(check['endpoints'],compare(w,fixed),max(map(abs,gg)))
                if mask==15:
                    check['endpoints']=max(check['endpoints'],compare(gg,target),compare(w,observed))
                game.append(gg)
            for i in range(NSTART):
                v=[game[mask][i] for mask in CODES]
                vertices.append(dict(**header,start=DATES[i],**{f'v{m:02}':v[m] for m in CODES}))
                phi,orders,block,triple,error=decomposition(v)
                check['shapley']=max(check['shapley'],error,abs(fsum(phi)-target[i]))
                if rule=='first_stay':
                    old=all_results[rname,'first_E'][i]
                    check['origin_invariance']=max(check['origin_invariance'],compare(old['block'],block),
                        max(abs(old['v'][m]-v[m]) for m in (0,3,12,15)))
                g=target[i]
                sums=(phi[0]+phi[1],phi[2]+phi[3])
                atstart.append(dict(v=v,phi=phi,orders=orders,block=block,sums=sums))
                context=dict(start=DATES[i],gap=g,material=int(i in starts['material']))
                groups.append(dict(**header,**context,first_U=v[3],first_N=v[12],group_U=block[0],group_N=block[1],
                                   sum_U=sums[0],sum_N=sums[1],sum_U_minus_group_U=triple))
                for k,label in enumerate(labels):
                    paths=[v0[k] for v0 in orders]
                    terms.append(dict(**context,channel=label,only=v[1<<k],last=v[15]-v[15-(1<<k)],term=phi[k],
                                      minimum=min(paths),maximum=max(paths),dominant=int(k in roles(phi)),
                                      same_sign=int(sign(phi[k])==sign(g)),
                                      orders_same=sum(sign(x)==sign(g) for x in paths),
                                      orders_largest=sum(k in roles(row) for row in orders)))
            emit(out,f'parts_{rname}_{rule}',terms)
            all_results[rname,rule]=atstart
            tests.append(dict(**header,**check))
            assert max(check.values())<TOL,check
            for subset,ids in starts.items():
                sample=[atstart[i] for i in ids]
                annotation=dict(**header,sample=subset,n=len(ids))
                for k,label in enumerate(labels):
                    vals=[e['phi'][k] for e in sample]
                    relevant=[a for a in terms if a['channel']==label and (subset=='all' or a['material'])]
                    assert len(relevant)==len(vals)
                    summaries.append(dict(**annotation,channel=label,largest=sum(a['dominant'] for a in relevant),
                      same=sum(a['same_sign'] for a in relevant),opposite=sum(sign(a['term'])*sign(a['gap'])==-1 for a in relevant),
                      zero=sum(sign(x)==0 for x in vals),average=mean(vals),mean_abs=mean(list(map(abs,vals))),
                      median_abs=median(map(abs,vals)),min=min(vals),max=max(vals),
                      both_signs=sum(min(0,a['minimum'])< -TOL and a['maximum']>TOL for a in relevant),
                      always_same=sum(a['orders_same']==24 for a in relevant),
                      always_largest=sum(a['orders_largest']==24 for a in relevant),
                      mean_span=mean([a['maximum']-a['minimum'] for a in relevant]),
                      only_same=sum(sign(a['only'])==sign(a['gap']) for a in relevant),
                      only_mae=mean([abs(a['only']-a['gap']) for a in relevant])))
                route.append(dict(**annotation,all_positive=sum(sign(target[i])==1 for i in ids),
                          all_negative=sum(sign(target[i])==-1 for i in ids),ties=sum(len(roles(v['phi']))>1 for v in sample),
                          U_largest_term=sum(any(k<2 for k in roles(v['phi'])) for v in sample),
                          U_larger_sum=sum(0 in roles(v['sums']) for v in sample),
                          U_larger_block=sum(0 in roles(v['block']) for v in sample),
                          changed_sum_vs_block=sum(roles(v['block'])!=roles(v['sums']) for v in sample),
                          mean_U_abs=mean([abs(v['block'][0]) for v in sample]),
                          mean_N_abs=mean([abs(v['block'][1]) for v in sample]),
                          U_group_sign=sum(sign(atstart[i]['block'][0])==sign(target[i]) for i in ids),
                          N_group_sign=sum(sign(atstart[i]['block'][1])==sign(target[i]) for i in ids),
                          max_triple=max(abs(v['block'][0]-v['sums'][0]) for v in sample)))
    changes=[]
    for label,key1,key2 in [('reference_first_E',('full','first_E'),('pre08','first_E')),
                            ('reference_first_stay',('full','first_stay'),('pre08','first_stay')),
                            ('factorisation_full',('full','first_E'),('full','first_stay')),
                            ('factorisation_pre08',('pre08','first_E'),('pre08','first_stay'))]:
        for subset,ids in starts.items():
            pairs=[(all_results[key1][i],all_results[key2][i]) for i in ids]
            delta=[compare(a['phi'],b['phi']) for a,b in pairs]
            best=delta.index(max(delta))
            changes.append(dict(comparison=label,sample=subset,n=len(ids),
                top_index_change=sum(roles(v['phi'])!=roles(u['phi']) for v,u in pairs),
                top_origin_change=sum({k//2 for k in roles(v['phi'])}!={k//2 for k in roles(u['phi'])} for v,u in pairs),
                sum_origin_change=sum(roles(v['sums'])!=roles(u['sums']) for v,u in pairs),
                block_origin_change=sum(roles(v['block'])!=roles(u['block']) for v,u in pairs),
                any_sign_change=sum(any(sign(x)!=sign(y) for x,y in zip(a['phi'],b['phi'])) for a,b in pairs),
                largest_shift=max(delta),where=DATES[ids[best]],
                block_max_shift=max(compare(a['block'],b['block']) for a,b in pairs)))
    for label,values in [('tests',tests),('vertices',vertices),('summary',summaries),('groups',groups),('route',route),('changes',changes)]:
        emit(out,label,values)
    print(f'{len(rows)} months, {NCOHORT} cohorts, {NSTART} starts, {len(starts["material"])} material, {len(vertices)*16} set values')
    print('Extremes',[(DATES[t],target[t]) for t in extremes])
    print('Maximum numerical error',max(v for row in tests for v in row.values() if isinstance(v,float)))

if __name__=='__main__':
    import sys
    if not __debug__ or sys.version_info<(3,10):
        raise RuntimeError('Use Python 3.10+ with assertions')
    if len(sys.argv)!=3:
        raise SystemExit('python3 -B blind.py CALENDAR_ROOT OUTPUT')
    analyse(Path(sys.argv[1]),Path(sys.argv[2]))
