"""Analytical limits, scalar quadrature, exposure clocks and selection challenges."""
from __future__ import annotations
from pathlib import Path
from tempfile import TemporaryDirectory
from math import exp,expm1,log1p,log,sqrt,fsum
from dataclasses import replace
from itertools import product
from collections import defaultdict
import argparse

from batch import BASE,NAMED,SPAN,batch,compile_model
from experiments import factorial,both,dump,direction,max_err

D,h,B=BASE.D,BASE.h,BASE.B


def average(fun,right,tol):
    """Adaptive Simpson, including both endpoints."""
    def sub(a,b,ya,ym,yb,eps,depth):
        assert depth>0,'quadrature'
        c=(a+b)/2
        left=fun((a+c)/2)
        right=fun((c+b)/2)
        s=(b-a)*(ya+4*ym+yb)/6
        t=(b-a)*(ya+4*left+2*ym+4*right+yb)/12
        if abs(t-s)<15*eps: return t+(t-s)/15
        return sub(a,c,ya,left,ym,eps/2,depth-1)+sub(c,b,ym,right,yb,eps/2,depth-1)
    return sub(0,right,fun(0),fun(right/2),fun(right),tol,28)


def gain(x,q):
    # m_q(B+x,B)-hB without small-number cancellation.
    y=-.5*expm1(-q*log1p(x/B))
    return h*B*expm1(-log1p(-y)/q)


def single(t,q,N=48,graded=True):
    # Only U is needed in this equal-weight model. Post-ramp integration
    # uses the potential, so the continuation is not censored at a date.
    d=D/t
    s=1/N
    z=a=0.
    for i in range(t*N):
        if graded: s=(2*i+1)/(t*N*N)
        k1=d-gain(z,q)
        z2=z+s*k1/2
        k2=d-gain(z2,q)
        z3=z+s*k2/2
        k3=d-gain(z3,q)
        z4=z+s*k3
        k4=d-gain(z4,q)
        a+=s*(z+2*z2+2*z3+z4)/6
        z+=s*(k1+2*k2+2*k3+k4)/6
    tail=average(lambda x: x/gain(x,q) if x else 2/h,z,2e-11)
    return z,a,tail,a+tail


def spare(t,K):
    d=D/t
    raw=d*(-expm1(-h*t))/h
    if raw<=K: return raw,D/h,None
    cross=-log1p(-h*K/d)/h
    left=t-cross
    peak=K+left*(d-h*K)
    w=D/h+d*(d-h*K)*left**2/(2*h*K)
    # Second calculation uses the pre-hit area, queue triangle and linear tail.
    area=(d*cross-K)/h+K*left+.5*(d-h*K)*left**2
    remain=(peak**2-K*K)/(2*h*K)+K/h
    assert abs(area+remain-w)<1e-9
    return peak,w,cross


def limits(where):
    table=[]
    reserve=[]
    missed=[]
    for q in (1,2,4,8,16,32,64,128,256,512,1024,2048,4096):
        c=h*B*expm1(log(2)/q)
        leading=D**2/(2*c)
        a=single(12,q)
        b=single(60,q)
        check=max(abs(x-y) for t in (12,60) for x,y in zip(single(t,q,96),single(t,q,24)))
        old=max(abs(x-y) for t in (12,60) for x,y in zip(single(t,q,96,False),single(t,q,24,False)))
        missed.append((q,old,int(old>2e-8),check))
        assert check<2e-8,(q,check)
        table.append((q,c,leading,a[0],b[0],a[-1],b[-1],a[-1]-b[-1],a[-1]/leading,
                      b[-1]/leading,D*24,check))
    dump(where,'failed_grid.csv',('q','uniform_change','fails','quadratic_change'),missed)
    dump(where,'singular.csv','q spare_flow leading fast_peak slow_peak fast_W slow_W gap fast_ratio slow_ratio gap_limit change'.split(),table)
    for K in (.1,.05,.03,.01,.005,.001,.0001,.00001):
        a=spare(12,K)
        b=spare(60,K)
        reserve.append([K,h*K,a[2],b[2],a[0],b[0],a[1],b[1],a[1]-b[1]])
    dump(where,'reserve.csv','reserve spare_flow fast_hit slow_hit fast_peak slow_peak fast_W slow_W gap'.split(),reserve)


def repeats(T,r):
    k=h*T+r
    return r*D*h*T*(.5-1/k-expm1(-k)/(k*k))/k


def same_rate(T,common_start,r=2):
    """Repeat losses for one market-wide monthly hazard through month 60."""
    gamma=r/60
    k=h+gamma
    stop=common_start+T
    assert stop<=60
    at_stop=D*h/k*(1+expm1(-k*T)/(k*T))
    end=D*h/k+(at_stop-D*h/k)*exp(-k*(60-stop))
    exposure=D*(60-stop+T/2)
    return gamma*(h*exposure-end)/k


def equalize(T,amount):
    if amount>=D*h*T/2: return None
    a,b=0.,2.
    while repeats(T,b)<amount:
        b*=2
        assert b<1e8
    for _ in range(70):
        c=(a+b)/2
        if repeats(T,c)>=amount: b=c
        else: a=c
    return b


def clocks(exe,stage,where):
    plan={}
    tied=repeats(60,2)
    output=[]
    for T in SPAN:
        plan[f'ramp_{T}']=replace(NAMED['instant'],T=T,r=2)
        target=equalize(T,tied)
        if target is not None:
            plan[f'equal_{T}']=replace(NAMED['instant'],T=T,r=target)
    fitted,_,bad=batch(exe,stage,plan,32)
    assert not bad,bad
    for T in SPAN:
        rerun=equalize(T,tied)
        r=repeats(T,2)
        w=(r+D)/h
        primary=fitted[f'ramp_{T}']
        assert abs(r-primary['repeats'])<1e-9 and abs(w-primary['W'])<1e-9
        expected=None if rerun is None else fitted[f'equal_{T}']['W']
        if expected is not None: assert abs(expected-(tied+D)/h)<1e-9
        output.append([T,r,w,D*h*T/2,tied,rerun,expected,D/(h*(1-tied/(tied+D))),
                       primary['W']-w])
    dump(where,'repeated.csv','T repeats W max_repeats target calibrated_r equal_W geometric_W solver_difference'.split(),output)
    table=[]
    for start in (0,24,48):
        a,b=same_rate(12,start),same_rate(60,0)
        table.append((start,0,2/60,a,b,(D+a)/h,(D+b)/h,(a-b)/h))
    dump(where,'common_clock.csv','start12 start60 rate R12 R60 W12 W60 gap'.split(),table)


def isolate(exe,stage,where):
    p=factorial()['0100001101']
    chosen={}
    for k,r,eta,tau in product((0,1),repeat=4):
        idx=f's_{k}{r}{eta}{tau}'
        chosen[idx]=replace(p,k=.5 if k else 1.,z=.12*k,r=2*r,eta=.06*eta,tau=3*tau)
    for r in (0,2):
        for j in range(61):
            chosen[f'h_{r}_{j:02}']=replace(p,r=r,eta=j/500.)
    out=[]
    value=[]
    first,_,errs=batch(exe,stage,both(chosen),8)
    assert not errs,errs
    second,_,errs=batch(exe,stage,both(chosen),32)
    assert not errs,errs
    for label,settings in chosen.items():
        left,right=label+'_12',label+'_60'
        a,b=second[left],second[right]
        err=max(max_err(first[w],second[w]) for w in (left,right))
        assert err<1e-7
        out.append((label,settings.k,settings.r,settings.eta,settings.tau,
                    a['peak'],b['peak'],a['peak']-b['peak'],a['Xpeak']-b['Xpeak'],
                    a['W']-b['W'],a['repeats']-b['repeats'],a['peak_t'],b['peak_t'],err))
    dump(where,'rare.csv','case k r eta tau peak12 peak60 peak_gap focal_gap W_gap repeat_gap time12 time60 change'.split(),out)


def transition_table(exe,stage,where):
    from experiments import technical
    params=both(technical())
    alt,_,errors=batch(exe,stage,params,16)
    assert not errors,errors
    rows=[]
    for label,p in params.items():
        v=alt[label]
        net=1-.70*.82**(-p.epsilon)
        e=p.epsilon
        lo=(.30-.18*e)/p.T
        hi=(.30*.82-.18*e*.7)*.82**(-1-e)/p.T
        srate=max(0.,lo,hi)
        if p.n>=srate: assert abs(v['first'])<1e-9
        if lo>=p.n and hi>=p.n:
            assert abs(v['first']-(net-p.T*p.n))<1e-8
        assert abs(net+v['expansion']-v['missing']-v['first']-v['diverted'])<1e-9
        rows.append([label,p.T,e,p.n,p.share,srate,net,*[v[k] for k in
                     ('first','diverted','missing','expansion','W','incumbent','entrant','ordinary',
                      'repeats','capacity','peak','tail_bound','identity')]])
    dump(where,'staffing.csv',('case T epsilon n share required_exit_rate net_reduction displaced diverted'
         ' missing expansion W incumbent entrant ordinary repeats capacity peak tail_bound identity').split(),rows)


def run(exe,stage,where):
    limits(where)
    clocks(exe,stage,where)
    isolate(exe,stage,where)
    transition_table(exe,stage,where)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('where',type=Path)
    args=p.parse_args()
    with TemporaryDirectory() as t:
        folder=Path(t)
        exe=folder/'solver'
        compile_model(exe)
        run(exe,folder,args.where)
