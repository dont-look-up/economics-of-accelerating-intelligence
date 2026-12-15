"""Window construction, timing comparisons, sparse reports and prospective checks."""
from collections import defaultdict
from itertools import product
from math import fsum
from statistics import mean

from processes import add_terms
from processes import (DESIGNS,TOL,backward,block,check,clock,contrasts,deterministic,
                       direction,dot,gap,hidden,life,mixture_row,mstr,mul,pool,
                       qstr,quarter,quarterly,release_shift,same,starts,step,
                       table_stats,weights,wtblocks)
from bounds import mask, rounding
from surveys import src


def tag(design):
    return "_".join(map(str,design))


def rb(d):
    return {t:block(p) for t,p in d.items()}


def sub(path, b, width):
    return tuple(path[x] for x in range(b+1,b+width+1))


def windows(out, country, path, dsg, candidates, nu=1, scheme="main"):
    d,f,k = dsg
    L = {}
    for b in candidates:
        for t in range(b,b+d):
            if t not in L:
                L[t] = life(path,t,k,nu)
        lives = [L[t] for t in range(b,b+d)]
        s, z, g, positions = contrasts(lives,f)
        end = b+d+k-2
        period = ("pre" if end < quarter("2020Q1") else
                  "post" if b >= quarter("2022Q1") else "touch")
        base = dict(country=country,design=tag(dsg),model=scheme,start=qstr(b),
                    end=qstr(end),era=period)
        out["windows" if scheme=="main" else "counter"].append(
            dict(**base,**table_stats(s,z,g)))
        if scheme == "main":
            out["shifts_"+tag(dsg)].append(dict(**base,**{
                f"offset_{j}":w.wait-s.wait for j,w in positions.items()}))
        yield b, lives, (s,z,g)


def uncertainty(out,country,dsg,b,lives,seq,bx=None,precision="nominal",
                known=None,emp_eta=None):
    d,f,k = dsg
    base = dict(country=country,design=tag(dsg),start=qstr(b))
    if bx:
        out["rounding"].append(dict(**base,precision=precision,
            **rounding(seq,bx,d,f,k)))
    if precision != "nominal":
        return
    from checks import polynomial
    out["_polynomial"].append(dict(**base,coeff=polynomial(lives,d,f)))
    coeff = weights(d,f)
    for eta in [0.,.01,.05,.10,1.]+([emp_eta] if emp_eta is not None else []):
        low,high,early,late = hidden(lives, coeff, eta)
        if eta == 0:
            same(early,late)
            same(high-low,2*fsum(abs(x) for x in coeff))
        if known and eta + TOL >= emp_eta:
            for v, test in zip(lives,known):
                z = hidden([v], [1], eta)
                check(z[0]-TOL <= test.wait <= z[1]+TOL)
            actual = dot(coeff, [x.wait for x in known])
            check(low-TOL <= actual <= high+TOL)
        out["hidden_"+country].append(dict(**base,eta=eta,flex_low=low,
             flex_high=high,early_common=early,late_common=late))


def empirical_eta(a,b):
    return max(1-x/y for r,s in zip(a,b) for x,y in zip(r,s) if y>0)


def us_experiment(out,monthly,ref):
    m = rb(monthly)
    r = quarterly(monthly,True)
    full = quarterly(monthly,False)
    q = rb(full)
    jan = min(monthly)//3
    for t in sorted(q):
        check(all(0 <= a <= b+TOL for v,w in zip(r[t],q[t]) for a,b in zip(v,w)))
        if t > jan:
            out["us_missing"].append(dict(period=qstr(t),
                u_joint=add_terms(q[t][0])-add_terms(r[t][0]),n_joint=add_terms(q[t][1])-add_terms(r[t][1]),
                u_cond=1-add_terms(r[t][0])/add_terms(q[t][0]),n_cond=1-add_terms(r[t][1])/add_terms(q[t][1]),
                eta=empirical_eta(r[t],q[t])))
    for dsg in DESIGNS:
        d,f,k = dsg
        M = {b:life(m,b,3*k) for b in range(min(m),max(m)-3*k+2)}
        R = {b:life(r,b,k) for b in range(jan,max(r)-k+2)}
        Q = {b:life(q,b,k) for b in range(jan,max(q)-k+2)}
        allb = [b for b in starts(q,dsg) if b >= jan]
        for b in allb:
            end = b+d+k-2
            ql = [Q[b+i] for i in range(d)]
            sq,zq,gq,_ = contrasts(ql,f)
            common = 3*end+4 <= max(monthly)
            out["us_endpoint"].append(dict(design=tag(dsg),start=qstr(b),
                end=qstr(end),common=int(common),**table_stats(sq,zq,gq)))
            if not common:
                continue
            base = dict(design=tag(dsg),start=qstr(b),first=mstr(3*b),
                final=mstr(3*end+4),split="early" if 3*end+4<2012*12
                else ("late" if b>=2012*4 else "cross"),
                covid=int(3*end+4>=2020*12+2 and b<2022*4))
            ml = [M[3*b+i] for i in range(3*d)]
            al = ml[2::3]
            rl = [R[b+i] for i in range(d)]
            eta = max(empirical_eta(r[t],q[t]) for t in range(b+1,end+1))
            vals = {}
            for name,l,scale,width,step_ in (("M",ml,1,3*f,1),("A",al,1,f,3),
                                             ("R",rl,3,f,1),("Q",ql,3,f,1)):
                s,z,g,_ = contrasts(l,width,step_,3 if name=="M" else 1)
                vals[name] = g.wait*scale
                out["us_"+tag(dsg)].append(dict(**base,method=name,months_per_obs=scale,
                                                   **table_stats(s,z,g)))
                out["us_offsets_"+tag(dsg)].append(dict(start=qstr(b),method=name,
                    **{f"offset_{j}":x for j,x in enumerate(release_shift(l,width,scale))}))
                if name=="M" and dsg == DESIGNS[0]:
                    row = ref[mstr(3*b)]
                    for suffix,key in (("wait","wait"),("unemployed","u"),
                            ("inactive","n"),("last","last"),("peak","peak"),
                            ("at60","at"),("through60","through")):
                        for label,stats in zip(("slow","fast","gap"),(s,z,g)):
                            same(float(row[label+"_"+suffix]), getattr(stats,key))
                    for label,stats in zip(("slow","fast","gap"),(s,z,g)):
                        same(float(row["exit_as_job_"+label]), stats.exit)
            for a,x,y in zip(al,rl,ql):
                check(a.wait-TOL <= 3*x.wait <= a.wait+2+TOL)
                check(3*x.wait <= 3*y.wait+TOL)
                for u,v in zip(a.surv[::3],x.surv):
                    same(u,v)
            x,y,z,w = [vals[a] for a in "MARQ"]
            out["us_bridge"].append(dict(**base,**vals,release=y-x,roundup=z-y,
                omit=w-z,total=w-x,eta=eta,
                omit_level_fast=3*mean(y.wait-x.wait for y,x in
                    list(zip(ql,rl))[(d-f)//2:(d+f)//2]),
                omit_level_slow=3*mean(y.wait-x.wait for y,x in zip(ql,rl))))
            same((y-x)+(z-y)+(w-z),w-x)
            uncertainty(out,"US",dsg,b,ql,None,known=al,emp_eta=eta)
    return full


def eu_experiment(out,full,bx,lit,us):
    path=rb(full)
    for dsg in DESIGNS:
        d,f,k = dsg
        bs = starts(path,dsg)
        for key,eligible in [("main",bs),
                            ("no2021rows",[b for b in bs if b+1>=quarter("2022Q1")]),
                            ("no2021statuses",[b for b in bs if b>=quarter("2022Q1")]),
                            ("USmatched",[b for b in bs if b+d+k-2<=max(us)])]:
            out["support"].append(dict(country="EU",design=tag(dsg),
                sample=key,windows=len(eligible)))
        for b,L,(s,z,g) in windows(out,"EU",path,dsg,bs):
            a = d+k-2
            for precision,sets in (("nominal",bx),("literal",lit)):
                uncertainty(out,"EU",dsg,b,L,sub(path,b,a),sub(sets,b,a),precision)
            if b+a<=max(us):
                control=[life(rb(us),t,k) for t in range(b,b+d)]
                su,zu,gu,_ = contrasts(control,f)
                out["matched"].append(dict(pair="EU_US",design=tag(dsg),
                    start=qstr(b),gap=g.wait,us_gap=gu.wait,peak=g.peak,
                    us_peak=gu.peak,opposite=int(direction(g.wait)*direction(gu.wait)<0)))


def duration_problem(out,full,dr):
    # The repeated L row is treated first literally, then removed or bounded.
    suspect = quarter("2021Q2")
    check(dr[suspect]["L"] == dr[quarter("2020Q2")]["L"])
    check([r["period"] for r in out["za_duration"] if not r["consistent"]]==["2021Q2"])
    for h,restart in product((3,4,5),(0,1)):
        path={t:clock(full[t],dr[t],h,restart) for t in dr}
        for dsg in DESIGNS:
            d,f,k = dsg
            ids = starts(path,dsg)
            if not ids:
                continue
            label=f"age{h}_"+("restart" if restart else "long")
            for b,L,(s,z,g) in windows(out,"ZA",path,dsg,ids,h+1,label):
                width=d+k-2
                touched=b<suspect<=b+width
                exact=[g.wait]
                relaxed=[g.wait]
                if touched:
                    a=full[suspect][1]
                    sr=dr[suspect]["S"]
                    # At centre levels L=A+t(A-S), t=short/long odds.
                    upper=min(x/(y-x) for x,y in zip(a,sr) if y>x)
                    rows=[a,tuple(max(0,x+upper*(x-y)) for x,y in zip(a,sr))]
                    vertices=[tuple(float(i==j) for i in range(4)) for j in range(4)]

                    def altered(r):
                        alternative=clock(full[suspect],{"S":sr,"L":r},h,restart)
                        seq=list(sub(path,b,width))
                        seq[suspect-b-1]=alternative
                        return gap(seq,weights(d,f),k)
                    exact=list(map(altered,rows))
                    relaxed=list(map(altered,vertices))
                out["duration_bounds"].append(dict(design=tag(dsg),model=label,
                    start=qstr(b),fault=int(touched),literal=g.wait,
                    compatible_low=min(exact),compatible_high=max(exact),
                    unrestricted_low=min(relaxed),unrestricted_high=max(relaxed)))


def za_experiment(out,full,bx,editions,dr,us):
    path = rb(full)
    fig={quarter(r["period"]):tuple(float(r[c]) for c in ("ue","de","re"))
         for r in src("za-figure")}
    discrepancies=[(t,j) for t in fig for j in range(3)
                    if abs(100*full[t][1+j][0]-fig[t][j])>.05+TOL]
    check(discrepancies==[(quarter("2024Q4"),2)])
    check([r["period"] for r in out["za_q4"] if r["d_share_lo"]==""]==["2024Q4"])
    for t in sorted(full):
        if t-1 in full:
            q=block(mul(full[t-1],full[t]))
            r=mul(path[t-1],path[t])
            result={"period":qstr(t)}
            for i,name in enumerate("udr"):
                result[name+"_miss"]=add_terms(q[i])-add_terms(r[i])
                result[name+"_cond"]=1-add_terms(r[i])/add_terms(q[i])
                same(result[name+"_miss"],full[t-1][i+1][0]*add_terms(full[t][0][1:]))
            out["za_middle"].append(result)
    for dsg in DESIGNS:
        d,f,k=dsg
        a=d+k-2
        bs=starts(path,dsg)
        match={qstr(b) for b in bs if b+a<=max(us)}
        for label,ids in [("main",bs),("USmatched",match)]+[
            (str(y),[b for b in bs if set(range(b+1,b+a+1))<=available])
                for y,available in editions.items()]:
            out["support"].append(dict(country="ZA",design=tag(dsg),
                sample=label,windows=len(ids)))
        for b,L,(s,z,g) in windows(out,"ZA",path,dsg,bs):
            seq=sub(path,b,a)
            uncertainty(out,"ZA",dsg,b,L,seq,sub(bx,b,a))
            control=[life(rb(us),t,k) for t in range(b,b+d)]
            su,zu,gu,_ = contrasts(control,f)
            out["matched"].append(dict(pair="ZA_US",design=tag(dsg),
                start=qstr(b),gap=g.wait,us_gap=gu.wait,peak=g.peak,
                us_peak=gu.peak,opposite=int(direction(g.wait)*direction(gu.wait)<0)))
            if b+a==quarter("2024Q4"):
                def substitute(new):
                    last=seq[-1][:2]+(new[1:],)
                    return gap(seq[:-1]+(last,),weights(d,f),k)
                uncon=[substitute(tuple(int(i==j) for i in range(4))) for j in range(4)]
                # Hypothetical stock N rates and D rates, R-to-E as in Fig 2.1.
                n=next(v for v in src("za-q4") if v["period"]=="2024Q4")
                dest=full[b+a][2]
                e=fig[b+a][2]/100
                alpha=(float(n["n_e"])/100-e)/(dest[0]-e)
                u=(float(n["n_u"])/100-alpha*dest[1])/(1-alpha)
                anchored=[substitute((e,u,x,1-e-u-x)) for x in (0,1-e-u)]
                out["za_conflict"].append(dict(design=tag(dsg),start=qstr(b),
                    literal=g.wait,approx_share=alpha,implied_ru=u,
                    anchored_lo=min(anchored),anchored_hi=max(anchored),
                    arbitrary_lo=min(uncon),arbitrary_hi=max(uncon)))
        for h in (0.,.25,.5,.75,1.,"entry"):
            p={t:pool(a,h if h!="entry" else a[1][2]/add_terms(a[1][2:])) for t,a in full.items()}
            # The observed share at t sets the composition on ENTRY to N at t.
            # For the N origin of the transition t-1 -> t use the preceding
            # transition's entry share. At a gap the first origin is always U.
            if h=="entry":
                p={t:pool(a,full[t-1][1][2]/add_terms(full[t-1][1][2:])
                            if t-1 in full else 0.) for t,a in full.items()}
            for _ in windows(out,"ZA",rb(p),dsg,bs,scheme=f"pool{h}"):
                pass
    duration_problem(out,full,dr)


def raw_range(obs,library):
    """Marginal display failure in any nonemployment-origin cell, including E."""
    def cells(x):
        return tuple(c for v in x for c in (1-add_terms(v),)+v)
    mins,maxs=zip(*[(min(z),max(z)) for z in zip(*map(cells,library))])
    diffs=[max(lo-z,z-hi,0.) for lo,hi,z in zip(mins,maxs,cells(obs))]
    return add_terms(v>TOL for v in diffs),max(diffs)


def sparse_one(out, label, b, full, truth, unlimited=True):
    coeff=weights(20,4)
    observed=tuple(t%4==3 for t in range(b+1,b+23))
    series=tuple(block(full[t]) if v else None for t,v in enumerate(observed,b+1))
    lib=tuple(x for x in series if x is not None)
    base=dict(source=label,start=qstr(b))
    def line(kind,ans):
        low,lo,high,hi=ans
        out["mask_paths"].append(dict(**base,rule=kind,low=low,high=high,
            min_path=" ".join(map(str,lo)),max_path=" ".join(map(str,hi))))
    limits=mask(series,observed,lib,max_changes=3)
    constants=[]
    for j,v in enumerate(lib):
        w=gap(tuple(x if x else v for x in series),coeff,4)
        constants.append(w)
        out["mask_fixed"].append(dict(**base,index=j,gap=w))
    same(min(constants),limits[0][0])
    same(max(constants),limits[0][2])
    for j,a in limits.items():
        line("switch"+str(j),a)
    lower,lp,upper,hp=free=mask(series,observed,lib)
    line("library",free)
    prev_l,prev_h=limits[3][0],limits[3][2]
    check(lower<=prev_l+TOL and upper>=prev_h-TOL)
    if unlimited:
        allrows=mask(series,observed,deterministic(len(lib[0])))
        check(allrows[0]<=lower+TOL and allrows[2]>=upper-TOL)
        line("all",allrows)
    if truth:
        seq=sub(rb(full),b,22)
        actual=gap(seq,coeff,4)
        flags=[raw_range(v,lib) for v,h in zip(seq,observed) if not h]
        out["mask_score"].append(dict(**base,anchors=len(lib),
            failed_dates=add_terms(z>0 for z,_ in flags),failed_cells=add_terms(z for z,_ in flags),
            max_failure=max(v for _,v in flags),actual=actual,low=lower,high=upper,
            in_library_interval=int(lower-TOL<=actual<=upper+TOL),
            in_fixed_envelope=int(min(constants)-TOL<=actual<=max(constants)+TOL),
            matched_fixed_signs=add_terms(direction(x)==direction(actual) for x in constants)))
        if unlimited:
            check(allrows[0]-TOL<=actual<=allrows[2]+TOL)


def sparse_experiment(out, us, eu, za, variants):
    for name,v in variants.items():
        sparse_one(out,"ZA3_"+name,quarter("2019Q2"),v,False,True)
    for label, full, initial in (("US",us,quarter("1995Q1")),
                                ("EU",eu,quarter("2021Q1")),
                                ("ZA4",za,quarter("2019Q2"))):
        bs=[b for b in starts(full,(20,4,4)) if b%4==1 and b>=initial]
        out["support"].append(dict(country=label,design="20_4_4",sample="Q4mask",
                                   windows=len(bs)))
        for b in bs:
            sparse_one(out,label,b,full,True)
    # Additional five-anchor check, distinct from the six-anchor comparison.
    sparse_one(out,"EU5",quarter("2021Q1"),eu,True)


def future_paths(full):
    last = quarter("2024Q4")
    p = [full[t] for t in range(last-3,last+1)]
    average = tuple(mixture_row(col) for col in zip(*p))
    return {"last":[p[-1]]*4, "seasonal":p, "mean":[average]*4}


def future_metrics(x):
    w = wtblocks(x,20)
    return dict(slow=mean(w), fast=mean(w[8:12]), gap=dot(weights(20,4),w))


def prospective(out, full):
    last=quarter("2024Q4")
    past=rb(full)
    lib=list(sub(past,last-4,4))
    end=tuple((0.,0.,0.) for _ in range(3))
    stay=tuple(tuple(int(i==j) for i in range(3)) for j in range(3))
    for b in (quarter("2016Q1"),quarter("2016Q2")):
        pastseq=sub(past,b,last-b)
        count=38-len(pastseq)
        check(count in (3,4))
        check(last-b>=11+19)
        # A direct product implementation on the affected final cohorts.
        coeff=weights(20,4)
        first=len(pastseq)-18
        base=dot(coeff[:first],wtblocks(pastseq,20))
        state=[]
        for i in range(first,20):
            x=(1.,0.,0.)
            wait=1.
            for a in pastseq[i:]:
                x=step(x,a)
                wait+=add_terms(x)
            state.append((coeff[i],wait,x))
        def score(extension):
            v=base
            for j,(c,w,x) in enumerate(state):
                for a in extension[:j+1]:
                    x=step(x,a)
                    w+=add_terms(x)
                v+=c*w
            return v
        hi=score([end]*count)
        lo=score([stay]*count)
        paths=[(score([lib[j] for j in ix]),"".join(str(i+1) for i in ix))
               for ix in product(range(4),repeat=count)]
        l,lp=min(paths)
        h,hp=max(paths)
        check(lo<=l+TOL and hi>=h-TOL)
        for v,ext in [(hi,[end]*count),(lo,[stay]*count),
                      (l,[lib[int(j)-1] for j in lp]),(h,[lib[int(j)-1] for j in hp])]:
            same(v,future_metrics(pastseq+tuple(ext))["gap"])
        out["future_bounds"].append(dict(start=qstr(b),end=qstr(b+38),missing=count,
            low=lo,high=hi,restrict_low=l,restrict_high=h,low_path=lp,high_path=hp))
        for label,p in future_paths(full).items():
            ext=tuple(map(block,p[:count]))
            stats=future_metrics(pastseq+ext)
            same(stats["gap"],score(ext))
            check(l-TOL<=stats["gap"]<=h+TOL)
            out["future_forecast"].append(dict(start=qstr(b),rule=label,**stats))
        # Additional audit. Holding no 2024Q4 R row fixed and imposing no
        # post-2024 support, take all four vertices for the disputed row.
        alternative=[]
        for j in range(4):
            r=tuple(int(j==i) for i in range(1,4))
            seq=pastseq[:-1]+(pastseq[-1][:2]+(r,),)
            alternative.extend(future_metrics(seq+tuple([v]*count))["gap"]
                               for v in (stay,end))
        out["future_bounds"][-1].update(unknown_r_lo=min(alternative),
                                        unknown_r_hi=max(alternative))
