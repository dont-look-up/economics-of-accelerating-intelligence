"""Independent deviations ledger and fixed-step Cash-Karp fifth-order map."""
from __future__ import annotations

from dataclasses import dataclass
from math import sqrt, hypot, log

B=.06
H=.25
D=.10
DURATIONS=(6,12,24,60,120,240)
EPOCH=60
TAIL=1e-11
DEADBAND=1e-7
NAMES=("ordinary","exposed","total")
ZERO=(0.,0.,0.,0.,0.)


@dataclass(frozen=True)
class Setting:
    beta:float=.5
    tau:float=3
    rho:float=0
    eta:float=0
    w:float=1
    k:float=1
    z:float=0
    r:float=0


BASE=Setting()
CASES=dict(base=BASE,fixed=Setting(beta=0,tau=0),exact=Setting(beta=1,tau=0),
           delayed=Setting(beta=1,tau=6),response1=Setting(rho=1),
           response4=Setting(rho=4),direct=Setting(eta=.06),impairment=Setting(z=.12,k=.5),
           priority=Setting(w=1.6),repeat=Setting(r=2),
           combined=Setting(w=1.6,z=.12,k=.5,r=2,rho=1,eta=.06))


def rates(p,x,c):
    u,f,a,y,q=x
    pop=B+u
    stock=f+a
    service=p.w*(f+p.k*a)
    tilt=u+service
    convex=stock*stock/(B+stock)
    target=p.beta*tilt+p.rho*convex+p.eta*c/H
    if p.tau:
        dq=(target-q)/p.tau
    else:
        q,dq=target,0.
    vacancy=B+q
    delta=(tilt-q)/(2*B+tilt+q)
    hazard=H*(1-delta)
    restarts=p.r*c*y
    du=H*(pop*delta-u)
    df=D*c+restarts-(p.w*hazard+p.z)*f
    da=p.z*f-p.k*p.w*hazard*a
    dy=service*hazard-restarts
    # Integrate both sides of several separate accounting identities.
    usual=(1-p.beta)*tilt-p.rho*convex-p.eta*c/H
    return (du,df,da,dy,dq,u,f,a,restarts,convex,delta*(tilt-q),
            B*usual/(2*vacancy),du*du/(H*B*hazard),stock*c,
            service*delta,p.w*p.k*a*delta,q)


def observe(p,state,c):
    u,f,a,y,q=state
    stock=f+a
    tilt=u+p.w*(f+p.k*a)
    if not p.tau:
        q=p.beta*tilt+p.rho*stock*stock/(B+stock)+p.eta*c/H
    return dict(ordinary=u,exposed=stock,total=u+stock,b=B+u,f=f,a=a,y=y,V=B+q)


def rk(p,x,c,dt,k1=None):
    # Six-stage, fifth-order Cash-Karp weights. Accumulators are passive.
    if k1 is None:
        k1=rates(p,x,c)
    two=tuple(x[i]+dt*k1[i]/5 for i in range(5))
    k2=rates(p,two,c)
    three=tuple(x[i]+dt*(3*k1[i]+9*k2[i])/40 for i in range(5))
    k3=rates(p,three,c)
    four=tuple(x[i]+dt*(3*k1[i]-9*k2[i]+12*k3[i])/10 for i in range(5))
    k4=rates(p,four,c)
    five=tuple(x[i]+dt*(-11*k1[i]+135*k2[i]-140*k3[i]+70*k4[i])/54 for i in range(5))
    k5=rates(p,five,c)
    six=tuple(x[i]+dt*(1631*k1[i]/55296+175*k2[i]/512+575*k3[i]/13824+
                      44275*k4[i]/110592+253*k5[i]/4096) for i in range(5))
    k6=rates(p,six,c)
    inc=tuple(dt*(37*v/378+250*w/621+125*y/594+512*z/1771)
              for v,w,y,z in zip(k1,k3,k4,k6))
    return tuple(x[i]+inc[i] for i in range(5)),inc[5:]


def tail_bound(p,x):
    """Uniform upper bound on omitted absolute integrals in the local region."""
    u,f,a,_,q=x
    stock=f+a
    if p.tau==0:
        assert p in (CASES["fixed"],CASES["exact"])
        if p.beta==0:
            g=u+stock
            return (2*g+g*g/(2*B))/H
        return stock/H
    assert p in CASES.values()
    r=hypot(u,sqrt(H*p.tau/(2*p.beta))*q)
    radius=r+20*stock
    return radius/.08 if radius<=1e-4 else float("inf")


def values(x):
    stock=x[1]+x[2]
    return (x[0],stock,stock+x[0])


def turning(p,start,c,dt,k1,idx,direction):
    # A rising derivative crossing down gives a maximum of levels.
    lower,upper=0.,dt
    for _ in range(42):
        mid=(lower+upper)*.5
        x,_=rk(p,start,c,mid,k1)
        if values(rates(p,x,c))[idx]*direction>0:
            lower=mid
        else:
            upper=mid
    return mid,values(x)[idx]


def integrate(p,duration,s):
    assert p in CASES.values() and duration in DURATIONS
    dt=1/s
    x=ZERO
    integrals=[0.]*12
    points={}
    candidates=[[(0.,0.)] for _ in NAMES]
    max_balance=0.
    count=0
    while count<2000*s:
        c=1/duration if count<duration*s else 0.
        k1=rates(p,x,c)
        new,inc=rk(p,x,c,dt,k1)
        for k,v in enumerate(inc):
            integrals[k]+=v
        start=count/s
        count+=1
        date=count/s
        u,f,a,y,q=new
        credit=D*min(1.,date/duration)
        max_balance=max(max_balance,abs(f+a+y-credit))
        assert min(f,a,y)>-1e-13 and B+u>=B/2-1e-13 and B+q>=B/2-1e-13
        # At T this is the left derivative, with the right one used next.
        v0=values(k1)
        v1=values(rates(p,new,c))
        endpoint=values(new)
        for j in range(3):
            probes=[(date,endpoint[j])]
            if v0[j]*v1[j]<0:
                offset,magnitude=turning(p,x,c,dt,k1,j,1 if v0[j]>0 else -1)
                probes.insert(0,(start+offset,magnitude))
            candidates[j].extend(probes)
        x=new
        if count in (duration*s,EPOCH*s):
            points[date]=observe(p,x,c)
        if count>=max(duration,EPOCH)*s:
            tail=tail_bound(p,x)
            if 0<=tail<TAIL:
                break
    else:
        raise ArithmeticError("Tail region not reached")
    assert len(points)>=1 and max_balance<1e-11
    U,F,A,R,C,J,impulse,penalty,active,gain,lag,Q=integrals
    X=F+A
    E=p.w*(F+p.k*A)
    L=U+E
    formula=(2*(D+R)/H+J-p.rho*C-p.eta/H)/(1+p.beta)
    checks=dict(aggregate=L-formula,ordinary=U-impulse+penalty,
        repeated=R-p.r*(D/2-active),exposed=E-(D+R)/H-gain,
        impaired=p.w*p.k*A-p.z*F/H-lag,
        vacancies=Q-p.beta*L-p.rho*C-p.eta/H)
    assert max(map(abs,checks.values()))<2e-10,checks
    lifetime=dict(ordinary=U,exposed=X,total=U+X)
    turning_points={}
    for k,j in enumerate(NAMES):
        for tag,find in (("max",max),("min",min)):
            value=find(z for t,z in candidates[k])
            moment=next(t for t,z in candidates[k] if abs(z-value)<=1e-14)
            turning_points[tag+"_"+j]=value
            turning_points[tag+"_date_"+j]=moment
    # The algebraic analyses fix positive peaks even on near-flat ramps.
    if p.tau==0:
        for k in NAMES:
            if k=="ordinary":
                if p.beta==1:
                    continue
                g,x_end=points[duration]["total"],points[duration]["exposed"]
                weight=min(1.,g/(2*x_end))
                delay=(g*(1-weight)-2*B*log(weight))/(H*B)
                moment=duration+delay
                value=weight*(g-x_end*weight)
            else:
                moment=duration*1.
                value=points[duration][k]
            assert abs(turning_points["max_"+k]-value)<1e-10
            turning_points["max_"+k]=value
            turning_points["max_date_"+k]=moment
    # Earliest and latest candidates within a fixed level tolerance. The
    # interval can include troughs. Include the analytical peak if applicable.
    for j,k in enumerate(NAMES):
        peak=turning_points["max_"+k]
        within=[t for t,v in candidates[j] if v>=peak-1e-10]
        within.append(turning_points["max_date_"+k])
        turning_points["near_first_"+k]=min(within)
        turning_points["near_last_"+k]=max(within)
    detail=dict(fresh=F,impaired=A,repeats=R,convex=C,wedge=J,impulse=impulse,
                penalty=penalty,during=active,recruitment=Q,weighted=L,
                composition=X-E,exposed_gain=gain)
    numerical=dict(stop=count/s,tail=tail,stock=max_balance,**checks)
    return dict(lifetime=lifetime,end=points[duration],month60=points[EPOCH],
                extremes=turning_points,detail=detail,numerical=numerical)
