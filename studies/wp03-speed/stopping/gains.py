"""Sharp sensitivity of adoption benefits to their timing along a fixed path."""
import argparse
from math import exp, expm1, log, log1p
from pathlib import Path
from tempfile import TemporaryDirectory
from compare import read, write, close, BETA, SAVED

SLOW=.30
FAST=1.
SF=BETA/FAST
SS=BETA/SLOW
A=.60
POWERS=(.25,.5,1.,1.25,1.5,2.,4.,10.)
BANDS=(0.,.01,.05,.10,.25,.5,1.)


def integral(f,a,b,tol=3e-11):
    """Adaptive Simpson including the usual one-step Richardson correction."""
    if a==b:
        return 0.
    if b<a:
        return -integral(f,b,a,tol)
    def step(x,y,p,q,r,eps,depth):
        m=(x+y)/2
        l=f((x+m)/2)
        u=f((m+y)/2)
        old=(y-x)*(p+4*q+r)/6
        new=(y-x)*(p+4*l+2*q+4*u+r)/12
        if abs(new-old)<=15*eps:
            return new+(new-old)/15
        if depth==0:
            raise ArithmeticError('quadrature depth exceeded')
        return (step(x,m,p,l,q,eps/2,depth-1)+step(m,y,q,u,r,eps/2,depth-1))
    return step(a,b,f(a),f((a+b)/2),f(b),tol,28)


def cut(f,a,b,eps=1e-12):
    """One crossing from negative to positive, including boundary extrema."""
    if f(a)>=0:
        return a
    if f(b)<=0:
        return b
    while b-a>eps:
        m=(a+b)/2
        if f(m)>0:
            b=m
        else:
            a=m
    return (a+b)/2


class Gain:
    def __init__(self,delay):
        self.delay=delay
        self.z=exp(-BETA*delay)
        self.tstar=(log(SS/SF)+BETA*delay)/(SS-SF)
        r=exp(-self.tstar)
        self.q=(1-r)/(1+9*r)

    def kernel_time(self,t):
        return (self.z*exp(-SF*t)-exp(-SS*t))/(A*BETA)

    def h(self,u):
        """Continuous extension at endpoints. Endpoint atoms are limits."""
        if u==1:
            return 0.
        assert 0<=u<1
        return self.kernel_time(log1p(9*u)-log1p(-u))

    def area(self,a=0.,b=1.,p=1.):
        """Integral of h against d(u**p) on [a,b]. x=-log(1-u)=y^4."""
        assert 0<=a<=b<=1 and p>=.25
        if a==b:
            return 0.
        def y(u):
            return 4. if u==1 else (-log1p(-u))**.25
        def term(t):
            if t==0:
                return self.h(0.) if p==.25 else 0.
            x=t**4
            u=-expm1(-x)
            return self.kernel_time(x+log1p(9*u))*4*p*t**3*exp(-x)*u**(p-1)
        return integral(term,y(a),y(b))

    def level(self,p):
        """Check by integrating the benefit level in time on a separate grid."""
        def B(k):
            # Simpson on y=(kt)^(1/4) to kt=81. Tail uses full adoption.
            n=3072
            def term(y):
                t=y**4
                u=-expm1(-t)/(1+9*exp(-t))
                return u**p*4*y**3*exp(-BETA*t/k)/(A*k)
            val=(term(0)+term(3)+sum((2+2*(i%2))*term(3*i/n) for i in range(1,n)))/n
            return val+exp(-BETA*81/k)/(A*BETA)
        return self.z*B(FAST)-B(SLOW)

    def band(self,e):
        """Transport a uniform quantile by <=e in rank, avoiding endpoint jumps in limits."""
        assert 0<=e<=1
        q=self.q
        left,right=max(q-e,0.),min(q+e,1.)
        high=(self.area(min(e,q),q)+(right-left)*self.h(q)+self.area(q,max(q,1-e)))
        a=cut(lambda x:self.h(max(0.,x-e))-self.h(min(1.,x+e)),left,right)
        low=(self.h(0)*min(e,a)+self.area(0.,max(0.,a-e))+self.area(min(1.,a+e),1.))
        return low,high,a


def source():
    rows=read(SAVED/'clocks.csv')
    chosen=[r for r in rows if r['rule']=='refit' and r['n']=='40' and float(r['load'])==1 and
            float(r['slow'])==SLOW and float(r['fast'])==FAST and float(r['xi'])==.58]
    assert len(chosen)==5
    return chosen


def compute(folder):
    choices=[]
    powers=[]
    bands=[]
    for row in source():
        d,c=float(row['delay']),float(row['dC'])
        label=row['clock']
        assert c>0
        K=Gain(d)
        linear=K.area()
        assert abs(linear-float(row['dB']))<1e-7
        maxK=K.kernel_time(K.tstar)
        assert abs(maxK-K.h(K.q))<1e-7
        prior=None
        for e in BANDS:
            lo,hi,a=K.band(e)
            if prior:
                assert prior[0]>=lo-1e-8 and prior[1]<=hi+1e-8
            prior=(lo,hi)
            assert K.h(0.)-1e-8<=lo<=linear+1e-8 and linear-1e-8<=hi<=maxK+1e-8
            if e==0:
                assert abs(hi-linear)+abs(lo-linear)<1e-7
            if e==1:
                assert abs(hi-maxK)+abs(lo-K.h(0.))<1e-7
            bands.append(dict(clock=label,epsilon=e,lower=lo,upper=hi,lower_cutoff=a,
                              sup_net0=-c,sup_net5=.05*hi-c,sup_net10=.1*hi-c))
        for p in POWERS:
            delta=K.area(p=p)
            cross=K.level(p)
            assert abs(delta-cross)<1e-6,(label,p,delta,cross)
            powers.append(dict(clock=label,p=p,delta=delta,by_level=cross,
                               gain_inf=c/delta if delta>1e-10 else '',
                               net5=.05*delta-c,net10=.1*delta-c))
        for g in (0.,.05,.10):
            if g*maxK<=c:
                status='impossible'
                e=''
            elif g*linear>c:
                status='linear_wins'
                e=0.
            else:
                status='infimum'
                e=cut(lambda x:g*K.band(x)[1]-c,0.,1.,1e-9)
                assert abs(g*K.band(e)[1]-c)<1e-6
            choices.append(dict(clock=label,delay=d,delta_cost=c,delta_linear=linear,
                                q=K.q,lower=K.h(0.),upper=maxK,gain_inf=c/maxK,
                                g=g,classification=status,eps_inf=e))
        if label=='mean':
            assert K.area(p=1)<0<K.area(p=4)
            root=cut(lambda x:K.area(p=x),1,4,1e-10)
            assert abs(K.level(root))<1e-6
            write(folder/'shape_root.csv',[dict(clock=label,p=root,delta=K.area(p=root),
                                                 by_level=K.level(root))])
    write(folder/'gain_shapes.csv',choices)
    write(folder/'gain_bands.csv',bands)
    write(folder/'gain_powers.csv',powers)
    print('Five clocks, 35 envelopes and 40 power cases. Largest quadrature discrepancy',
          max(abs(x['delta']-x['by_level']) for x in powers))


def verify(folder):
    for name in ('shape_root','gain_shapes','gain_bands','gain_powers'):
        a,b=[read(d/(name+'.csv')) for d in (SAVED,folder)]
        assert len(a)==len(b) and a[0].keys()==b[0].keys()
        for x,y in zip(a,b):
            assert all(close(v,y[k]) for k,v in x.items()),(name,x,y)


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--write',action='store_true')
    if args.parse_args().write:
        compute(SAVED)
    else:
        with TemporaryDirectory() as td:
            compute(Path(td))
            verify(Path(td))
