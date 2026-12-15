"""Outward witnesses and independently timed five-state check, C4f."""
from decimal import Decimal as D, localcontext
from collections import Counter
from enclose import *

TARGETS = {True:244,False:120}
COMMON = "------------------------+++++++++++---+-+--+--++++++----+--"
assert len(COMMON)==59


def policy(wide,extra=(0,0)):
    i=TARGETS[wide]
    actions=[extra]*368
    for j in range(59):
        if wide:
            u = 1 if 24<=j<35 else -1
            n = -1 if 30<=j<35 else 1
        else:
            u=n=1 if COMMON[j]=="+" else -1
        actions[i+j]=(u,n)
    return actions


def simulate(K,i,actions):
    s0=s1=f0=f1=(0,0)
    history=[]
    for t in range(60):
        a=int(24<=t<=35)
        history.append((Q+sum(s0),Q+sum(s1),a*Q+sum(f0),a*Q+sum(f1)))
        if t<59:
            m=K[i+t][actions[i+t]]
            s0=low(s0,m)
            s1=high(s1,m)
            f0=low(f0,m,a)
            f1=high(f1,m,a)
    sl,su,fl,fu=zip(*history)
    return 5*max(fl)-max(su),5*max(fu)-max(sl),history


def root(wide,digits=18):
    # For witnessed policy only. The universal lower certificate is separate.
    den=10**digits
    i=TARGETS[wide]
    a=policy(wide)
    v=int(("612977463661" if wide else "783181427027").ljust(digits,"0"))
    lo,hi=v,v+10**(digits-12)
    while hi-lo>1:
        mid=(hi+lo)//2
        r=simulate(kernels(mid,den),i,a)
        if r[0]>0:lo=mid
        elif r[1]<0:hi=mid
        else: raise ArithmeticError("indeterminate")
    rl=simulate(kernels(lo,den),i,a)
    rh=simulate(kernels(hi,den),i,a)
    assert rl[0]>0>rh[1]
    return lo,hi,den


def population(num,den,actions):
    """Separate positive-state check. Decimal calculations do not certify signs.
    Each vector is ordered E, U immediately from E, U older, N from E, N older.
    """
    data=DATA
    def frac(v):
        return [D(y)/sum(v) for y in v]
    pi=frac(list(map(sum,data[0])))
    eh,uh,nh=[[v*x for v in frac(row)] for row,x in zip(data[0],pi)]
    v=[eh[0]+uh[0]+nh[0],eh[1],uh[1]+nh[1],eh[2],uh[2]+nh[2]]
    rows=[]
    err=D(0)
    for t,table in enumerate(data[1:]):
        m=[]
        p=frac(table[0])
        m.append([p[0],p[1],D(0),p[2],D(0)])
        for z,j in enumerate((1,3)):
            row=table[z+1]
            p=frac(row)[0]
            r=v[j]/(v[j]+v[j+1])
            assert 0<r<1
            c=actions[t][z]
            end=min(r,p) if c>0 else max(D(0),r+p-1)
            joint=r*p+D(num)/den*abs(c)*(end-r*p)
            for h in (joint/r,(p-joint)/(1-r)):
                u=(1-h)*row[1]/sum(row[1:])
                m.append([h,D(0),u,D(0),1-h-u])
        current=[v[0],v[1]+v[2],v[3]+v[4]]
        for k,ids in enumerate(((0,),(1,2),(3,4))):
            for j,g in enumerate(((0,),(1,2),(3,4))):
                observed=sum(v[h]*sum(m[h][r] for r in g) for h in ids)/current[k]
                err=max(err,abs(observed-frac(table[k])[j]))
        v=[sum(a*b for a,b in zip(v,col)) for col in zip(*m)]
        err=max(err,abs(sum(v)-1))
        rows.append(m)
    assert err < D("1e-50")
    return rows,err


def five_states(i,rows,hist):
    streams=[[D(0)]*119 for j in range(2)]
    entrants=[]
    for t0 in range(60):
        state=[D(0),D(1),D(0),D(0),D(0)]
        for age in range(60):
            t=t0+age
            streams[0][t]+=sum(state)
            if 24<=t0<36:streams[1][t]+=sum(state)
            if t==59:entrants.append((t0,sum(state),state[1],state[2],state[4]))
            if age==59:break
            m=rows[i+t]
            state=[sum(a*b for a,b in zip(state,col)) for col in zip(*m)]
            state[0]=D(0)
    for label,z in enumerate(streams):
        for t,v in enumerate(z[:60]):
            w=hist[t]
            assert D(w[label*2])/Q-D("1e-48")<=v<=D(w[label*2+1])/Q+D("1e-48")
        assert z.index(max(z))==[59,35][label]
    return max(streams[1])/12-max(streams[0])/60,entrants


def fixed(K,actions):
    tol=D("1e-9")
    outcome=[]
    for i in STARTS:
        lo,hi,h=simulate(K,i,actions)
        a,b=D(lo)/Q/60,D(hi)/Q/60
        if b<0:sg=-1
        elif a>0:sg=1
        elif a==b==0:sg=0
        else:raise ArithmeticError("strict sign unresolved")
        if b < -tol:mark=-1
        elif a>tol:mark=1
        elif -tol<=a<=b<=tol:mark=0
        else:raise ArithmeticError("tolerance sign unresolved")
        outcome.append((i,lo,hi,sg,mark))
    return outcome


if __name__=="__main__":
    with localcontext() as ctx:
        ctx.prec=72
        for wide in (True,False):
            lo,hi,den=root(wide)
            index=TARGETS[wide]
            results=run(lo,den,wide)
            assert min(v[0] for v in results)>0 and min(STARTS,key=lambda j:results[j][0])==index
            print(wide,index,lo,hi,den,results[index])
            for n,d in ((hi,den),(61298 if wide else 78319,10**5),(1,1)):
                actions=policy(wide)
                K=kernels(n,d)
                actual=fixed(K,actions)
                print(n,d,Counter(r[-2:] for r in actual),min((r[1]/(60*Q),r[0]) for r in actual))
                if n!=hi:continue
                row,err=population(n,d,actions)
                r=simulate(K,index,actions)
                val,entrants=five_states(index,row,r[-1])
                print("gap",val,"err",err)
                print("peak S bits",r[-1][59][:2],"peak F bits",r[-1][35][2:])
