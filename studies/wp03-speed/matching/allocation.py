"""Isolate rank, match productivity and additional recruiting."""
import argparse
from pathlib import Path
import csv

from batch import BASE
from experiments import dump

CASES=['equal','rank','contacts','recruit']


def run_mode(T,mode,steps):
    # State independent of the full solver, total excess U, targeted X,
    # capacity deviation v and three integrals.
    h,B,D=BASE.h,BASE.B,BASE.D
    tau,beta=BASE.tau,BASE.beta
    w=1. if mode=='equal' else 1.6
    def rates(s,inflow):
        U,X,v,_,_,_=s
        V=B+v
        extra=(w-1)*X
        Z=U+(extra if mode in ('contacts','recruit') else 0.)
        Y=U+(extra if mode=='recruit' else 0.)
        mm=h*(Z+v-(Z-v)**2/(2*B+Z+v))/2
        routed=(h*B+mm)*w*X/(B+U+extra)
        return inflow-mm,inflow-routed,(beta*Y-v)/tau,U,X,v

    def update(s,r,t): return tuple(x+t*v for x,v in zip(s,r))

    s=(0.,)*6
    dt=1./steps
    for j in range((T+300)*steps):
        incoming=D/T if j<T*steps else 0.
        a=rates(s,incoming)
        b=rates(update(s,a,dt/2),incoming)
        c=rates(update(s,b,dt/2),incoming)
        d=rates(update(s,c,dt),incoming)
        delta=tuple(x+2*(y+z)+t for x,y,z,t in zip(a,b,c,d))
        s=update(s,delta,dt/6)
        assert s[1]>=0 and s[0]-s[1]>-B and s[2]>-B
    assert max(map(abs,s[:3]))<1e-12
    return s[3],s[4],s[3]-s[4],s[5]


def compute(where,raw):
    rows=[]
    for t in (12,60):
        for setting in CASES:
            r=run_mode(t,setting,16)
            r2=run_mode(t,setting,32)
            error=max(abs(i-j) for i,j in zip(r,r2))
            assert error<=1e-8
            if setting=='equal': base=r2
            if setting=='rank':
                assert r2[0]==base[0] and r2[-1]==base[-1]
                assert r2[1]<base[1]
            rows.append([t,setting,*r2,*[v-b for v,b in zip(r2,base)],error])
    dump(where,'access.csv',('T rule W X ordinary capacity dW dX dOrdinary dCapacity convergence').split(),rows)
    with (raw/'contrasts.csv').open() as f:
        contrasts=[r for r in csv.DictReader(f) if r['fast']=='12' and r['slow']=='60']
    assert len(contrasts)==11
    costs=[]
    for r in contrasts:
        for weight in (.5,1.,2.):
            g=weight*float(r['incumbent'])+float(r['ordinary'])
            cap=float(r['capacity'])
            cut=-g/cap if abs(cap)>1e-8 else None
            if cut is not None and cut>=0:
                steep='fast above' if cap<0 else 'slow above'
            else:
                steep='tie' if abs(g)<1e-8 and abs(cap)<1e-8 else (
                    'fast' if g+cap<0 else 'slow')
            costs.append([r['family'],weight,g,cap,cut,steep])
    dump(where,'costs.csv','family relative_weight queue_cost capacity crossing preferred'.split(),costs)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    r=p.parse_args().root
    compute(r/'challenges',r/'reference')
