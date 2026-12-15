"""Exact finite schedule identity and four-channel order attribution for WP03-C."""
import csv
from fractions import Fraction
from itertools import permutations
from math import fsum, factorial
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from flows import entries, months, FIRST, LAST, pooled

DATES=months(FIRST,LAST)
SOURCE=entries()
INPUTS=[SOURCE[x] for x in DATES]
DATA=[pooled([v]) for v in INPUTS]
NAMES=('U_to_E','N_to_E','U_split','N_split')
BASES={'full':pooled(INPUTS),'early':pooled(INPUTS[:DATES.index('2007-12')+1])}
CHANNELS=tuple(range(4))
ORDERS=tuple(permutations(CHANNELS))
TOL=1e-10
WEIGHT=tuple(Fraction(4 if 24 <= i < 36 else -1,60) for i in range(60))
K=tuple(-sum(WEIGHT[i]*(i-j) for i in range(j+1,60)) for j in range(1,59))


def curved(v):
    assert len(v)==60
    return -fsum(float(z)*fsum((a,-2*b,c)) for z,a,b,c in zip(K,v,v[1:],v[2:]))


def gaps(z):
    assert len(z)==310
    return [fsum(z[t+24:t+36])/12-fsum(z[t:t+60])/60 for t in range(251)]


def mix(base,actual,mask):
    out=[]
    for j in CHANNELS[:2]:
        a=(actual if mask & (1<<j) else base)[j+1]
        b=(actual if mask & (4<<j) else base)[j+1]
        p=a[0]
        r=b[1]/(b[1]+b[2])
        q=(1-p)*r,(1-p)*(1-r)
        assert min(q)>=0 and 0<=sum(q)<=1
        out.append(q)
    return out


def waits(base,mask,data=DATA):
    qs=[mix(base,m,mask) for m in data]
    out=[]
    for b in range(len(data)-59):
        u,n=1.,0.
        live=[1.]
        for x,y in qs[b+1:b+60]:
            u,n=u*x[0]+n*y[0],u*x[1]+n*y[1]
            assert u>=0 and n>=0 and u+n<=live[-1]+1e-14
            live.append(u+n)
        assert len(live)==60
        out.append(fsum(live))
    return out


def sign(x):
    return int(x>TOL)-int(x < -TOL)


def contrib(g):
    # All marginal effects in the full order enumeration. Verify with
    # subset weights |S|! (3 - |S|)! / 4! and retain order sensitivity.
    diff=[[] for _ in CHANNELS]
    for perm in ORDERS:
        i=0
        for item in perm:
            j=i|(1<<item)
            diff[item].append(g[j]-g[i])
            i=j
    phi=[fsum(q)/24 for q in diff]
    alt=[]
    for i in CHANNELS:
        bit=1<<i
        h=fsum(factorial(j.bit_count())*factorial(3-j.bit_count())*(g[j|bit]-g[j])
               for j in range(16) if not j&bit)/24
        alt.append(h)
    assert max(abs(x-y) for x,y in zip(phi,alt))<1e-12
    assert abs(fsum(phi)-(g[15]-g[0]))<1e-12
    largest=max(map(abs,phi))
    top=[i for i,p in enumerate(phi) if largest-abs(p)<=TOL]
    return [(phi[i], min(d), max(d),i in top) for i,d in enumerate(diff)]


def save(dest,name,rows):
    with (dest/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        for r in rows:
            w.writerow([format(x,'.12f') if isinstance(x,float) else x for x in r])


def produce(dest=HERE):
    with (HERE.parent/'results'/'primary.csv').open() as f:
        reference=list(csv.DictReader(f))
    assert len(reference)==251
    assert all(z>0 for z in K) and K==K[::-1] and sum(K)==144
    weights=[['offset','signed_sixtieths','curvature_sixtieths']]
    for j,(w,q) in enumerate(zip(WEIGHT,(0,*K,0))):
        assert int(60*w)==60*w and int(60*q)==60*q
        weights.append([j,int(60*w),int(60*q)])
    results=[['baseline','start','base_gap','actual','U_to_E_alone','leader']+
             [n+t for n in NAMES for t in ('','_lo','_hi')]]
    details=[['baseline','start']+['mask_'+str(i) for i in range(16)]]
    counts=[['baseline','sample','channel','n','largest','agree','zero','mean_abs',
             'mean_signed','order_both_signs','min','max']]
    curve=[['birth','wait','second_diff']]
    shift=[['start','base_gap','switch_leader','max_shift']+
           ['sign_switch_'+n for n in NAMES]]
    checks=[]
    for label,base in BASES.items():
        values={m:waits(base,m) for m in range(16)}
        contrast={m:gaps(z) for m,z in values.items()}
        rec=[]
        worst=0
        for i,row in enumerate(reference):
            assert DATES[i]==row['start']
            g=[contrast[m][i] for m in range(16)]
            actual=g[-1]
            errors=[abs(actual-curved(values[15][i:i+60])),
                    abs(actual-float(row['gap_wait'])),abs(g[0]),
                    abs(float(row['slow_wait'])-fsum(values[15][i:i+60])/60),
                    abs(float(row['fast_wait'])-fsum(values[15][i+24:i+36])/12)]
            worst=max(worst,max(errors))
            assert worst<1e-9
            v=contrib(g)
            rec.append((actual,v,g[1]))
            top='|'.join(NAMES[j] for j in CHANNELS if v[j][3])
            results.append([label,DATES[i],g[0],actual,g[1],top,*[x for q in v for x in q[:3]]])
            details.append([label,DATES[i],*g])
        for sample in ['all','material']:
            ss=[x for x in rec if sample=='all' or abs(x[0])>=.1]
            for j,n in enumerate((*NAMES,'U_to_E_alone')):
                v=[(x,r[j] if j<4 else (u,u,u,False)) for x,r,u in ss]
                vs=[p[0] for x,p in v]
                counts.append([label,sample,n,len(ss),sum(p[3] for x,p in v) if j<4 else '.',
                               sum(sign(x)==sign(p[0]) for x,p in v),sum(sign(d)==0 for d in vs),
                               fsum(abs(d) for d in vs)/len(ss),fsum(vs)/len(ss),
                               sum(sign(p[1])*sign(p[2])==-1 for x,p in v) if j<4 else '.',
                               min(vs),max(vs)])
        if label=='full':
            keep=rec
            w=values[15]
            for i,q in enumerate(w):
                delta=fsum((w[i-1],-2*q,w[i+1])) if 0<i<len(w)-1 else '.'
                curve.append([DATES[i],q,delta])
        else:
            assert values[15]==w
            for i,((x,a,u),(y,b,v)) in enumerate(zip(keep,rec,strict=True)):
                assert x==y
                shift.append([DATES[i],x,int(any(r[3]!=s[3] for r,s in zip(a,b))),
                              max(abs(r[0]-s[0]) for r,s in zip(a,b)),
                              *(int(sign(r[0])*sign(s[0])==-1) for r,s in zip(a,b))])
        print(label,'max error against rounded tables or identity',worst)
    for n,a in [('kernel',weights),('curve',curve),('channels',results),('masks',details),
                ('summary',counts),('reference',shift)]:
        save(dest,n+'.csv',a)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    produce()
