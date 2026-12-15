"""Exploratory checks defined separately in audit-extension.md."""
from math import comb, fsum
from processes import add_terms
from processes import (TOL,backward,block,check,deterministic,dot,gap,pool,
                       qstr,quarter,same,step,weights)
from experiment import rb,sub


def polynomial(lives,d,f):
    w=weights(d,f)
    return (0.,)+tuple(3*dot(w,v) for v in list(zip(*(x.surv for x in lives)))[1:])


def bernstein(c):
    n=len(c)-1
    return tuple(fsum(c[j]*comb(i,j)/comb(n,j) for j in range(i+1))
                 for i in range(n+1))


def split(b,x):
    lo,hi=[b[0]],[b[-1]]
    while len(b)>1:
        b=tuple((1-x)*a+x*z for a,z in zip(b,b[1:]))
        lo.append(b[0])
        hi.append(b[-1])
    return tuple(lo),tuple(hi[::-1])


def range_poly(c,eta):
    """de Casteljau subdivision limits and evaluated witnesses."""
    b=split(bernstein(c),1-eta)[1]
    def run(b):
        if min(b[0],b[-1])-min(b) < 3e-12 and max(b)-max(b[0],b[-1]) < 3e-12:
            return min(b),min(b[0],b[-1]),max(b[0],b[-1]),max(b)
        a,d=split(b,.5)
        l,r=run(a),run(d)
        return tuple(combine(x,y) for x,y,combine in zip(l,r,(min,min,max,max)))
    return run(b)


def common_check(out):
    for row in out.pop("_polynomial"):
        c=row.pop("coeff")
        for eta in (.01,.05,.10,1.):
            lo,l,h,hi=range_poly(c,eta)
            check(lo<=l+TOL and h<=hi+TOL and l-lo<TOL and hi-h<TOL)
            out["common_"+row["country"]].append(dict(**row,eta=eta,low=lo,
                observed_min=l,observed_max=h,high=hi))


def local(g,m):
    return add_terms(dot(a,b) for a,b in zip(g,m))


def partial(seq,w,j):
    """Base and gradient at one free transition j, conditional on all others."""
    g=[[0.]*3 for _ in range(3)]
    base=0.
    for i,c in enumerate(w):
        x=(1.,0.,0.)
        total=1.
        for z in range(i,i+19):
            if z==j:
                future=backward(seq[j+1:i+19]) if j<i+18 else (1.,)*3
                for r in range(3):
                    for q in range(3):
                        g[r][q]+=c*x[r]*future[q]
                break
            x=step(x,seq[z])
            total+=add_terms(x)
        base+=c*total
    return base,g


def historical(out,full):
    """All earlier 39-status spans, both unknown dates enumerated jointly."""
    path=rb(full)
    alpha=weights(20,4)
    choices=deterministic(3)
    for b in range(min(path)-1,max(path)-38+1):
        unknown=[t for t in range(b+1,b+39) if t not in path]
        check(1<=len(unknown)<=2)
        j=unknown[-1]-b-1
        placeholder=choices[0]
        seq=[path.get(t,placeholder) for t in range(b+1,b+39)]
        lo,hi=float("inf"),-float("inf")
        for h,a in enumerate(choices if len(unknown)==2 else [placeholder]):
            if len(unknown)==2:
                seq[unknown[0]-b-1]=a
            base,g=partial(seq,alpha,j)
            for m,v in enumerate(choices):
                score=base+local(g,v)
                if score<lo:
                    lo,lp=score,(h,m) if len(unknown)==2 else (m,)
                if score>hi:
                    hi,hp=score,(h,m) if len(unknown)==2 else (m,)
        for z,plan in ((lo,lp),(hi,hp)):
            for t,index in zip(unknown,plan):
                seq[t-b-1]=choices[index]
            same(gap(seq,alpha,20),z)
        out["historical"].append(dict(start=qstr(b),end=qstr(b+38),
            missing=" ".join(map(qstr,unknown)),low=lo,high=hi,
            path_low=" ".join(map(str,lp)),path_high=" ".join(map(str,hp))))


def prospective_stress(out,full):
    p=rb(full)
    last=quarter("2024Q4")
    w=weights(20,4)
    for b in (quarter("2016Q1"),quarter("2016Q2")):
        future=38-(last-b)
        zero=deterministic(3)[0]
        stay=((1.,0.,0.),(0.,1.,0.),(0.,0.,1.))
        x=sub(p,b,last-b)
        for i in range(17):
            coef=weights(20,4,i)
            # With late fast dates some affected cohorts have positive weight.
            # The two completions then are simply two witnesses.
            no=gap(x+(zero,)*future,coef,20)
            yes=gap(x+(stay,)*future,coef,20)
            out["future_shifts"].append(dict(start=qstr(b),offset=i,
                all_E=no,no_E=yes,sharp=int(i+3+19<=last-b)))
        for h in ["U_exit","full","entry",0.,.25,.50,.75,1.]:
            if h=="U_exit":
                seq=[((v[0][0],),) for v in x]
            elif h=="full":
                seq=x
            elif h=="entry":
                seq=[block(pool(full[t],full[t-1][1][2]/add_terms(full[t-1][1][2:])
                           if t>b+1 else 0)) for t in range(b+1,last+1)]
            else:
                seq=[block(pool(full[t],h)) for t in range(b+1,last+1)]
            n=len(seq[0])
            end=deterministic(n)[0]
            persist=tuple(tuple(int(j==l) for j in range(n)) for l in range(n))
            low=gap(tuple(seq)+(persist,)*future,w,20)
            high=gap(tuple(seq)+(end,)*future,w,20)
            out["future_models"].append(dict(start=qstr(b),model=h,low=low,high=high))
        scores={}
        for label,tail in (("survive",stay),("absorb",zero)):
            seq=x+(tail,)*future
            z=gap(seq,w,20)
            for t in range(b+1,last+1):
                j=t-b-1
                base,g=partial(seq,w,j)
                same(base+local(g,seq[j]),z)
                alt=[(base+local(g,p[q]),qstr(q)) for q in p
                     if q>=quarter("2016Q2") and q%4==t%4]
                low,lp=min(alt)
                high,hp=max(alt)
                same(gap(seq[:j]+(p[quarter(lp)],)+seq[j+1:],w,20),low)
                arbitrary_lo=base+add_terms(min(min(r),0.) for r in g)
                arbitrary_hi=base+add_terms(max(max(r),0.) for r in g)
                check(arbitrary_lo<=low+TOL and arbitrary_hi>=high-TOL)
                if label=="survive":
                    scores[t]=dict(start=qstr(b),date=qstr(t),same_low=low,
                                   replacement_low=lp,free_low=arbitrary_lo)
                else:
                    out["leave_date"].append(dict(**scores[t],same_high=high,
                                              replacement_high=hp,free_high=arbitrary_hi))
