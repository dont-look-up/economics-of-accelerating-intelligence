"""Alternative checks of every displayed quantitative output. No study imports."""
from pathlib import Path
from itertools import product
from fractions import Fraction as Q
from collections import Counter
from math import sqrt, erfc, isclose
import csv

root=Path(__file__).resolve().parents[1]


def read(name):
    with (root/(name+'.csv')).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def keyed(name,key='outcome'):
    rows=read(name)
    data={line[key]: line for line in rows}
    assert len(rows)==len(data)
    return data


def equal(r,values,tol=5.02e-10):
    for k,x in values.items():
        assert abs(float(r[k])-float(x))<tol,(k,r[k],x)


def finite_sum(count,mean):
    num=int(mean*100)
    assert Q(num,100)==mean
    return ((200*mean-1)*count+199)//200,((200*mean+1)*count)//200


def extreme_sum(hist,size,high):
    s=0
    for grade in (range(10,-1,-1) if high else range(11)):
        accepted=min(hist[grade],size)
        s+=grade*accepted
        size-=accepted
    assert size==0
    return s


def archive():
    outputs=keyed('results/catalogue')
    allgroups=read('results/archive_splits')
    assert len(allgroups)==68
    for item in read('evidence/ratings'):
        y=item['outcome']
        dest=outputs[y]
        hist=[int(item[str(i)]) for i in range(11)]
        missing=int(item['99'])
        score=sum(i*h for i,h in enumerate(hist))
        count=sum(hist)
        assert count+missing==1597
        pool=(score+99*missing)/1597
        sd=sqrt((sum(h*(i-pool)**2 for i,h in enumerate(hist))+missing*(99-pool)**2)/1596)
        assert abs(float(item['portal_mean'])-pool)<.005 and abs(float(item['portal_sd'])-sd)<.0005
        equal(dest,dict(ratings=count,numeric_count=1597,score_sum=score,no_score=missing,
                        rating_mean=score/count,all_codes_mean=pool,all_codes_sd=sd,
                        mean_0=score/1597,mean_10=(score+missing*10)/1597))
        a,b,_,_=mu[y]
        sp=[r for r in allgroups if r['outcome']==y]
        assert {int(x['missing_t']) for x in sp}==set(range(missing+1))
        lows=[];highs=[];dist=[];added=passed=0
        for group in sp:
            k=int(group['missing_t'])
            T,C=569-k,1028-missing+k
            lo,hi=[extreme_sum(hist,T,f) for f in [False,True]]
            assert hi+extreme_sum(hist,C,False)==score
            lows.append(lo/T-(score-lo)/C)
            highs.append(hi/T-(score-hi)/C)
            # Possible scores of an original arm in a hypothetical expansion.
            # Each total must admit a score in the archived share plus an
            # integer contribution between zero and ten per additional rating.
            treated=[finite_sum(T+t,a) for t in range(18)]
            controls=[finite_sum(C+c,b) for c in range(20)]
            possible=[]
            for t,(s,m) in enumerate(treated):
                for c,(v,w) in enumerate(controls):
                    v1,v2=max(lo,s-10*t),min(hi,m)
                    u1,u2=max(score-hi,v-10*c),min(score-lo,w)
                    possible.append(v1<=v2 and u1<=u2 and v1+u1<=score<=v2+u2)
            smallest,largest=map(sum,zip(treated[0],controls[0]))
            dist.append(min(abs(i-score) for i in range(smallest,largest+1)))
            passed+=possible[0];added+=sum(possible)
            equal(group,dict(n_t=T,n_c=C,sum_t_min=lo,sum_t_max=hi,
                             gap_min=lows[-1],gap_max=highs[-1],needed_min=smallest,needed_max=largest,
                             distance=dist[-1],compatible=possible[0],compatible_extensions=sum(possible)))
        equal(dest,dict(unlinked_gap_low=min(lows),unlinked_gap_high=max(highs),
                        closest_sum_gap=min(dist),compatible_splits=passed,compatible_additions=added))
    print('Archive: reconstructed 3 pooled histograms, 68 nonrating splits, 24,480 expansion cases.')


def completed():
    # Test equalities at the zero crossings rather than apply the inverse formula.
    for k,row in keyed('original/selection').items():
        a,b,u,v=mu[k]
        r,s=Q(586,1869),Q(1047,5161)
        def d(x,y,rt=r,sc=s):
            return float(rt*a-sc*b)+(1-rt)*float(x)-(1-sc)*float(y)
        z=lambda k: Q(row[k])
        equal(row,dict(difference=a-b,illustrative_se=sqrt(u*u/586+v*v/1047),
                       frame_low=d(0,10),frame_high=d(10,0),
                       lower_if_missing_within_quarter=d(a-Q(1,4),b+Q(1,4)),
                       lower_if_missing_within_third=d(a-Q(1,3),b+Q(1,3))),5.01e-9)
        assert abs(d(z('common_missing_mean_zero'),z('common_missing_mean_zero')))<1e-8
        common=z('common_positive_zero')
        assert abs(d(a+common,b+common))<1e-8
        assert (row['common_shift_feasible']=='True')==(a+common<=10 and b+common<=10)
        for key,bt,bc,tip in [('opposing_zero',r,s,0),('planned_frame_zero',Q(586,2000),Q(1047,5000),0),
                              ('zero_if_95pct_answer_item',r*Q(19,20),s*Q(19,20),0),
                              ('rounding_zero_low',r,s,.01),('rounding_zero_high',r,s,-.01)]:
            assert abs(d(a-z(key),b+z(key),bt,bc)-tip)<1e-8
    print('Completed frame: checked each of the three original tipping calculations.')


def envelope(pi,mean,sd):
    """Intersect the linearly interpolated hull with the second-moment cap."""
    lo=max(Q(0),mean-10*(1-pi))
    hi=min(10*pi,mean)
    assert lo<=hi and 0<pi<=1
    thresholds=[j*pi for j in range(11)]+[mean-j*(1-pi) for j in range(11)]
    knots=sorted(set(x for x in thresholds if lo<=x<=hi))
    assert knots[0]==lo and knots[-1]==hi
    def area(t,mass):
        if mass==0:
            assert t==0
            return 0
        i=t//mass
        return (mass-t+i*mass)*i*i+(t-i*mass)*(i+1)**2
    slack=[mean**2+sd**2-area(k,pi)-area(mean-k,1-pi) for k in knots]
    assert mean**2+sd**2<=10*mean
    good=[k for k,s in zip(knots,slack) if s>=0]
    for x,y,s,t in zip(knots,knots[1:],slack,slack[1:]):
        if s*t<0:
            good.append((y*s-x*t)/(s-t))
    return (lo/pi,hi/pi),(min(good)/pi,max(good)/pi)


def certificate(row,m,sd,pi,delta):
    mu0,s,x,p=[Q(row[k]) for k in ('mean','sd','subtotal','pi')]
    assert p==pi and abs(mu0-m)<=delta and abs(s-sd)<=delta
    def law(col):
        d={}
        if row[col]:
            for sub in row[col].split('|'):
                i,v=sub.split('=')
                assert int(i) in range(11) and int(i) not in d and Q(v)>0
                d[int(i)]=Q(v)
        return d
    a,b=law('always'),law('other')
    assert sum(a.values())==pi and sum(b.values())==1-pi
    assert sum(i*w for i,w in a.items())==x
    assert sum(i*w for d in (a,b) for i,w in d.items())==mu0
    assert sum(i*i*w for d in (a,b) for i,w in d.items())==mu0**2+s*s
    low=row['side']=='lower'
    if row['cut']=='support':
        assert x==(max(0,m-delta-10*(1-pi)) if low else min(m+delta,10*pi))
    else:
        # Verify the actual dual inequality on every grade, then bound it over
        # all moment pairs in the box by separate convexity in mean and SD.
        i,j=map(int,row['cut'].split(':'))
        assert (i<j)==low and i!=j
        for k in (i,j):
            for z in range(11):
                assert (z-k)*(z-k-1)>=0
        for mn,st in product((m-delta,m+delta),(sd-delta,sd+delta)):
            gap=mn*mn+st*st-((2*i+1)*x-i*(i+1)*p+(2*j+1)*(mn-x)-j*(j+1)*(1-p))
            assert gap<=0
    return x/pi


def selected():
    cert=read('results/certificates')
    cases=keyed('results/selection_bounds','case')
    assert len(cert)==288 and len(cases)==36
    expected=set(product(('intended','reached'),('1','19/20'),('0','1/50','1/20'),mu))
    for idx,line in cases.items():
        expected.remove(tuple(line[k] for k in ('frame','completion','control_only','outcome')))
        nt,nc=(1869,5161) if line['frame']=='reached' else (2000,5000)
        r,s=Q(586,nt)*Q(line['completion']),Q(1047,nc)*Q(line['completion'])
        f=Q(line['control_only'])
        p,q=(s-f)/r,(s-f)/s
        assert [Q(line[x]) for x in ('r','s','p1','p0')]==[r,s,p,q]
        a,b,u,v=mu[line['outcome']]
        lt,lc=envelope(p,a,u),envelope(q,b,v)
        for k,key in enumerate(('support','exact')):
            equal(line,{key+'_low':lt[k][0]-lc[k][1],key+'_high':lt[k][1]-lc[k][0]})
        for model,delta in [('exact',0),('rounded',Q(1,200))]:
            bound={}
            for record in cert:
                if record['case']==idx and record['model']==model:
                    t=record['arm']=='T'
                    bound[record['arm'],record['side']]=certificate(record,a if t else b,u if t else v,p if t else q,delta)
            equal(line,{model+'_low':bound['T','lower']-bound['C','upper'],
                        model+'_high':bound['T','upper']-bound['C','lower']})
    assert not expected
    r,s=Q(586,1869),Q(1047,5161)
    a,b,u,v=mu['politicians']
    img=read('figures/response')
    assert len(img)==151
    for n,pt in enumerate(img):
        prob=s-Q(n,1000)
        (x,y),(l,h)=envelope(prob/r,a,u)
        (z,t),(i,j)=envelope(prob/s,b,v)
        equal(pt,dict(points=Q(n,10),slo=x-t,shi=y-z,mlo=l-j,mhi=h-i))
    print('Selection: 36 rows, 288 exact primal and dual witnesses, 151 figure points.')


def sigma(g,p):
    if p<=0:return 0.
    low,high=0.,10.
    for _ in range(65):
        z=(low+high)/2
        if erfc(z/sqrt(2))>p:low=z
        else:high=z
    return float(g)/high


def study():
    old=keyed('original/covariance')
    compare=keyed('results/comparisons')
    assert len(compare)==8
    half=Q(1,2000)
    for r in read('evidence/work'):
        assert int(r['n'])==726
        y=r['outcome']
        result=compare[y]
        g=Q(r['work'])-Q(r['cash'])
        a,b,p=map(Q,(r['se_work'],r['se_cash'],r['equality_p']))
        assert result['q']==r['sharpened_q'] and Q(result['p'])==p
        equal(result,dict(difference=g,se_min=b-a,se_max=b+a))
        if y in old:
            equal(old[y],dict(difference=g,round_low=g-2*half,round_high=g+2*half,
                              se_min=b-a,se_max=b+a,rho_cut=result['rho_needed'],
                              worst_normal_low=g-Q('1.96')*(b+a),worst_normal_high=g+Q('1.96')*(b+a)),5.6e-9)
        rho=float(result['rho_needed'])
        assert abs(float(g)**2-1.96**2*float(a*a+b*b-2*rho*a*b))<1e-10
        for name,eps in [('p_only',0),('round',half)]:
            # For these data the response surface is coordinate monotone
            # on each rectangle at the two extreme values of the target SE.
            # The sign of d rho / d a is the sign of a^2 - b^2 + h^2.
            vals=[]
            for sem in (sigma(g-2*eps,p-half),sigma(g+2*eps,p+half)):
                for x,z in [(a,b),(b,a)]:
                    left=(x-eps)**2-(z+eps)**2+sem**2
                    right=(x+eps)**2-(z-eps)**2+sem**2
                    assert left*right>0
                vals.extend(1+float(((x-z)**2-sem**2)/(2*x*z))
                            for x,z in product((a-eps,a+eps),(b-eps,b+eps)))
            equal(result,{name+'_lower':max(-1,min(vals)),name+'_upper':min(1,max(vals))})
    print('Paid work: 8 comparisons, two rounding conventions and original 4 checks.')


def companion():
    inrow,=read('evidence/companion')
    r,=read('results/companion')
    assert int(inrow['cases'])==9*(40+3*80)==2520 and int(inrow['index_n'])==2429
    w,c,u=[Q(inrow[k]) for k in ('work','cash','unpaid')]
    half=Q(1,2000)
    ratios=[(x/y,x/(y+z)) for x,y,z in product((w-half,w+half),(c-half,c+half),(u-half,u+half))]
    lo,hi=[tuple(f(l) for l in zip(*ratios)) for f in [min,max]]
    assert hi[1]<2
    equal(r,dict(work_cash=w-c,work_unpaid=w-u,work_sum=w-c-u,
                 work_cash_ratio=w/c,work_unpaid_ratio=w/u,work_sum_ratio=w/(c+u),
                 work_cash_ratio_lo=lo[0],work_cash_ratio_hi=hi[0],work_sum_ratio_lo=lo[1],work_sum_ratio_hi=hi[1]))
    x,y,z=[float(r['rho_'+k]) for k in ('wc','wu','cu')]
    assert 0<x<1 and 0<y<1 and 0<z<1
    a,b,d=[float(inrow[k+'_se']) for k in ('work','cash','unpaid')]
    # Factor the displayed correlation matrix. Each contrast variance is
    # the squared norm of its sum of signed rows, scaled by the marginal SEs.
    v=sqrt(1-x*x)
    h=(z-x*y)/v
    t=sqrt(1-y*y-h*h)
    equal(r,dict(determinant=(v*t)**2),2e-9)
    for key,bc,bu in [('work_cash',-b,0),('work_unpaid',0,-d),('work_sum',-b,-d)]:
        sd=sqrt((a+bc*x+bu*y)**2+(bc*v+bu*h)**2+(bu*t)**2)
        equal(r,{key+'_se':sd},6e-10)
        assert abs(erfc(float(r[key])/(sqrt(2)*sd))-float(inrow['p_'+key]))<1e-8
    print('Further trial: eight ratio corners and correlation matrix factorisation checked.')


def signs():
    cases=keyed('results/selection_bounds','case')
    checks=set(product(cases,('central','adverse')))
    def summary(z):
        if not z: return (0,0,0)
        cells=[tuple(map(Q,it.split('='))) for it in z.split('|')]
        assert all(score in range(11) and wt>0 for score,wt in cells)
        return tuple(sum(score**r*wt for score,wt in cells) for r in range(3))
    for row in read('results/sign'):
        k,mode=row['case'],row['means']
        checks.remove((k,mode))
        case=cases[k]
        assert case['outcome']==row['outcome']
        m,n,u,v=mu[case['outcome']]
        e=0 if mode=='central' else Q(1,200)
        p,q=Q(case['p1']),Q(case['p0'])
        y=Q(row['mean_always'])
        limit=Q(row['threshold'])
        assert limit>0 and y+(1-p)*limit==m-e and y-(1-q)*limit==n+e
        for arm,mn,sd,share,gap in [('t',m-e,u,p,limit),('c',n+e,v,q,-limit)]:
            a,x,h=summary(row[arm+'_always_law'])
            b,z,w=summary(row[arm+'_extra_law'])
            assert a==share and b==1-share and x==a*y and x+z==mn and w+h==sd**2+mn**2
            if b:
                assert Q(row[arm+'_only'])==z/b==y+gap
            else:
                assert row[arm+'_only']==''
            (l,h)=envelope(a,mn,sd)[1]
            assert l<=y<=h
    assert not checks
    print('Sign: checked 72 common means, switching gaps and their two-arm witnesses.')


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions must be enabled')
    mu={r['measure']:tuple(Q(r[k]) for k in ('estimate_a','estimate_b','sd_or_se_a','sd_or_se_b'))
        for r in read('original/inputs') if r['source']=='FI5'}
    archive()
    completed()
    selected()
    study()
    companion()
    signs()
