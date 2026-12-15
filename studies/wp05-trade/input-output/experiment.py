"""Produce the annual open-economy counterfactuals and robustness tables."""
import argparse
from itertools import product
from math import fsum
from extract import ROOT, YEARS, put, render
from ledger import Accounts, Table, Shock, check, demand, dot
from certify import certificate, HEADER, D, S

SIGMA = (0,1,2,4,8,12)
FOREIGN = ("E","M","R")


def number(x):
    if x is None:
        return ""
    if isinstance(x,float):
        if abs(x) < 5e-14:
            x = 0.
        return f"{x:.12f}"
    return x


def table(rows):
    return render([[number(v) for v in row] for row in rows])


def total(vec, idx):
    return fsum(vec[i] for i in idx)


def blocks(t):
    return {
        "USA":t.US, "E":[t.D],"suppliers":t.US[1:],
        "USA_M":[t.US[1]],"USA_R":[t.US[2]],
        "foreign":[i for i in t.N if i not in t.US],
        **{"foreign_"+k:[i for i in t.N if i not in t.US and t.base.node[i][-1]==k]
           for k in FOREIGN},
        "covered":t.N
    }


def baselines(rows, key, s):
    t = s.table
    for lbl, idx in blocks(t).items():
        rows.append([t.base.year,key,lbl,
                     fsum(s.b[j] for j,i in enumerate(t.E) if i in idx),
                     total(s.x0, idx),
                     *[fsum(v[i]*s.x0[i] for i in idx) for v in (t.c,t.n,t.v,t.t,t.r,t.leak)]])


def fields(t, scope=None):
    u = blocks(t)
    if scope is not None:
        u = {k:u[k] for k in scope}
    return u


def signs(x,y):
    if min(abs(x),abs(y)) <= 1e-12:
        return "zero"
    return "opposite" if x*y<0 else "same"


def summary(year,key,s,sigma,eta,r):
    t = s.table
    j = t.E.index(t.D)
    return [year,key,s.a,s.tau,sigma,eta,s.p[t.D],r.P,r.q[j],
            r.q[j]*s.p[t.D]/r.receipts,r.receipts,fsum(r.dx),total(r.dx,t.US),
            *[total(v,idx) for v in (r.pay,r.emp,r.va) for idx in blocks(t).values()],
            r.tax,r.wedge,r.leak,(1.-s.tau)*r.saving,
            signs(total(r.pay,t.US),fsum(r.pay)),signs(total(r.emp,t.US),fsum(r.emp))]


def underlying(rows, decomp, s, sigma, before, r):
    t = s.table
    y = t.base.year
    for i,n in enumerate(t.base.node):
        j = t.E.index(i) if i in t.E else None
        havepay = t.base.pay[i] is not None
        haveemp = t.base.emp[i] is not None
        rows.append([y,sigma,n,s.p[i],s.b[j] if j is not None else 0.,
                     r.q[j] if j is not None else 0.,s.x0[i],r.dx[i],
                     s.x0[i]*t.c[i] if havepay else None, r.pay[i] if havepay else None,
                     s.x0[i]*t.n[i] if haveemp else None, r.emp[i] if haveemp else None,
                     t.v[i]*s.x0[i],r.va[i]])
    # Nested counterfactuals: fixed orders, budget expansion at constant mix,
    # then switching at a common expenditure. Include total US E supplier loops.
    j = t.E.index(t.D)
    for v,cut,d0,d1,key in [(t.c,s.h,before.pay,r.pay,"pay"), (t.n,s.ncut,before.emp,r.emp,"emp")]:
        for name,idx in blocks(t).items():
            rate = -fsum(cut[i]*s.x0[i] for i in idx)
            expansion = total(d0,idx)-rate
            switching = total(d1,idx)-total(d0,idx)
            direct = ((v[t.D]-cut[t.D])*r.q[j]-v[t.D]*s.b[j]) if t.D in idx else 0.
            check(abs(total(d1,idx)-rate-expansion-switching)<1e-10 and expansion>=-1e-11,
                  "order decomposition")
            decomp.append([y,sigma,key,name,rate,expansion,switching,total(d1,idx),
                           direct,total(d1,idx)-direct])


def omissions(rows, delete, s, sigma, r):
    t = s.table
    missing = [i for i,w in enumerate(t.base.pay) if w is None]
    pay = fsum(r.pay)
    # Sharp under independent 0<=ROW compensation<=VA, constant across states.
    low = pay + fsum(t.v[i]*min(0.,r.dx[i]) for i in missing)
    high = pay + fsum(t.v[i]*max(0.,r.dx[i]) for i in missing)
    for exclude in (False,True):
        omitted = [i for i in t.N if t.base.emp[i] is None or
                   (exclude and t.base.node[i].startswith("MAR_"))]
        emp = fsum(r.emp[i] for i in t.N if i not in omitted)
        pos = [r.dx[i] for i in omitted if r.dx[i]>0]
        neg = [r.dx[i] for i in omitted if r.dx[i]<0]
        support = (("mixed" if neg else "positive") if pos else ("negative" if neg else "zero"))
        adverse = -fsum(neg) if emp>0 else fsum(pos)
        M = abs(emp)/adverse if adverse else None
        if M is not None:
            check(abs(abs(emp)-adverse*M)<1e-10, "missing loading")
        rows.append([t.base.year,sigma,67 if exclude else 68,emp,len(omitted),len(pos),len(neg),
                     fsum(pos),fsum(neg),support,M,pay,low,high])
    for j in t.E:
        if j == t.D:
            continue
        idx = range(j,j+3)
        delete.append([t.base.year,sigma,t.base.node[j][:3],
                       None if t.base.pay[j] is None else pay-total(r.pay,idx),
                       None if t.base.emp[j] is None else fsum(r.emp)-total(r.emp,idx)])


def attribution(rows, s, sigma, r):
    t = s.table
    US = total(r.va,t.US)
    USmobile = US-total(r.pay,t.US)
    abroad = [i for i in t.N if i not in t.US and t.base.pay[i] is not None]
    rest = [i for i in t.N if t.base.pay[i] is None]
    foreign = total(r.va,abroad)-total(r.pay,abroad)
    f_low = foreign+fsum(min(0.,r.va[i]) for i in rest)
    f_high = foreign+fsum(max(0.,r.va[i]) for i in rest)
    for m in (0,.5,1):
        for outshare,inshare in product((0,.5,1),repeat=2):
            lo = US - m*outshare*USmobile + m*inshare*f_low
            hi = US - m*outshare*USmobile + m*inshare*f_high
            foreignVA = fsum(r.va)-US
            residual = foreignVA + m*outshare*USmobile - m*inshare*f_low
            check(lo <= hi+1e-13 and abs(lo+residual-fsum(r.va))<1e-10, "claims")
            rows.append([t.base.year,sigma,m,outshare,inshare,US,USmobile,f_low,f_high,
                         lo,hi,fsum(r.va)-hi,fsum(r.va)-lo])


def contracts(rows,s,sigma,rigid,r):
    t = s.table
    # Allocate half the initial budget to each schedule as a direct check.
    mix = s.compare([(a+b)/2 for a,b in zip(rigid.q,r.q)],None)
    for metric,u,v,w in (("pay",rigid.pay,r.pay,mix.pay),("emp",rigid.emp,r.emp,mix.emp)):
        for label,idx in fields(t,["USA","E","foreign","covered"]).items():
            fixed,open_,both = total(u,idx),total(v,idx),total(w,idx)
            check(abs(both-(fixed+open_)/2)<1e-10, "mix")
            root = open_/(open_-fixed) if open_*fixed<0 else None
            rows.append([t.base.year,sigma,metric,label,open_,fixed,both,root])


def capacity(t, s, sigma, K):
    """Clear US E capacity with a nonnegative unit rent.

    tau_eff describes the *net* price cut after scarcity payments, with
    commercial pass-through fixed at one. tau_eff=0 is the pre-shock price.
    """
    cap = K * s.x0[t.D]
    price_change = [p-1. for p in s.pE]
    def used(u):
        prices = [1.+u*d for d in price_change]
        q,_ = demand(t.b,prices,sigma,1.)
        return dot(t.LE[t.D],q)
    a,b = 0.,1.
    if K == 1:
        effective = 0.
    elif used(1.) <= cap:
        effective = 1.
    else:
        for _ in range(52):
            u = (a+b)/2
            if used(u) <= cap:
                a = u
            else:
                b = u
        effective = a
    scarce = Shock(t,tau=effective)
    r = scarce.equilibrium(sigma)
    rent = (1.-effective)*s.h[t.D]
    gap = cap - r.x[t.D]
    check(gap > -1e-10 and abs(gap*rent)<1e-10 and rent>=0., "capacity complementarity")
    return [t.base.year,sigma,K,effective,rent,rent*r.x[t.D],r.x[t.D]/s.x0[t.D],
            scarce.p[t.D],r.P,*[total(v,idx) for v in (r.pay,r.emp,r.va)
                               for idx in ([t.D],t.US,t.N)]]


def cases(t, origin_rows):
    s = Shock(t)
    yield "main",s,1.
    for a in (0.,.1,.4):
        yield "a"+str(int(100*a)),Shock(t,a=a),1.
    for tau in (0.,.5):
        yield "tau"+str(int(100*tau)),Shock(t,tau=tau),1.
    for eta in (0,2):
        yield "eta"+str(eta),s,eta
    yield "local",Shock(t,local_only=True),1.
    covered = [t.base.node[i][:3] for i in t.E if t.base.pay[i] is not None]
    yield "joint",Shock(t,origins=covered),1.
    for i,w in zip(t.E,t.b):
        c = t.base.node[i][:3]
        ok = w >= .01 and t.base.pay[i] is not None and t.base.emp[i] is not None
        origin_rows.append([t.base.year,c,t.base.gfcf[i],w,
                            int(t.base.pay[i] is not None),int(t.base.emp[i] is not None),int(ok)])
        if ok and i != t.D:
            yield "origin_"+c,Shock(t,origins=(c,)),1.
    for method in ("merged","balanced","local_rounds"):
        yield method,Shock(Table(t.base,method)),1.


def generate(years=YEARS, with_certificates=True):
    bases = [["year","case","block","b","x","pay","emp","va","tax","residual","leak"]]
    primary = [["year","case","a","tau","sigma","eta","p_USA_E","P","q_USA_E",
                "share_USA_E","spending","dX","dX_USA"]]
    decomp = [["year","sigma","metric","block","intensity","scale","switch","change",
               "US_E_final_only","remaining"]]
    missing = [["year","sigma","reporters","emp","missing_nodes","n_pos","n_neg","sum_pos",
                "sum_neg","support","intensity_to_tie","pay","pay_low","pay_high"]]
    delete = [["year","sigma","deleted","pay_others","emp_others"]]
    owner = [["year","sigma","mobile","foreign_share_US","US_share_abroad","dVA_US","dB_US",
              "dB_foreign_low","dB_foreign_high","claim_US_low","claim_US_high",
              "claim_foreign_low","claim_foreign_high"]]
    mixes = [["year","sigma","metric","block","open","fixed_mix","half","fixed_share_to_tie"]]
    cap = [["year","sigma","capacity_ratio","tau_eff","unit_rent","rent","US_E_ratio","p_USA_E",
            "P",*[v+"_"+b for v in ("pay","emp","va") for b in ("E","USA","covered")]]]
    origins = [["year","origin","gfcf_usd100","weight","pay","emp","individual_case"]]
    roots = [HEADER]
    audit = [["year","method","max_column_sum","max_abs_residual_rate","max_price_1",
              "max_closure_below_1e_10","integer_radius","scale","ticks_per_unit"]]
    files={}
    for y in years:
        t=Table(Accounts.load(y))
        if len(primary[0])==13:
            primary[0]+=[v+"_"+b for v in ("pay","emp","va") for b in blocks(t)]
            primary[0]+=["tax","residual","leak","retained","pay_signs","emp_signs"]
        nodes = [["year","sigma","node","p","b","q","x0","dX","pay0","pay","emp0","emp","va0","va"]]
        if with_certificates:
            c,err=certificate(t)
            roots+=c
        for key,s,eta in cases(t,origins):
            baselines(bases,key,s)
            if key=="main":
                rigid=s.equilibrium(0)
            worst=0.
            for k in SIGMA:
                r=s.equilibrium(k,eta)
                worst=max(worst,r.error)
                primary.append(summary(y,key,s,k,eta,r))
                if key=="main":
                    underlying(nodes,decomp,s,k,rigid,r)
                    omissions(missing,delete,s,k,r)
                    attribution(owner,s,k,r)
                    contracts(mixes,s,k,rigid,r)
                    for K in (1.,1.1,1.25):
                        cap.append(capacity(t,s,k,K))
            if key in ("main","local_rounds","merged","balanced"):
                audit.append([y,key,s.table.norm,max(map(abs,s.table.r)),max(s.p),
                              int(worst<1e-10),err if key=="main" and with_certificates else None,
                              str(S) if key=="main" else None,D if key=="main" else None])
        files[f"nodes_{y}.csv"]=table(nodes)
    rows = {"baseline":bases,"scenarios":primary,"channels":decomp,
            "omissions":missing,"delete":delete,"claims":owner,"contracts":mixes,
            "capacity":cap,"origins":origins,"checks":audit}
    if with_certificates:
        rows["certificate"]=roots
    files.update({name+".csv":table(content) for name,content in rows.items()})
    return files


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    p.add_argument("--quick",action="store_true",help="2022 only, skip interval certificates and comparison")
    opts=p.parse_args()
    check(not (opts.write and opts.quick), "quick is a read-only diagnostic")
    if opts.quick:
        t=Table(Accounts.load(2022))
        s=Shock(t)
        for k in SIGMA:
            d=s.equilibrium(k)
            print(k,*(number(v) for v in (d.P,total(d.pay,t.US),fsum(d.pay),
                                           total(d.emp,t.US),fsum(d.emp))))
    else:
        files=generate()
        put(files,ROOT/"results",opts.write)
        print("wrote" if opts.write else "reproduced",len(files),"IO tables")
