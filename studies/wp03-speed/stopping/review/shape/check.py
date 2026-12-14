"""WP03-R2. No input files or dependencies other than Python standard library."""
from math import exp,expm1,log,log1p,lgamma,fsum
a,b=.04,.04/.30
scale=.04*.60
def area(v,r):
    # integral of (w/(10-9w))**r, w in [0,v]
    term=v**(1+r)*10**(-r)
    val=[]
    for j in range(330):
        val.append(term/(1+j+r))
        term*=.90*v*(j+r)/(j+1)
    return fsum(val)
def moment(r,p):
    # distribution of remaining share ~ Beta(p,1)
    term=exp(lgamma(p+1)+lgamma(r+1)-lgamma(r+1+p)-r*log(10))
    val=[]
    for j in range(330):
        val.append(term)
        term*=.90*(j+r)*(1+j+r)/((1+j)*(1+j+r+p))
    return fsum(val)
def direct(r,p,n=2000):
    # independent integration over normalized time x=y^4
    h=100**.25/n
    def integrand(i):
        y=i*h
        x=y**4
        u=-expm1(-x)/(1+9*exp(-x))
        return 4*y**3*r*exp(-r*x)*(u**p-1)
    return 1+fsum(integrand(i)*(1 if i in (0,n) else 4 if i%2 else 2) for i in range(n+1))*h/3
def root(fn,l,h):
    assert fn(l)<=1e-10 and fn(h)>=-1e-10
    for _ in range(75):
        c=(l+h)/2
        if fn(c)>0:h=c
        else:l=c
    return (l+h)/2
def shape(z):
    x=log(b/a/z)/(b-a)
    c=-expm1(-x)/(1+9*exp(-x))
    def k(q):
        t=(1-q)/(1+9*q)
        return (z*t**a-t**b)/scale
    def tail(q):return (z*area(1-q,a)-area(1-q,b))/scale
    def average(q):return (tail(0)-tail(q))/q if q else k(0)
    def upper(e):
        # project peak onto feasible quantile-interval
        L=max(0,c-e)
        R=min(1,c+e)
        return tail(e)-tail(L+e)+(R-L)*k(c)+tail(R-e)-tail(1-e)
    def split(e):
        # minimum of two endpoints, sorted by which is smaller
        if not e:return c
        q=1 if k(1-e)<0 else root(lambda u:k(max(0,u-e))-k(min(1,u+e)),max(c-e,0),min(c+e,1))
        return q
    def lower(e):
        q=split(e)
        return min(q,e)*k(0)+tail(0)-tail(max(0,q-e))+tail(min(1,q+e))
    def crosscheck(e):
        q=split(e)
        def integrate(G,limit):
            def flow(x):
                u=-expm1(-x)/(1+9*exp(-x))
                return (z*a*exp(-a*x)-b*exp(-b*x))*G(u)/scale
            # One-sided limits at jumps via interior samples (Richardson midpoint).
            cuts=[0]+sorted(set(log1p(9*u)-log1p(-u) for u in [c,e,1-e,q-e,q+e] if 0<u<1))+[100]
            def mid(start,finish,n):
                h=(finish-start)/n
                return h*fsum(flow(start+h*(i+.5)) for i in range(n))
            value=limit*(z*exp(-100*a)-exp(-100*b))/scale
            for l,r in zip(cuts,cuts[1:]):
                n=24+int((r-l)*30)
                value+=(4*mid(l,r,2*n)-mid(l,r,n))/3
            return value
        U=integrate(lambda u:max(0,u-e) if u<c else min(1,u+e),1)
        L=integrate(lambda u:min(u+e,q)+max(0,u-e-q),max(q,1-e))
        return max(abs(upper(e)-U),abs(lower(e)-L))
    return k,tail,average,upper,lower,c,crosscheck
def probability(z,p):return (z*moment(a,p)-moment(b,p))/scale
if __name__=='__main__':
    half=log(9)*(1/.3-1)
    mean=log(10)/.9*(1/.3-1)
    z0=area(1,b)/area(1,a)
    for label,d in [('same',0),('half',half),('switch',-log(z0)/a),('mean',mean),('nine',half*2)]:
        z=exp(-a*d)
        k,t,avg,U,L,c,crosscheck=shape(z)

        if t(0)>1e-10:
            def at(x):
                v=10*exp(-x)/(1+9*exp(-x))
                return (t(0)-(z*area(v,a)-area(v,b))/scale)/(1-v)
            xc=root(lambda x:at(x)-(z*exp(-a*x)-exp(-b*x))/scale,log(b/a/z)/(b-a),300)
            print('concave interior gap from one %.10g maximum %.13f'%(10*exp(-xc)/(1+9*exp(-xc)),at(xc)))
        print(label,'linear %.11f c %.12f min %.10f max %.10f'%(t(0),c,k(0),k(c)))
        assert abs(U(1)-k(c))<1e-9 and abs(L(1)-k(0))<1e-9
        assert abs(U(0)-t(0))<1e-9 and abs(L(0)-t(0))<1e-9
        lo,hi=t(0),t(0)
        for e in [0,.01,.05,.1,.25,.5,1.]:
            error=crosscheck(e)
            print('band',e,'%.10f %.10f direct error %.4g'%(L(e),U(e),error))
            assert error<1e-6
            assert L(e)<lo+1e-9 and U(e)>hi-1e-9
            lo,hi=L(e),U(e)
        if label=='mean':
            p0=root(lambda p:probability(z,p),1,4)
            print('power root %.12f'%p0)
            for p in [.25,.5,1,1.25,1.5,2,4,10,p0]:
                v=probability(z,p)
                alt=(z*direct(a,p)-direct(b,p))/scale
                print('power',p,'%.11f'%v,'direct error %.4g'%abs(v-alt))
                assert abs(v-alt)<1e-7
            # Earlier blind linear comparison using printed Table 8.
            for C in [.33422,.42708]:
                print('cost scenario',C,'gain floor',C/k(c))
                for g in (.05,.10):
                    print('g',g,'band floor',root(lambda e:g*U(e)-C,0,1) if g*k(c)>C else None)
