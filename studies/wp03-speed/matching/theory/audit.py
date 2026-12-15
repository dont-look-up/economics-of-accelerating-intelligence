"""Referee computations using exact rational discrete paths and analytic ODE segments."""
from fractions import Fraction as Q
from math import exp, log, sqrt


def discrete(n, law):
    # lifetime via an exact geometric closure when x reaches the bottom segment
    x = total = Q()
    for _ in range(n):
        x = law(x)+Q(1,n)
        total += x
    peak = x
    while x > Q(1,3):
        x = law(x)
        total += x
    rho = 3*law(Q(1,3))
    return total+x*rho/(1-rho),peak


def calendar(start,length,persistence):
    x = peak = total = Q()
    for t in range(1,62):
        x = persistence(t)*x+(Q(1,10*length) if start<=t<start+length else Q())
        total += x
        peak = max(peak,x)
    assert x==0
    return total,peak


def segment(x,a,t):
    # x'=a-x-x^2, fixed a for t, including possible gaps a=0
    r = (sqrt(1+4*a)-1)/2
    z = (x-r)/(x+r+1)
    w = z*exp(-(2*r+1)*t)
    return (r+(r+1)*w)/(1-w),r*t+log((1-w)/(1-z))


def continuous(seq):
    x = total = peak = 0.
    assert abs(sum(a*t for a,t in seq)-1)<1e-12
    for a,t in seq:
        x,cost = segment(x,a,t)
        peak = max(peak,x)
        total += cost
    return total+log(1+x),peak


def checks():
    # 3x-1 is not used. Upper branch slope 6/5 on the convex example.
    convex = lambda x:max(x/5,6*x/5-Q(1,3))
    concave = lambda x:min(4*x/5,x/5+Q(1,5))
    jump = lambda x: x/4 if x<1 else Q(3,4)
    for name,law,sign in [('convex',convex,1),('concave',concave,-1),('jump',jump,1)]:
        rows=[discrete(n,law) for n in range(1,91)]
        for n,(w,p) in enumerate(rows):
            assert all(sign*(w-v)>=0 and p>=q for v,q in rows[n+1:])
        print(name, '4005 pairs. W2,W3,P2,P3:', rows[1][0],rows[2][0],rows[1][1],rows[2][1])
    for j,wanted in [(26,Q(1,300)),(2,-Q(1,1200))]:
        pulse=lambda t: Q(int(t==j),2)
        diff=calendar(25,12,pulse)[0]-calendar(1,60,pulse)[0]
        print('calendar pulse',j,diff)
        assert diff==wanted
    regime=lambda t: Q(99,100) if 2<=t<=24 else Q()
    f,s=calendar(25,12,regime)[1],calendar(1,60,regime)[1]
    assert s>f
    print('calendar peak reversal: fast,slow',float(f),float(s))
    series={
        'slow variable':[(2,.25),(6,1/12)],
        'fast variable':[(6,1/12),(12,1/24)],
        'constant 6':[(6,1/6)],
        'constant 12':[(12,1/12)],
        'gapped 12':[(12,1/24),(0,2),(12,1/24)],
        'front spike':[(12,.01/12),(2,.99/2)],
    }
    out={label:continuous(s) for label,s in series.items()}
    for label,(w,p) in out.items():
        print(f'{label:14} W={w:.9f} P={p:.9f}')
    assert out['fast variable'][0]<out['slow variable'][0]
    assert out['fast variable'][1]>out['slow variable'][1]
    for label in ('gapped 12','front spike'):
        assert out[label][0]>out['constant 6'][0]
        assert out[label][1]<out['constant 6'][1]
    # constant-hazard peak for the same D,T under a nonuniform rate
    var = 2*(1-exp(-.25))*exp(-1/12)+6*(1-exp(-1/12))
    uni = 3*(1-exp(-1/3))
    print('linear hazard peak: variable,uniform',var,uni)
    assert var>uni

if __name__=='__main__':
    checks()
