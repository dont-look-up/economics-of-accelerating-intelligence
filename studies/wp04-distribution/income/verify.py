"""Checks of the revision using no project imports.

The LP outputs are checked using all 125 columns directly for three lists,
and combinations of 1, 2 or 3 points in (A,B,D) space for the demand test.
All percentage tolerances are in reported units. Run with asserts enabled.
"""
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from itertools import product,permutations,combinations,accumulate
from pathlib import Path
from math import prod
import csv

getcontext().prec=70
ROOT=Path(__file__).resolve().parent
I=tuple(range(5))
ORD=tuple(''.join(p) for p in permutations('12345'))
SOURCES={125:F(11,16),150:F(33,40)}
SHARES={'common':(3,3,3,3,3),'low_wage_high':(5,4,3,2,1),'high_wage_high':(1,2,3,4,5)}
L=tuple(F(i,100) for i in (8,13,19,25,35))
DIRE=tuple(F(i,100) for i in (0,0,3,7,90))
PEN=tuple(F(i,100) for i in (0,5,15,30,50))


def data(name):
    with (ROOT/(name+'.csv')).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def decimal(q):
    q=F(q)
    return D(q.numerator)/D(q.denominator)


def growth(q):
    return 100*(decimal(q)**D('.05')-1)


def close(a,b,t='5.01e-11'):
    assert abs(D(a)-D(b))<D(t),(a,b)


def weights(code,total):
    w={k:F(v) for pair in code.split('|') for k,v in (pair.split('='),)}
    assert len(w)==len(code.split('|')) and min(w.values())>0 and sum(w.values())==total
    return w


def median(values,weights):
    target=sum(weights.values())/2
    running=0
    for v,w in sorted((values[k],s) for k,s in weights.items()):
        running+=w
        if running>=target:
            return v
    raise ArithmeticError


def cash(p,share,i,j,k):
    h=(DIRE[j]+share*PEN[k])*F(2,5)
    return L[i]*F('.8')+h/5,L[i]*F('.42')+(p-F('.55'))*h


def three_way():
    dual=data('results/three_way_dual')
    cases=data('results/three_way')
    assert len(cases)==6 and len(dual)==410
    costs=data('baseline/exact_bounds')
    for i,((m,l),z) in enumerate(zip(product((125,150),(0,4,10)),cases)):
        assert (int(z['markup']),int(z['payout']))==(m,l)
        entries={}
        for idx in product(I,repeat=3):
            x,y=cash(SOURCES[m],F(l,10),*idx)
            key=''.join(str(k+1) for k in idx)
            entries[key]=(10**6*x,10**6*y)
        x,y=({k:v[j] for k,v in entries.items()} for j in (0,1))
        assert all(y[k]*40>=x[k]*21 for k in entries)
        for side,metric,compare in [('lower','minimum','free_min'),('upper','maximum','free_max')]:
            w=weights(z[side],5)
            for axis,j in product(range(3),'12345'):
                assert sum(v for k,v in w.items() if k[axis]==j)==1
            a,b=median(x,w),median(y,w)
            assert b/a==F(z[metric])==F(costs[i][compare])
            if side=='upper':
                assert (a,b)==(int(z['old_q']),int(z['new_q']))
        checks=[r for r in dual if (int(r['markup']),int(r['payout']))==(m,l)]
        assert sorted(set(x.values()))==sorted(F(r['threshold']) for r in checks)
        assert len(checks)==int(z['certificates'])
        for row in checks:
            q=tuple(F(v) for v in row['dual'].split('|'))
            assert len(q)==14 and q[-1]<=0 # Column of the nonnegative surplus variable.
            upper=sum(q[:13])+5*q[-1]
            impossible=row['certificate']=='infeasible'
            if impossible:
                assert upper<0
            else:
                assert upper==F(row['ceiling'])<=F(5,2)
            ratio=F(row['ratio_test'])
            assert ratio<=F(z['maximum'])
            u=int(row['threshold'])
            q1,q2,q3=q[:5],q[5:9]+(0,),q[9:13]+(0,)
            for k in entries:
                i1,i2,i3=(int(j)-1 for j in k)
                val=q1[i1]+q2[i2]+q3[i3]+2*(x[k]<=u)*q[13]
                assert val>=(0 if impossible else int(y[k]>ratio*u))
    ctr=data('results/counterexample')
    assert len(ctr)==5
    for r in ctr:
        points=r['points'].split('|')
        assert all(sum(int(x[j])==1 for x in points)*2==len(points) for j in range(3))
        cashflows=[]
        for i,j,k in points:
            t=F(46 if i=='1' else 54,100)
            a=F(sum(35 if c=='1' else 65 for c in (j,k)),100)
            cashflows.append((F('.8')*t+F('.08')*a,F('.42')*t+F('.11')*a))
        a,b=(sorted(z)[len(points)//2-1] for z in zip(*cashflows))
        assert b/a==F(r['nominal_ratio'])
        for field,power in [('growth_pct',33),('growth_b35_pct',37)]:
            close(growth((b/a)**20*F(40,33)**power),r[field])
    assert max(D(r['growth_b35_pct']) for r in ctr[:-1])<0<D(ctr[-1]['growth_b35_pct'])
    print('Three margins: 6 pairs of primal witnesses, 410 dual exclusions and the two-type reversal.')


def vertices(points):
    """Yield (asset numerator, doubled B surplus numerator, denominator).

    Coordinates a,b equal 2*hit count minus five. z is the integer asset score.
    Unit-sum simplex cut by a>=0,b>=0. Distinct (a,b) pairs suffice because
    replacing z at a fixed pair changes no other constraint.
    """
    for a,b,z in points:
        if a>0 and b>0:
            yield z,b,1
    for (a,b,z),(c,d,t) in combinations(points,2):
        if a*c<0 and b*abs(c)+d*abs(a)>=0:
            yield z*abs(c)+t*abs(a),b*abs(c)+d*abs(a),abs(a-c)
        if b*d<0 and a*abs(d)+c*abs(b)>=0:
            yield z*abs(d)+t*abs(b),0,abs(b-d)
    for (a,b,z),(c,d,t),(e,f,v) in combinations(points,3):
        i,j,k=c*f-d*e,e*b-f*a,a*d-b*c
        if i*j>0 and i*k>0:
            yield z*abs(i)+t*abs(j)+v*abs(k),0,abs(i+j+k)


def basket_case(m,basket,label,report):
    p=SOURCES[m]
    bt=tuple(F(v,20) for v in basket)
    pulse=F('0.4')
    xy=[cash(p,pulse,i,j,j) for i,j in product(I,repeat=2)]
    mat=[tuple(v[j]**20/p**(j*basket[i//5]) for i,v in enumerate(xy)) for j in (0,1)]
    order={o:tuple(i*5+int(c)-1 for i,c in enumerate(o)) for o in ORD}
    d={o:sum(bt[i]*(DIRE[j%5]+pulse*PEN[j%5]) for i,j in enumerate(cols))
       for o,cols in order.items()}
    # Direct equilibrium calculation for every permutation.
    den={o:tuple(1-sum(bt[i]*xy[k][t]/p**t for i,k in enumerate(cols))
                 for t in (0,1)) for o,cols in order.items()}
    lo,hi=min(d,key=d.get),max(d,key=d.get)
    def adjust(score):
        if d[lo]==d[hi]:
            return F(den[lo][0],den[lo][1])
        w=(score-d[lo])/(d[hi]-d[lo])
        a,b=(den[lo][t]*(1-w)+den[hi][t]*w for t in (0,1))
        return a/b
    for o in order:
        assert adjust(d[o])==F(*den[o])
    def realized(w,foreign=True):
        e={}
        for o,q in w.items():
            for j in order[o]:
                e[j]=e.get(j,0)+q
        a,b=(median(z,e) for z in mat)
        correction=1
        if foreign:
            correction=prod(sum(den[o][t]*v for o,v in w.items())**(1-2*t) for t in [0,1])
        return b/a*p**(-30)*correction**20
    frozen=[realized({o:F(1)},False) for o in ORD]
    pure=[realized({o:F(1)}) for o in ORD]
    levels=[[sorted(a[j] for j in order[o]) for o in ORD] for a in mat]
    D0=tuple(int(d[o]*20000) for o in ORD)
    assert all(F(v,20000)==d[o] for o,v in zip(ORD,D0))
    for lower in (False,True):
        record=next(r for r in report if int(r['markup'])==m and r['baskets']==label and
                    ((r['endpoint']=='lower')==lower))
        opt=min if lower else max
        left,right=(1,0) if lower else (0,1)
        towards_high=(adjust(d[hi])>=adjust(d[lo]))!=lower
        better=max if towards_high else min
        close(growth(opt(pure)),record['pure_foreign_pct'])
        close(growth(opt(frozen)),record['pure_total_pct'])
        # Enumerate all threshold pairs even if they cannot improve a known
        # solution. No feasibility appeal to the common-order theorem.
        leftsets=[(u,[sum(x<=u for x in a) for a in levels[left]]) for u in set(mat[left])]
        rightsets=[(v,[sum(x>=v for x in a) for a in levels[right]]) for v in set(mat[right])]
        pairs=[]
        for (u,aa),(v,bb) in product(leftsets,rightsets):
            if min(max(aa),max(bb))<3:
                continue
            table={}
            for a,b,v0 in zip(aa,bb,D0):
                key=2*a-5,2*b-5
                table[key]=better(v0,table.get(key,v0))
            candidates=tuple(vertices(tuple((*ab,value) for ab,value in table.items())))
            if not any(b>0 for a,b,w in candidates):
                continue
            score=better(F(a,w*20000) for a,b,w in candidates)
            possible=any(b>0 and a==score*20000*w for a,b,w in candidates)
            value=(u/v if lower else v/u)*p**(-30)*adjust(score)**20
            pairs.append((value,possible))
        bound=opt(v for v,_ in pairs)
        attainable=any(possible and v==bound for v,possible in pairs)
        assert attainable==bool(int(record['attained']))
        close(growth(bound),record['split_foreign_pct'])
        w=weights(record['weights'],1)
        a0,b0=[mat[j][int(record[k])-1] for j,k in enumerate(['old_cell','new_cell'])]
        assert b0/a0*p**(-30)*adjust(sum(d[o]*q for o,q in w.items()))**20==bound
        scores=sum(d[o]*q for o,q in w.items())
        assert scores*20000==F(record['asset_score'])
        for j in (0,1):
            side=(left,right)[j]
            target=(a0,b0)[side]
            count={o:sum((mat[side][k]>=target) if j else (mat[side][k]<=target)
                         for k in order[o]) for o in ORD}
            assert sum(count[o]*q for o,q in w.items())==F(record['AB'[j]])>=F(5,2)
            assert count[record['strict_pivot']]>=3
        if attainable:
            assert realized(w)==bound
        else:
            assert realized(w)!=bound
            for h in [F(1,10),F(1,10**12)]:
                seq={o:v*(1-h) for o,v in w.items()}
                r=record['strict_pivot']
                seq[r]=seq.get(r,0)+h
                v=realized(seq)
                assert opt(v,bound)==bound and v!=bound
            close(growth(bound),growth(v),'1e-9')


def baskets():
    report=data('results/baskets')
    assert len(report)==12
    for m,label in product(SOURCES,SHARES):
        basket_case(m,SHARES[label],label,report)
    print('Demand: 12 exact endpoints and attainment checks from one-, two- and three-point supports.')


def welfare():
    rows=data('results/welfare')
    summary=data('results/welfare_summary')
    profile=data('results/profile')
    assert (len(rows),len(summary),len(profile))==(360,12,10)
    t=F(11,16)
    scale=decimal(t)**D('-1.65')
    results={}
    for row in rows:
        o,theta=row['order'],F(row['theta'])
        assert o in ORD and theta in [0,F(1,2),1] and (o,theta) not in results
        x,y=zip(*(cash(t,F('.4')+F('.6')*theta,i,int(j)-1,int(j)-1) for i,j in enumerate(o)))
        x,y=tuple(map(decimal,x)),tuple(decimal(v)*scale for v in y)
        growth=[100*(b/a-1) for a,b in zip(x,y)]
        ranks=[100*(b/a-1) for a,b in zip(sorted(x),sorted(y))]
        cumulative=[100*(b/a-1) for a,b in zip(accumulate(sorted(x)),accumulate(sorted(y)))]
        for j,u in enumerate(cumulative,1):
            close(u,row['gl'+str(j)+'_pct'])
        assert int(row['post_dominates'])==(min(cumulative)>=0)
        assert int(row['pre_dominates'])==(max(cumulative)<=0)
        assert int(row['losses'])==sum(z<0 for z in growth)
        results[o,theta]={'rank':ranks,'individual':sorted(growth)}
        for stat,field in [('rank','median_pct'),('individual','individual_pct')]:
            close(results[o,theta][stat][2],row[field])
        for eta in (0,1,2,5):
            def equivalent(z):
                if eta==1:
                    return (sum(v.ln() for v in z)/5).exp()
                return (sum(v**(1-eta) for v in z)/5)**(D(1)/(1-eta))
            close(100*(equivalent(y)/equivalent(x)-1),row['eta'+str(eta)+'_pct'])
    for r in summary:
        s=[x for x in rows if x['theta']==r['theta']]
        h='eta'+r['eta']+'_pct'
        assert sum(D(v[h])<0 for v in s)==int(r['negative'])
        assert sum(D(v[h])*D(v['median_pct'])<0 for v in s)==int(r['sign_conflict_with_median'])
        for side,fn in (('min',min),('max',max)):
            assert fn(D(v[h]) for v in s)==D(r[side+'_pct'])
    for r in profile:
        vals={o:results[o,0][r['stat']][int(r['quintile'])-1] for o in ORD}
        for side,fn in (('min',min),('max',max)):
            close(fn(vals.values()),r[side+'_pct'])
            close(vals[r[side+'_order']],r[side+'_pct'])
        assert sum(v<0 for v in vals.values())==int(r['negative'])
    print('Welfare: 360 resource vectors, four curvatures each and all ten rank profiles.')


def compensation():
    table=data('results/transfers')
    assert len(table)==len({(r['markup'],r['baskets'],r['order']) for r in table})==720
    for r in table:
        p=SOURCES[int(r['markup'])]
        b=SHARES[r['baskets']]
        amounts=[cash(p,F('0.4'),i,int(c)-1,int(c)-1) for i,c in enumerate(r['order'])]
        x,y=zip(*amounts)
        d0=1-sum(i*j/20 for i,j in zip(b,x))
        d1=1-sum(i*j/20/p for i,j in zip(b,y))
        a=sum(y)
        # Exact enclosure of p^(1/20). Slacks are decreasing in the root.
        root=decimal(p)**D('.05')
        lo=F(int(root*D(10)**30),10**30)
        hi=lo+F(1,10**30)
        assert lo**20<=p<hi**20
        w=[1-sum(y)*i/20/p for i in b]
        assert min(w)>0
        def test(t):
            z=[v*t**j for v,j in zip(x,b)]
            return dict(total=a/sum(z),frozen=a*d0/d1/sum(z),
                        balanced=a*d0/sum(i*j for i,j in zip(z,w)))
        upper,lower=test(lo),test(hi)
        for method,k in lower.items():
            assert (k>hi**30)==(upper[method]>lo**30)
            assert (k>hi**30)==(D(r[method+'_slack_pct'])>0)
            close(100*(decimal(k/hi**30)-1),r[method+'_slack_pct'])
            close(decimal(k).ln()/decimal(p).ln(),r[method+'_epsilon'],'5.01e-13')
        # Construct the equal-excess allocation at the critical foreign order
        # and again at a strictly feasible order. Recompute sales and taxes.
        c=[decimal(i/d0)*root**j for i,j in zip(x,b)]
        for surplus in (D(0),D('0.125')):
            u=[v+surplus for v in c]
            exports=sum(v*decimal(j) for v,j in zip(u,w))/decimal(a)
            volume=exports+sum(v*j/20/decimal(p) for v,j in zip(u,b))
            subsidies=[z-volume*decimal(yy) for z,yy in zip(u,y)]
            close(sum(subsidies),0,'1e-58')
            if not surplus:
                close(-exports.ln()/decimal(p).ln(),r['balanced_epsilon'],'5.01e-13')
        if r['markup']=='125' and r['order']=='54321' and r['baskets']=='low_wage_high':
            assert D(r['frozen_epsilon'])<D('1.56')<D(r['balanced_epsilon'])
    print('Compensation: signs bracketed and balanced transfers reconstructed in 720 cases.')


def reach():
    # Second transcription of selected cells.
    src=data('evidence/area')
    assert len(src)==21
    unscaled={'4.0':(109,30,42,80,138,192,317),'4.1':(108,29,44,79,135,186,315),
              '5.1':(114,38,50,76,143,196,325)}
    for v in unscaled:
        assert [F(r['participation_pct'])*10 for r in src if r['version']==v]==list(unscaled[v])
    raw=data('evidence/countries')
    assert len(raw)==66 and all(len({r['HFCS_code'] for r in raw if r['version']==v})==22
                                for v in unscaled)
    assert [F(r['bottom_pct'])*10 for r in raw if r['version']=='5.1']==[
        62,29,98,30,41,4,39,28,5,8,43,2,3,61,4,46,27,13,7,10,7,104]
    out=data('results/geography')
    assert len(out)==528
    for r in out:
        z=next(k for k in raw if k['HFCS_code']==r['code'] and k['version']==r['version'])
        for field in ('bottom','all'):
            e=D(r['exposure_pct'])
            cap=D(z[field+'_pct'])+D(r['shift_se'])*D(z[field+'_se_pp'])
            close(D(r[field+'_lower_pp']),max(0,e-cap),'5.01e-9')
    def extreme(values,weights,e,delta,upper):
        # Fill the cheapest of two segments per bin first. Each household unit
        # costs either one uncovered claim or zero. Reverse for the upper end.
        remaining=e
        amount=0
        segments=[]
        for value,weight in zip(values,weights):
            l,u=max(0,e-delta)*weight,min(100,e+delta)*weight
            limit=weight*(100-value if upper else value)
            amount+=min(l,limit) if upper else max(0,l-limit)
            remaining-=l
            split=min(u,max(l,limit))
            segments.extend([(int(upper),split-l),(int(not upper),u-split)])
        for price,width in sorted(segments,reverse=upper):
            added=min(width,remaining)
            remaining-=added
            amount+=price*added
        assert remaining==0
        return amount
    table=data('results/exposure')
    assert len(table)==2728
    for r in table:
        source=r['source']
        if 'HFCS' in source:
            weights=[F(1,5)]*4+[F(1,10)]*2
            records=[z for z in src if z['version']==source[-3:]][1:]
            rates=[F(v['participation_pct'])+int(r['shift_se'])*F(v['se_pp']) for v in records]
        else:
            weights=[F('.5'),F('.3'),F('.2')]
            rates=list(map(F,('3.4','11.3','30.9') if source=='EFH2021' else ('2.9','12.2','27.2')))
        e,rad=F(r['exposure_pct']),F(r['radius_pp'])
        for side in ('upper','lower'):
            calc=extreme(rates,weights,e,rad,side=='upper')
            close(decimal(calc),r[side+'_pp'],'5.01e-9')
        if r['zero_radius_pp']:
            bound=F(r['zero_radius_pp'])
            assert extreme(rates,weights,e,bound+F(1,10**8),False)==0
            assert not bound or extreme(rates,weights,e,bound-F(1,10**8),False)>0
        else:
            assert extreme(rates,weights,e,100,False)>0
    for r in data('results/payments'):
        h=F(r['fraction_holders'])
        t=F(100*int(r['loss_kusd']),int(r['cap_pct']))
        m,mu=F('12.6'),F('81.5')
        if t<=m:
            assert h==1
        else:
            assert h<=F(1,2) and m/2+h*(t-m)<=mu
            assert h==F(1,2) or m/2+h*(t-m)==mu
        g=F(r['exposure_pct'])
        close(decimal(max(0,(g-34*h)*100/g)),r['uncovered_exposed_pct'],'5.01e-9')
    print('Reach: 528 country scenarios and 2,728 constrained bounds by independent segment filling.')


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    for task in (three_way,baskets,welfare,compensation,reach):
        task()


if __name__=='__main__':
    main()
