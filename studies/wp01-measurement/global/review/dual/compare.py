"""Post-blind check, run without -O. No writes to global study."""
import sys
sys.dont_write_bytecode=True
from independent import *
import random
sys.path.insert(0,str(BASE))
from bounds import optimize

def cross():
    rng=random.Random(822)
    for it in range(250):
        n = rng.randint(1,6)
        P=F(rng.randint(0,1000),10)
        Q=F(rng.randint(0,1000),10)
        m=[rng.randint(1,100) for _ in range(n)]
        c=[rng.randint(-7,7) for _ in range(n)]
        rad=rng.choice([0,5,50,200,F(5,9),F(166,7)])
        mono=bool(it%2)
        d=Q-P
        a=max(d-rad,0 if mono and d>=0 else -100)
        b=min(d+rad,0 if mono and d<=0 else 100)
        for sign in (-1,1):
            required=sign*support(m,[k*sign for k in c],P,Q,a,b)
            actual,x,z=optimize(c,m,P,Q,sign==1,mono,rad)
            assert required==actual==sum(k*(v-u) for k,u,v in zip(c,x,z))
            assert all(0<=u<=100 and 0<=v<=100 and a<=v-u<=b for u,v in zip(x,z))
            for vec,q in [(x,P),(z,Q)]:
                assert sum(h*t for h,t in zip(m,vec))==q*sum(m)
    print('500 exact implementation and witness comparisons passed')

def arithmetic():
    rng=random.Random(411)
    for it in range(300):
        m=[rng.randint(1,100)/100 for _ in range(3)]
        try:
            optimize([1,-1,0],m,17,19)
        except (ValueError,ArithmeticError) as err:
            print("Float mass contract test",m,type(err).__name__,repr(err))
            break
    else: print("No float failure observed")

def tables():
    full,groups=frame()
    k=len(full)//4
    with (BASE/'results/pools.csv').open() as f:
        rows=list(csv.DictReader(f))
    thresholds=0
    for s in rows:
        mode=s['estimate_weight']
        age=s['pool_weight']=='age'
        mono=s['assumption']=='monotone'
        coeff={}
        for sign,tail in [(-1,full[:k]),(1,full[-k:])]:
            wt={r['code']:F(1) if mode=='equal' else F(r[mode] or 0) for r in tail if r['code']!=s['remove']}
            coeff.update({i:sign*v/sum(wt.values()) for i,v in wt.items()})
        selected={'example':['C2'],'all':list(groups),'except_missing':[g for g in groups if g!='C4']}[s['scenario']]
        fixed=sum(coeff.get(r['code'],0)*r['d'] for r in full if r['repeated'] not in selected)
        def value(sign,rad):
            result=sign*fixed
            for key in selected:
                rr=groups[key]
                p,q=F(rr[0]['q1_26']),F(rr[0]['q2_26'])
                m=[F(r['age'] or 0) if age else F(1) for r in rr]
                c=[sign*coeff.get(r['code'],0) for r in rr]
                lo=max(0 if mono else -100,q-p-rad)
                hi=min(100,q-p+rad)
                result+=support(m,c,p,q,lo,hi) if min(m)>0 else sum(max(x*lo,x*hi) for x in c)
            return sign*result
        low=value(-1,200)
        for key,z in [('printed',value(-1,0)),('minimum',low),('maximum',value(1,200))]+[('min_at_'+d,value(-1,F(d))) for d in ['0.5','1','2','5']]:
            assert abs(z-F(s[key]))<F(51,10**12),(s,z,key)
        if s['radius_allowing_zero']:
            r=F(s['radius_allowing_zero'])
            tol=F(1,10**9)
            assert value(-1,r-tol)>0>=value(-1,r+tol),s
            thresholds+=1
        else: assert low>0
    print(len(rows),'rows with 7 reported values verified plus',thresholds,'non-empty and',len(rows)-thresholds,'empty breakpoints verified')
if __name__=='__main__':
    cross()
    arithmetic()
    tables()
