"""Post-review long mathematical checks on the shortfall recurrence."""
from collections import deque
from dataclasses import replace
from math import exp, expm1, sqrt, log
from stability import local_case,dominant
from ledger import run_path
from core import check,same


def terms(h,s):
    d=1/(12*s)
    A=1-h.P0*h.bid/h.b-h.k+h.r0*d
    z=h.mu*h.rho*h.b*d
    chi=h.alpha/(1-h.alpha)
    a0=1+(h.i0-h.rho)*d
    return d,A,z,chi,a0,1+h.i0*d


def remainder(A,z,chi,a0,L,k,maxgap):
    """Upper contraction factor and hazard coefficient on the next block.
    k is the oldest surviving mortgage weight entering the next delayed term.
    """
    if maxgap==0:
        return 0.,0.
    D=z*(1+chi*k)
    R=a0+(A+L*maxgap)*expm1(D*maxgap)/maxgap
    # A caller appends the lag-dependent factor.
    return R,D


def boundary(out,s,shock,max_steps=8000000):
    h,_=local_case(s,shock,1.)
    d,A,z,chi,a0,L=terms(h,s)
    c=A*z*chi
    same(1.,a0+A*z+c)
    lead=sqrt(2*z*(1+chi)/c)
    target=lead*sqrt(shock)
    q=deque([(0.,1.)]*s,maxlen=s)
    g=shock
    H=0.
    n=1.
    residual=1.
    R=1.
    for k in range(1,max_steps+1):
        delayed,old_n=q[0]
        v=z*(g+chi*old_n*delayed)
        H+=v
        n=exp(-H)
        q.append((g,n))
        g=a0*g+(A+L*g)*expm1(v)
        check(0<=g<h.k and n>=1e-12)
        if k%(12*s)==0 or k==max_steps:
            M=max(g,max(t[0] for t in q))
            Nu=q[0][1]
            R,D=remainder(A,z,chi,a0,L,Nu,M)
            if R<1:
                U=M*(1+(s+1)*R/(1-R))
                residual=-n*expm1(-D*U-z*chi*Nu*s*M)
                if residual<1e-5*target:
                    break
    current=-expm1(-H)
    out["critical"].append(dict(s=s,seed=shock,steps=k,
        reached=int(residual<1e-5*target),R=R,tail_bound=residual,leading=lead,
        current=current,ratio_lower=current/target,ratio_upper=(current+residual)/target))


def extended(out,P,s):
    h,_=local_case(s,1e-6,1.)
    h=replace(h,P0=P,mu=4.)
    d,A,z,chi,a0,L=terms(h,s)
    a=a0+A*z
    c=A*z*chi
    r=dominant(a,c,s)
    n=1.
    g=peak=-h.initial
    peak_at=0.
    delay=deque([0.]*s,maxlen=s)
    status="ok"
    for j in range(6000*s):
        v=z*(g+chi*delay[0])
        n*=exp(-v)
        delay.append(n*g)
        g=a0*g+(A+L*g)*expm1(v)
        t=(j+1)/s
        if g>peak:
            peak,peak_at=g,t
        if g>=h.k:
            status="capital"
            break
        if n<1e-12:
            status="book"
            break
    # Before any failure K>0 implies g<k, the reset cap is slack,
    # deposits are proportional and positive. The direct shortfall recursion
    # avoids compounding roundoff in the neutral financial accounts.
    q=run_path(h,0,0,1440,s)[0]
    if q["status"]!="ok":
        check(q["status"]==status and q["observed"]==t)
        same(n,q["end_n"],1e-7)
    out["long"].append(dict(P=P,s=s,a=a,c=c,root=r,annual_log=log(r)/d,
                 status=status,months=t,peak=peak,peak_at=peak_at,
                 end_share=n,end_gap=g,ratio_min=h.k-peak,ledger_months=q["observed"]))


def run(out):
    for s in (1,4,16):
        for shock in (1e-4,1e-5,1e-6,1e-7):
            boundary(out,s,shock)
        for P in (1.20,1.35):
            extended(out,P,s)

