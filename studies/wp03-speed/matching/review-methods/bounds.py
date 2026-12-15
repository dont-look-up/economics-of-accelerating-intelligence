"""Exact rational checks on tail constants and the hard-limit error.

Column endpoints in rate.csv are rounded outwards on output. Read hard-limit.md
for the finite inequalities and why their limits identify the first correction.
"""
from fractions import Fraction as Q
from math import factorial

B, D, H = Q(6,100), Q(1,10), Q(1,4)
TF, TS = 12, 60
DIGITS = 18


def bound(x, upper, digits=DIGITS):
    power = 10**digits
    return Q(-((-x*power)//1) if upper else (x*power)//1,power)


def printed(x, upper):
    n = int(bound(x,upper)*10**DIGITS)
    return ("-" if n<0 else "")+str(abs(n)//10**DIGITS)+"."+str(abs(n)%10**DIGITS).zfill(DIGITS)


def interval(lo, hi):
    assert lo <= hi
    return printed(lo,False), printed(hi,True)


def log2():
    # 2 atanh(1/3), geometric majorant for k >= 20.
    ll = sum(Q(2, (2*k+1)*3**(2*k+1)) for k in range(20))
    return ll, ll+Q(2,41*3**41)/Q(8,9)


def integral():
    # int_0^1 (-ln x)/(1+x) dx. Expand in powers of (1-x)/2.
    total, harmonic = Q(0), Q(0)
    for n in range(1,85):
        harmonic += Q(1,n)
        total += harmonic/(n*2**n)
    return total,total+Q(1,2**84)


def flow(q):
    xl,xu = (x/q for x in log2())
    def exp1(x):
        return sum(x**k/factorial(k) for k in range(1,19))
    top = xu**19/factorial(19)/(1-xu/20)
    return bound(H*B*exp1(xl),False,23),bound(H*B*(exp1(xu)+top),True,23)


def scaled_E(q,T,cmax):
    """Interval for q [W_T - F(D) + DT/2] in months per baseline person."""
    lo,hi = Q(0),q*D*T
    flag = 'universal'
    d = D/T
    if d > cmax and q>1:
        a,b = log2()
        il,iu = integral()
        lower_end = D-T*cmax
        assert lower_end>0 and 1-b/(2*q)>0
        z = bound((1+bound(lower_end,False,6)/B)**(-q), True,25)
        # z majorizes exp(-a_end) using a rounded-down stock at the endpoint.
        qL_min = B*max(il-z,0)/(a*d)
        qL_max = B*(iu+Q(1,q-1))/(a*(d-cmax)*(1-b/(2*q)))
        hi = min(hi,D*qL_max)
        flag = 'drift'
        if 2*z < 1:
            lo = max(lo,lower_end*qL_min-q*D*T*(2*z)/(1-2*z))
            flag = 'drift_and_endpoint'
    assert 0<=lo<=hi
    return lo,hi,flag


def rate():
    rows = [('q','cert_fast','cert_slow','c_lo','c_hi','qEf_lo','qEf_hi','qEs_lo','qEs_hi',
             'q_limit_minus_gap_lo','q_limit_minus_gap_hi','F_minus_leading_upper')]
    for q in (1<<i for i in range(13)):
        lo,hi = flow(q)
        assert 0<lo<=hi
        a,b,f = scaled_E(q,TF,hi)
        c,d,s = scaled_E(q,TS,hi)
        common_extra = ''
        if q>2:
            top = ((Q(9,7)-Q(1,2))*(4*B/q)**2+Q(18,7)*B**2/((q-1)*(q-2)))/lo
            common_extra = printed(top,True)
        rows.append((q,f,s,*interval(lo,hi),*interval(a,b),*interval(c,d),*interval(c-b,d-a),common_extra))
    return rows


def correction():
    a,b = log2()
    il,iu = integral()
    return [('quantity','lo','hi'),
            ('log2',*interval(a,b)),('pi^2/12',*interval(il,iu)),
            ('limit_of_q_times_fast_error',*interval(B*TF*il/b,B*TF*iu/a)),
            ('limit_of_q_times_slow_error',*interval(B*TS*il/b,B*TS*iu/a)),
            ('limit_of_q_times_shortfall',*interval(B*(TS-TF)*il/b,B*(TS-TF)*iu/a))]


def tail():
    """Sufficient strict inequalities in the stopping argument. No floating point."""
    out = [('test','left','right')]
    def check(name,l,r):
        assert l<r,name
        out.append((name,str(l),str(r)))
    delta,eta = Q(1,10**6),Q(1,10**7)
    x = eta/256
    check('S and V near baseline at positive lag',4*eta+Q(8,5)*x,delta)
    check('S and V near baseline at zero lag',eta+6*x+2*eta**2,delta)
    check('mean Hessian with Taylor factor',65*(1+delta)/(4*(1-delta)**2),200)
    check('root curvature denominator before 3/2 power',4,(1-delta)**2+8*(1-delta))
    check('root slope',Q(1,3)+delta,1)
    check('perturbation cost in first equation',4*Q(8,5)+Q(6,5),8)
    check('perturbation cost in second equation',Q(8,5)+4,6)
    check('hazard floor',Q(9,10),(1-delta)/(1+delta))
    check('quadratic drift loss',402*4*eta,Q(1,100))
    check('conversion to E',Q(2,5)*Q(9,8),Q(49,100))
    check('Dini at E zero squared',16**2+36*16,29**2)
    check('aggregate N at positive lag',22*4,Q(6,10)*256)
    check('zero-lag u term',2002*eta,Q(1,10))
    check('zero-lag X term',22+43200*x,24)
    check('aggregate N at zero lag',24,Q(6,10)*256)
    check('improved minimum area bound on code support',Q(9,4)*(1-log2()[0]),1)
    return out


def run():
    return {"rate":rate(),"limits":correction(),"tail":tail()}


if __name__ == "__main__":
    for name,values in run().items():
        print(name, len(values)-1, 'rows')
        print(values[-1])
