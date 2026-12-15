"""Independent ODE quadrature in dimensionless deviations, with tail control."""
from math import sqrt

H=.25
A=H/2
B=.06


def tail(tau,beta,eps,rho,mag):
    """Analytical upper bounds from a positive-definite Lyapunov form.

    'mag' is an observed terminal Euclidean norm. This is a truncation
    guarantee conditional on the state, separate from discretization error.
    """
    px=1/(2*H)
    if tau:
        q=(beta-1)/(2*(1+beta)*(A+1/tau))
        p=(.5+beta*q/tau)/A
        r=tau*(.5-A*q)
        assert p>0 and p*r>q*q
        trace=px+p+r
        reciprocal=1/px+(p+r)/(p*r-q*q)
        c=2*H+4*A+rho/tau
    else:
        pu=1/(2*A*(1+beta))
        trace=px+pu
        reciprocal=1/px+1/pu
        c=3*H+A*(9+rho)
    radius=sqrt(trace*reciprocal)*mag
    assert eps*radius*max(3.,rho)<=.5
    assert 2*trace*c*eps*radius<=.5
    return 4*trace*radius,36*trace*mag**2


def trajectory(beta,tau,T,eps,rho,n):
    """Classical RK4 integration and product quadrature on the same steps.

    For zero lag the third state is unused. Direct products use the
    algebraic third component at every stage, including intermediate ones.
    """
    step=1./n
    half=step/2
    factor=step/6
    inv=1/tau if tau else 0.
    x=u=v=0.
    g=j=k=0.
    xx=uu=0.
    floor=1.
    def rhs(x,u,v,p):
        xv=x*x/(1+eps*x)
        dest=beta*u+rho*eps*xv
        if tau:
            dv=(dest-v)*inv
        else:
            dv=0.
            v=dest
        d=u-v
        s=u+v
        invd=1/(2+eps*s)
        square=d*d*invd
        cross=d*x*invd
        return (p-H*(x-eps*cross),p-A*(s-eps*square),dv,
                square,cross,xv,x,u,1+eps*(u-x),1+eps*v)
    for t in range(T+1800):
        p=1./T if t<T else 0.
        for _ in range(n):
            a=rhs(x,u,v,p)
            b=rhs(x+half*a[0],u+half*a[1],v+half*a[2],p)
            c=rhs(x+half*b[0],u+half*b[1],v+half*b[2],p)
            d=rhs(x+step*c[0],u+step*c[1],v+step*c[2],p)
            x+=factor*(a[0]+2*(b[0]+c[0])+d[0])
            u+=factor*(a[1]+2*(b[1]+c[1])+d[1])
            v+=factor*(a[2]+2*(b[2]+c[2])+d[2])
            g+=factor*(a[3]+2*(b[3]+c[3])+d[3])
            j+=factor*(a[4]+2*(b[4]+c[4])+d[4])
            k+=factor*(a[5]+2*(b[5]+c[5])+d[5])
            xx+=factor*(a[6]+2*(b[6]+c[6])+d[6])
            uu+=factor*(a[7]+2*(b[7]+c[7])+d[7])
            floor=min(floor,a[8],a[9],b[8],b[9],c[8],c[9],d[8],d[9])
            assert x>=-1e-15 and x<=1.+1.e-10 and floor>0
        norm=sqrt(x*x+u*u+v*v)
        if t+1>=T and norm<2.e-17:
            break
    else:
        raise ArithmeticError("Insufficient tail length")
    t1,t2=tail(tau,beta,eps,rho,norm)
    err=max(abs(xx-1/H-eps*j),abs((1+beta)*uu-2/H-eps*(g-rho*k)))
    assert err<5.e-10 and t1<5.e-14 and t2<1.e-27,(err,t1,t2)
    return (2*g,2*j,k),dict(stop=t+1,tail_linear=t1,tail_product=t2,identity=err,min_base=floor)


def extrap(a,b):
    return tuple(y+(y-x)/15 for x,y in zip(a,b))


def distance(a,b):
    return max(abs(x-y) for x,y in zip(a,b))


def integrate(beta,tau,t,eps=0.,rho=0.):
    """Two successive step doublings. Refine if fourth-order cancellation
    and the final extrapolation still differ materially.
    """
    beta,tau,eps,rho=map(float,(beta,tau,eps,rho))
    n=4 if eps==0 else 2
    a,_=trajectory(beta,tau,t,eps,rho,n)
    b,_=trajectory(beta,tau,t,eps,rho,n*2)
    base=extrap(a,b)
    first=distance(a,b)
    for i in range(6):
        n*=2
        c,diagnostic=trajectory(beta,tau,t,eps,rho,2*n)
        refined=extrap(b,c)
        err=distance(base,refined)
        if err<2.e-10:
            return refined,dict(steps=2*n,initial_change=first,
                         final_change=distance(b,c),extrap_change=err,**diagnostic)
        b=c
        base=refined
    raise ArithmeticError(("Unresolved refinement",beta,tau,t,eps,rho,err))


def coeff(beta,g,j,k,rho=0.):
    total=(g*.5-rho*k)/(1+beta)
    return total,j*.5,total-j*.5
