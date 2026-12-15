"""Closed quadratic integrals of stable filters. Decimal arithmetic."""
from decimal import Decimal as R,getcontext

getcontext().prec=66
ONE=R(1)
ZERO=R(0)
HALF=ONE/2
H=ONE/4
A=H/2
B=R(".06")
GRID=tuple((i*H,R(t)) for i in range(5) for t in (0,1,3,6))
CHECK=((ONE/8,R(4)),(ONE/3,R(8)/3))
DURATIONS=(6,12,24,60,120,240)
PAIRS=((6,12),(12,60),(24,60),(60,240))


def tr(x):
    return tuple(zip(*x))


def diag(n):
    return tuple(tuple(ONE if j==k else ZERO for k in range(n)) for j in range(n))


def add(x,y):
    return tuple(tuple(a+b for a,b in zip(u,v)) for u,v in zip(x,y))


def times(x,c):
    return tuple(tuple(a*c for a in u) for u in x)


def norm(x):
    return max(sum(abs(a) for a in r) for r in x)


def dot(x,y):
    b=tr(y)
    return tuple(tuple(sum(s*t for s,t in zip(r,c)) for c in b) for r in x)


def exponential(x):
    """Scale to a small norm, use a Taylor series, then undo by squaring."""
    steps=0
    while norm(x)>HALF:
        x=times(x,HALF)
        steps+=1
    value=term=diag(len(x))
    for n in range(1,150):
        term=times(dot(x,term),ONE/n)
        value=add(value,term)
        if norm(term)<R("1e-62"):
            break
    else:
        raise ArithmeticError("Insufficient Taylor order")
    for _ in range(steps):
        value=dot(value,value)
    return value


def inverse(x):
    y=[list(r)+list(s) for r,s in zip(x,diag(len(x)))]
    for k in range(len(x)):
        i=max(range(k,len(y)),key=lambda i:abs(y[i][k]))
        y[i],y[k]=y[k],y[i]
        assert y[k][k]
        y[k]=[v/y[k][k] for v in y[k]]
        for j,r in enumerate(y):
            if j!=k:
                y[j]=[a-r[k]*b for a,b in zip(r,y[k])]
    return tuple(tuple(r[len(x):]) for r in y)


def system(beta,tau):
    lam=A*(1+beta)
    if not tau:
        z=((-H,ZERO),(ZERO,-lam))
        p=((HALF/H,ONE/(H+lam)),(ONE/(H+lam),HALF/lam))
        g=((ONE,),(ONE,))
        v=((ZERO,1-beta),)
    else:
        z=((-H,ZERO,ZERO),(ZERO,-A,-A),(ZERO,beta/tau,-ONE/tau))
        w=(H+A)*(1+H*tau)+A*beta
        xu=(1+H*tau)/w
        xv=beta/w
        uv=beta/(H*(1+beta)*(1+A*tau))
        p=((HALF/H,xu,xv),(xu,ONE/H-uv,uv),(xv,uv,beta*uv))
        g=((ONE,),(ONE,),(ZERO,))
        v=((ZERO,ONE,-ONE),)
    # The stationary covariance follows without an eigenvalue decomposition.
    assert norm(add(add(dot(z,p),dot(p,tr(z))),dot(g,tr(g))))<R("1e-59")
    return z,p,v


def energy(lam,T):
    return (T-(1-(-lam*T).exp())/lam)/(lam*T)**2


def products(beta,tau,T):
    z,p,v=system(beta,tau)
    t=R(T)
    n=len(z)
    a=times(z,t)
    inv=inverse(a)
    l=dot(dot(inv,inv),add(exponential(a),times(add(diag(n),a),-ONE)))
    q=dot(l,p)
    response=add(q,tr(q))
    x=((ONE,)+(ZERO,)*(n-1),)
    g=dot(dot(v,response),tr(v))[0][0]
    j=dot(dot(x,response),tr(v))[0][0]
    h=response[0][0]
    assert abs(h-energy(H,t))<R("1e-54")
    assert g>=0 and j>=0 and h>0
    assert g*h-j*j>=-R("1e-55")
    if tau==0 or beta==0:
        c=1-beta
        lam=A*(1+beta)
        gg=c*c*energy(lam,t)
        jj=c*(lam*energy(lam,t)+H*h)/(lam+H)
        assert max(abs(gg-g),abs(jj-j))<R("1e-53")
    return g,j,h


def coeff(beta,g,j,h,rho=ZERO):
    """Total, target and ordinary terms multiplying D^2 / B."""
    total=(g/2-rho*h)/(1+beta)
    exposed=j/2
    return total,exposed,total-exposed


def poles(beta,tau):
    if tau==0:
        return "algebraic"
    delta=(1-A*tau)**2-4*A*tau*beta
    if abs(delta)<R("1e-55"):
        return "triple" if abs(H*tau+beta-1)<R("1e-55") else "repeated"
    if abs(H*tau+beta-1)<R("1e-55"):
        return "target_overlap"
    return "complex" if delta<0 else "real"


def label(beta,tau):
    if (beta,tau)==CHECK[1]:
        return dict(beta="1/3",tau="8/3",support="extra",poles=poles(beta,tau))
    return dict(beta=beta,tau=tau,support="design" if (beta,tau) in GRID else "extra",
                poles=poles(beta,tau))
