"""Equal terminal stock, different arrival dates, deterministic review workload."""
from math import inf, log

import finance
import mixture


PROJECTS={
    'uncapped':mixture.Site(1.25,inf,0.),
    'ceiling':mixture.Site(1.25,8.,0.),
    'linear_input':mixture.Site(1.,inf,0.),
    'cost_02':finance.Budget(.2),
    'cost_04':finance.Budget(.4),
    'cost_10':finance.Budget(1.)
}


def dates(site,n):
    module=finance if isinstance(site,finance.Budget) else mixture
    path=module.integrate(site,n=n,T=40,stop=False)
    times=[0.]+[mixture.hitting_time(path,0,2**j) for j in range(1,5)]
    if any(t is None for t in times):
        raise ValueError('equal-stock target not reached')
    return times


def workload(times,D):
    if D<=0 or times[0]!=0 or any(b<=a for a,b in zip(times,times[1:])):
        raise ValueError('invalid service or arrival path')
    W=[0.]
    missed=[]
    for j,t in enumerate(times[1:],1):
        W.append(max(0.,W[-1]+D-(t-times[j-1])))
        missed.append(W[-1]>0)
    Z=[t-j*D for j,t in enumerate(times)]
    explicit=[max(Z[:j+1])-z for j,z in enumerate(Z)]
    if max(abs(x-y) for x,y in zip(W,explicit,strict=True))>1e-12:
        raise ArithmeticError('closed-form workload disagrees')
    return W,missed


def records():
    for key,site in PROJECTS.items():
        T0,T1=[dates(site,n) for n in (128,256)]
        durations=[3.,4.,5.]
        if key=='linear_input':
            durations.append(log(2)/mixture.rate(site))
        elif key=='cost_02':
            durations.append(log(2)/finance.rate(site))
        for D in durations:
            W0,miss0=workload(T0,D)
            W1,miss1=workload(T1,D)
            delta=max(abs(a-b) for a,b in zip(T0+W0+[sum(W0[:-1])],
                                                T1+W1+[sum(W1[:-1])],strict=True))
            row=dict(project=key,D=D,critical=int(D not in (3.,4.,5.)),missed=sum(miss1),
                     sum_wait=sum(W1[:-1]),max_refinement=delta,
                     changed_deadline=int(miss0!=miss1))
            for j in range(1,5):
                row[f't{j}']=T1[j]
                row[f'W{j}']=W1[j]
            yield row
