"""Exploratory paired technologies, nested demand and foreign share reassignment."""
import argparse
from math import fsum, log
from extract import ROOT, YEARS, put
from experiment import SIGMA, table, total
from allocation import end
from ledger import Accounts, Table, Shock, check, dot, demand, read_csv


def input_pairs(t):
    """Rank-one intermediate changes matched to a retained-margin equilibrium."""
    T=t.D
    row=t.L[T]
    year=t.base.year
    for label in ("foreign","domestic","foreign_E"):
        if label=="foreign":
            enabled=[i for i in t.N if i not in t.US]
        elif label=="domestic":
            enabled=t.US
        else:
            enabled=[i for i in t.E if i!=T]
        weights=[t.base.Z[i][T] if i in enabled else 0 for i in t.N]
        check(sum(weights)>0,"empty bundle")
        m=[v/sum(weights) for v in weights]
        mu=dot(row,m)
        lm=[dot(r,m) for r in t.L]
        for tau in (0.,.25,.5,.75,1.):
            s=Shock(t,tau=tau)
            h=s.h[T]
            rho=(1.-tau)/(1.-tau*h*mu)
            den=1.-rho*h*mu
            check(den>0 and 0.<=rho<=1.,"rank-one domain")
            # Compare two independently written expressions for prices.
            p=[1.-(1.-rho)*h*y/den for y in row]
            bill=rho*h*dot(m,p)
            check(max(abs(v-w) for v,w in zip(p,s.p))<1e-12 and
                  abs(bill-(1.-tau)*h)<1e-12,"price equivalence")
            gap=max(abs(p[j]-dot(col,p)-t.v[j]-t.t[j]-t.r[j]+s.h[j]-(bill if j==T else 0.))
                    for j,col in enumerate(zip(*t.A)))
            check(gap<1e-11,"new unit costs")
            for sigma in SIGMA:
                a=s.equilibrium(sigma)
                y=[z+rho*h*a.x[T]*d/den for z,d in zip(a.x,lm)]
                q=dict(zip(t.E,a.q))
                err=max(abs(y[i]-dot(t.A[i],y)-rho*h*m[i]*y[T]-q.get(i,0.))
                        for i in t.N)
                dy=[u-v for u,v in zip(y,s.x0)]
                va=[v*k-z*c for v,k,z,c in zip(t.v,dy,s.h,y)]
                pay=[v*k-z*c for v,k,z,c in zip(t.c,dy,s.h,y)]
                emp=[v*k-z*c for v,k,z,c in zip(t.n,dy,s.ncut,y)]
                check(err<1e-10 and abs(fsum(va)+dot(t.t,dy)+dot(t.r,dy))<1e-10,"pair closure")
                check(min(v-w for v,w in zip(pay,a.pay))>-1e-11 and
                      min(v-w for v,w in zip(emp,a.emp))>-1e-11,"negative extra labor")
                # r_case is change under margin retention. i_case is change
                # under additional intermediates with identical demand.
                values=[total(u,idx) for idx in (t.US,t.N)
                        for u in (a.pay,pay,a.emp,emp,a.va,va)]
                # Additional diagnostic, no changes to the original subtotal.
                omitted=[i for i in t.N if t.base.emp[i] is None or t.base.node[i].startswith("MAR_")]
                kept=[i for i in t.N if i not in omitted]
                for change,bill_change in ((a.dx,a.emp),(dy,emp)):
                    values.extend([total(bill_change,kept),
                                   fsum(max(0.,change[i]) for i in omitted),
                                   fsum(min(0.,change[i]) for i in omitted)])
                yield [year,label,sigma,tau,rho,mu,den,p[T],a.P,1.-a.q[t.E.index(T)]*p[T],
                       bill,y[T]*bill,a.x[T],y[T],*values]


def content(s,metric,block):
    t=s.table
    keep={"USA":t.US,"covered":t.N,"ex_MAR":[i for i in t.N
                                           if not t.base.node[i].startswith("MAR_")]}[block]
    rate,cut=(t.c,s.h) if metric=="pay" else (t.n,s.ncut)
    old=fsum(rate[i]*s.x0[i] for i in keep)
    # Post-change labor requirement per dollar *spent* at each E origin.
    multipliers=[fsum((rate[i]-cut[i])*t.L[i][j] for i in keep)/s.p[j] for j in t.E]
    return old,multipliers


def nested(s,upper,lower):
    """Nested conditional US and imported CES, eta=1."""
    t=s.table
    j=t.E.index(t.D)
    imports=[i for i,b in enumerate(s.b) if i!=j and b>0.]
    mu=s.b[j]
    quantity,pf=demand([s.b[i]/(1.-mu) for i in imports],
                       [s.pE[i] for i in imports],lower,1.)
    weights=[s.pE[i]*v for i,v in zip(imports,quantity)]
    upper_q,p=demand([mu,1.-mu],[s.pE[j],pf],upper,1.)
    d=upper_q[0]*s.pE[j]
    q=[0.]*len(s.b)
    q[j]=upper_q[0]
    for i,v in zip(imports,quantity):
        q[i]=(1.-d)*v
    check(abs(dot(q,s.pE)-1.)<1e-12 and abs(fsum(weights)-1.)<1e-12,"nested expenditure")
    if upper==lower:
        old,p0=demand(s.b,s.pE,upper,1.)
        check(abs(p0-p)<1e-12 and max(abs(x-y) for x,y in zip(q,old))<1e-12,
              "nested collapse")
    return j,imports,d,weights,p,pf


def frontier(multipliers,weights,delta):
    """Minimum foreign-budget total variation to an exact tie, if possible."""
    sign=1 if delta>0 else -1
    values=[sign*m for m in multipliers]
    target=min(range(len(values)),key=values.__getitem__)
    size=abs(delta)
    change=0.
    if dot(values,weights)-values[target] < size-1e-12:
        return None,None
    achieved=list(weights)
    for i in sorted(range(len(values)),key=values.__getitem__,reverse=True):
        slope=values[i]-values[target]
        if slope<=0. or size<=1e-15:
            break
        move=min(weights[i],size/slope)
        achieved[i]-=move
        achieved[target]+=move
        size-=slope*move
        change+=move
    check(abs(size)<1e-11 and abs(fsum(achieved)-1.)<1e-12 and min(achieved)>=0. and
          abs(dot(achieved,multipliers)-dot(weights,multipliers)+delta)<1e-10 and
          abs(fsum(abs(x-y) for x,y in zip(weights,achieved))-2.*change)<1e-11,
          "share frontier")
    return change,target


def settings():
    for sigma in SIGMA:
        yield "grid","",str(sigma),sigma,sigma
    for row in read_csv(ROOT,"elasticities.csv"):
        k=float(row["upper"])
        values=[float(row["lower"])] if row["lower"] else [k,8.8]
        for j in values:
            yield row["study"],row["period"],row["code"],k,j


def switching(t):
    s=Shock(t)
    for name,edition,code,up,lo in settings():
        j,indices,d,w,p,pf=nested(s,up,lo)
        for metric,block in (("pay","USA"),("pay","covered"),("emp","USA"),
                             ("emp","covered"),("emp","ex_MAR")):
            base,u=content(s,metric,block)
            imported=[u[i] for i in indices]
            foreign=dot(imported,w)
            home=u[j]
            delta=d*home+(1.-d)*foreign-base
            dstar=(base-foreign)/(home-foreign) if home!=foreign else None
            root=None
            if dstar is not None and 0.<dstar<1. and pf!=s.pE[j]:
                mu=s.b[j]
                root=1.+log(dstar*(1.-mu)/((1.-dstar)*mu))/log(pf/s.pE[j])
                if 0.<=root<=12.:
                    check(abs(nested(s,root,lo)[2]-dstar)<1e-10,"closed-form upper threshold")
            else:
                dstar=None
            tv,where=frontier(imported,w,delta/(1.-d))
            best=t.base.node[t.E[indices[where]]][:3] if where is not None else ""
            low=d*home+(1.-d)*end(imported,w,2.)-base
            high=d*home-(1.-d)*end([-v for v in imported],w,2.)-base
            check(low<=delta+1e-11 and high>=delta-1e-11,"foreign ratio limits")
            yield [t.base.year,name,edition,code,up,lo,metric,block,p,pf,d,base,home,foreign,
                   delta,dstar,root,d*home+(1.-d)*min(imported)-base,
                   d*home+(1.-d)*max(imported)-base,tv,best,low,high]


def generate():
    pair=[["year","bundle","sigma","tau","rho","mu","denominator","p_USA_E","P","foreign_share",
           "extra_unit_bill","additional_input_bill","ret_x_USA_E","inp_x_USA_E",
           *[k+"_"+u for u in ("USA","covered") for k in
             ("ret_pay","inp_pay","ret_emp","inp_emp","ret_va","inp_va")],
           *[phase+"_"+field for phase in ("ret","inp") for field in
             ("emp_ex_MAR","omitted_pos","omitted_neg")]]]
    nested_rows=[["year","source","period","code","upper","lower","metric","block","P","P_foreign",
                  "domestic_share","initial","home_per_dollar","foreign_per_dollar","change",
                  "share_to_tie","upper_to_tie","foreign_min_change","foreign_max_change",
                  "fraction_imports_to_tie","destination","twofold_low","twofold_high"]]
    for year in YEARS:
        t=Table(Accounts.load(year))
        pair.extend(input_pairs(t))
        nested_rows.extend(switching(t))
    return {"inputs.csv":table(pair),"nested.csv":table(nested_rows)}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    options=parser.parse_args()
    put(generate(),ROOT/"results",options.write)
    print("paired and nested experiments OK")
