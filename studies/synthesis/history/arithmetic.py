"""Traceable checks on the printed values in the historical papers."""
from fractions import Fraction as Q
from math import sin,cos,atan,pi,sqrt
from itertools import product
from durations import number,emit
from geography import read

def seasons(data,dest):
    out=[]
    for x in read(data/'parishes.csv'):
        w,s,g=(Q(x[k]) for k in ('winter','summer','gap'))
        m,n,p=(int(x[k]) for k in ('winter_n','summer_n','paired_n'))
        d=w-s-g
        f=Q(1,2000)
        v=m*w-n*s-p*g
        pad=(m+n+p)*f
        assert m>p and n>p and v>pad
        assert (v-pad)/(m-p)<=1
        out.append(dict(source=x['source'],naive_pp=number((w-s)*100),paired_pp=number(g*100),
                  discrepancy_pp=number(100*d),min_pp=number(100*(d-3*f)),max_pp=number(100*(d+3*f)),
                  winter_only=m-p,summer_only=n-p,net_sum=number(v),min_sum=number(v-pad),max_sum=number(v+pad),
                  min_winter_only_pct=number(100*(v-pad)/(m-p))))
        if x['source']=='A2':
            group_hi=max(Q('0.076'),Q('0.055'))+f
            max_w=(p*group_hi+(m-p))/m
            assert max_w<w-f
            emit(dest,'group_check',[dict(source='A2',subset=p,all_winter=m,
                   greatest_subset_pct=number(group_hi*100),max_winter_pct=number(max_w*100),
                   min_reported_pct=number((w-f)*100),gap_pp=number((w-f-max_w)*100))])
    emit(dest,'seasonal',out)

def shares(data,dest):
    x=[(int(r['year']),Q(r['percent_hours'])) for r in read(data/'occupations.csv')]
    out=[]
    for i,((t,a),(u,b)) in enumerate(zip(x,x[1:])):
        g=(b-a)/(u-t)
        change=margin=net=None
        if i:
            k,h=x[i-1]
            f=(a-h)/(t-k)
            change=g-f
            margin=change/(2*Q(1,u-t)+2*Q(1,t-k))
            net=margin-Q(1,20)
        out.append(dict(start=t,end=u,rate_pp=number(g),low=number(g-Q(1,10*(u-t))),
                  high=number(g+Q(1,10*(u-t))),acceleration=number(change),break_even_pp=number(margin),
                  additional_pp=number(net)))
    emit(dest,'occupation_rates',out)

def tail(t,df):
    """Two-sided Student tail at t by trigonometric integration. Odd degrees of freedom."""
    assert df>0 and df%2==1 and t>=0
    def integrate(a):
        z=a
        for n in range(2,df,2):
            z=(sin(a)*cos(a)**(n-1)+(n-1)*z)/n
        return z
    return 1-integrate(atan(t/sqrt(df)))/integrate(pi/2)
def critical(df):
    a,b=0,20
    for _ in range(70):
        m=(a+b)/2
        if tail(m,df)>.05: a=m
        else: b=m
    return (a+b)/2

def envelope(src,b,s,c,t,sign):
    d=b+sign*c
    def row(b,s,c,t):
        v=((b+sign*c)/1.96)**2
        # At all present values this is larger than the gap between squared errors.
        # Thus the correlation threshold has no interior stationary point on the rounding box.
        assert v>abs(s*s-t*t)
        return (v-s*s-t*t)/(2*sign*s*t)
    cases=list(product(*[(x-.0005,x+.0005) for x in (b,s,c,t)]))
    critical_values=[row(*x) for x in cases]
    spread=[u+sign*w+j*1.96*(v+z) for u,v,w,z in cases for j in (-1,1)]
    return dict(source=src,estimate=number(d),se_min=number(abs(s-t)),se_max=number(s+t),
          low=number(d-1.96*(s+t)),high=number(d+1.96*(s+t)),rho_boundary=number(row(b,s,c,t)),
          round_low=number(min(spread)),round_high=number(max(spread)),
          rho_min=number(min(critical_values)),rho_max=number(max(critical_values)))

def wald(data,dest):
    out=[]; diagnostic=[]
    for x in read(data/'employment_test.csv'):
        b,s,c,t,F,p=(float(x[k]) for k in ('b','tau_b','c','tau_c','F','p'))
        df=int(x['df'])
        if x['column']=='3': diagnostic.append(envelope('A8',b,s,c,t,1))
        d=b+c
        se=abs(d)/sqrt(F)
        se_min=(abs(d)-.001)/sqrt(F+.005)
        se_max=(abs(d)+.001)/sqrt(F-.005)
        def implied(v,a,z):
            return (v*v-a*a-z*z)/(2*a*z)
        assert min(v*v-abs(a*a-z*z) for v,a,z in product([se_min,se_max],[s-.0005,s+.0005],[t-.0005,t+.0005]))>0
        lo=implied(se_min,s+.0005,t+.0005)
        hi=implied(se_max,s-.0005,t-.0005)
        assert -1<=lo<=hi<=1
        value=tail(sqrt(F),df)
        fits=tail(sqrt(F+.005),df)<=p+.005 and tail(sqrt(F-.005),df)>=p-.005
        margin=critical(df)*se
        out.append(dict(column=x['column'],sum=number(d),se=number(se),se_lo=number(se_min),se_hi=number(se_max),
             rho=number(implied(se,s,t)),rho_lo=number(lo),rho_hi=number(hi),computed_p=number(value),
             p_lo=number(tail(sqrt(F+.005),df)),p_hi=number(tail(sqrt(F-.005),df)),
             printed_p=x['p'],fits_rounding=int(fits),t_low=number(d-margin),t_high=number(d+margin)))
    emit(dest,'implied',out)
    x,y=read(data/'india.csv')
    diagnostic.append(envelope('A11',float(x['estimate']),float(x['se']),float(y['estimate']),float(y['se']),-1))
    emit(dest,'covariance',diagnostic)
    # Conditional counterfactual witnesses, per thousand women. State order U, O, B.
    def count(v):
        n=Q(v)*1000
        assert n.denominator==1
        return int(n)
    a,b=count(x['control']),count(y['control'])
    c,d=a+count(x['estimate']),b+count(y['estimate'])
    m=(1000-b,b-a,a)
    n=(1000-d,d-c,c)
    unrestricted=((744,0,46),(22,184,0),(0,0,4))
    no_exit=((766,0,24),(0,184,22),(0,0,4))
    most=((766,24,0),(0,156,50),(0,4,0))
    both=((766,24,0),(0,160,46),(0,0,4))
    flows=[]
    for restriction,pair,lo,hi in [('free',(unrestricted,most),0,min(m[1],n[2])),
                   ('paid',(no_exit,most),max(0,c-a-(d-b)),min(m[1],n[2])),
                   ('paid_and_BPO',(no_exit,both),max(0,c-a-(d-b)),min(m[1],c-a))]:
        for what,z,goal in zip(('min','max'),pair,(lo,hi)):
            assert tuple(map(sum,z))==m and tuple(map(sum,zip(*z)))==n
            assert all(v>=0 for row in z for v in row)
            assert z[1][2]==goal
            if restriction!='free': assert z[1][0]+z[2][0]==0
            if restriction=='paid_and_BPO': assert z[2][1]==0
            flows.append(dict(restriction=restriction,endpoint=what,other_to_BPO=goal,
                       **{u+v:z[i][j] for i,u in enumerate('UOB') for j,v in enumerate('UOB')}))
    assert count(x['estimate'])-count(y['estimate'])-1==21
    emit(dest,'flows',flows)

def run(data,dest):
    seasons(data,dest)
    shares(data,dest)
    wald(data,dest)
