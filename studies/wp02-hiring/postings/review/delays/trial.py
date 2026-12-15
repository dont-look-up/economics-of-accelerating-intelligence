from monthly import *
from math import prod, lcm, log
from itertools import product

D=lcm(28,29,30,31)
def points(X,period,L,r):
    A,B=windows(period)
    s,i=[X[k] for k in OCC]
    y=tuple([int(D*s[m]) for m in B]+[int(D*i[m]) for m in A])
    def mix(d,seq,l,h):
        return tuple((r.denominator-r.numerator)*int(D*d[t-l])+r.numerator*int(D*d[t-h]) for t in seq)
    lags=range(L+1)
    active=(lags if r<1 else (0,),lags if r>0 else (0,),lags if r>0 else (0,))
    return {(c,j,k):mix(s,B,c,j)+mix(i,A,c,k)+mix(s,A,c,j)+mix(i,B,c,k)
            for c,j,k in product(*active)}

def ratio(v):
    return F(prod(v[:6]),prod(v[6:]))

def inv(P):
    return {key: v[6:]+v[:6] for key,v in P.items()}

def derivative(P):
    S=[sorted(set(k[h] for k in P)) for h in range(3)]
    while True:
        pol=[P[idx] for idx in product(*S)]
        lo=list(map(min,zip(*pol)))
        hi=list(map(max,zip(*pol)))
        change=False
        for h in range(3):
            base=[s[0] for s in S]
            vals=[]
            for g in S[h]:
                base[h]=g
                vals.append(P[tuple(base)])
            survivors=[]
            for g,x in zip(S[h],vals):
                keep=True
                for y in vals:
                    if x==y:
                        continue
                    delta=[(b-a)*(1 if j<6 else -1) for j,(a,b) in enumerate(zip(x,y))]
                    if sum(F(t, m if t<0 else n) for t,m,n in zip(delta,lo,hi))>=0:
                        keep=False
                        break
                if keep:
                    survivors.append(g)
            if len(survivors)<len(S[h]):
                assert survivors
                change=True
                S[h]=survivors
        if not change:
            return S

def certify(P):
    winner=max(P,key=lambda k:ratio(P[k]))
    p=P[winner]
    bound=max((sum(F(a,b) for a,b in zip(x[:6],p[:6]))/6)**6 * F(prod(p[6:]),prod(x[6:])) for x in P.values())
    return winner, float(bound-1)

if __name__=='__main__':
    series=data(source())
    for period in ['pre','main']:
        for L in [3,1,2,6]:
            for r in ([F(0),F('.25'),F('.5'),F('.75'),F(1)] if L==3 else [F(0),F(1)]):
                for side in [1,-1]:
                    rows=[]
                    for country in MARKETS:
                        p=points(series[country],period,L,r)
                        if side<0:
                            p=inv(p)
                        winner,b=certify(p)
                        reduced=derivative(p)
                        k=prod(map(len,reduced))
                        rows.append((country,winner,b,k,reduced,ratio(p[winner])))
                    print(period,L,str(r),side,'score',round(side*log(float(prod(x[-1] for x in rows)))/18,7),
                          'AMfails',[(m,round(b,9)) for m,w,b,k,r0,v in rows if b>0],
                          'derivFails',[(m,k) for m,w,b,k,r0,v in rows if k>1])
