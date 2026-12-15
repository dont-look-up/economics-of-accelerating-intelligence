"""Compare two independent computations. Post-disclosure checks are marked.

This verifier never imports the chapter's analytical programs. It uses
fractions for the minimax certificates, slopes and time index alignment.
"""
from __future__ import annotations

import argparse
from itertools import product
from pathlib import Path

import capital as cap
import outcomes as hist
from comparison import bundle,rows,index,verify
from tools_us import HERE,Q,YEARS,inputs,average,fit

FIRST=HERE/"first"
MODELS=dict(loan="all_loss",house="household",income="income_aoci")
FIXED=dict(flat="zero",loss="all_loss",family="household",negative_income="income",
           net_provision="provisions",income_aoci="income_aoci")
RULES=dict(last="previous",year="year_ago",four="mean_four",common="pooled")
SUPPORT=4


def scores(c,r,v):
    c.exact(r["n"],v["n"])
    for key in ("mae","rmse","bias"):
        c.num(r[key],v[key])


def cert(c,r,loss,lo,hi):
    c.num(r["theta_low"],lo)
    c.num(r["theta_high"],hi)
    c.num(r["minimum"],loss)
    c.exact(r["compatible"],int(loss==0))
    c.exact(r["numer"],loss.numerator)
    c.exact(r["denom"],loss.denominator)


def history(build,data,checks):
    tables={adj:hist.prep(data["ffiec"],adj) for adj in ("NSA","SA")}
    full=index(rows(FIRST,"rate_limits"),"adjustment","omit","tick","product")
    qtrs=index(rows(FIRST,"rate_quarters"),"adjustment","omit","quarter")
    def conversion(c,r,pairs,w):
        # Recompute the minimax result also for subsamples named by the
        # original study. Recover the whole optimal slope interval at that error.
        out=hist.severity(pairs,w)
        e=out["smallest_error"]
        hi=min(Q(1),*(Q(y+w+hist.RATE*e,4*(d-w)) for y,d in pairs))
        cert(c,r,e,out["least_feasible_slope"],hi)
    for r in rows(build,"constant"):
        adj,omit,g=r["adjustment"],r["omit"],r["asset"]
        table=tables[adj]
        case=r["sample"]
        w=int(Q(r["half_unit"])*hist.RATE)
        key=adj,omit,str(w),g
        c=checks["constant"].row((*key,case))
        dates=list(hist.support(table,int(omit),1))
        if case=="full":
            prev=full[key]
            c.num(r["minimum"],prev["smallest_error"])
            c.num(r["theta_low"],prev["least_feasible_slope"])
        elif case=="train":
            dates=[t for t in dates if t<hist.TRAIN_END]
        elif case=="test":
            dates=[t for t in dates if t>=hist.TRAIN_END]
        else:
            raise ValueError(case)
        groups=hist.PRODUCTS if g=="all" else [g]
        pairs=[(table[t][k][0],table[t-1][k][1]) for t in dates for k in groups]
        c.exact(r["n"],len(pairs))
        conversion(c,r,pairs,w)
    for name in ("conversion","quarterly_common"):
        for r in rows(build,name):
            adj,quarter=r["adjustment"],r["quarter"]
            t=hist.quarter(quarter)
            table=tables[adj]
            c=checks[name].row((adj,quarter,r.get("asset")))
            if name=="conversion":
                groups=[r["asset"]]
            else:
                groups=hist.PRODUCTS
                v=qtrs[adj,"0",quarter]
                c.num(r["minimum"],v["smallest_error"])
                c.num(r["theta_low"],v["least_feasible_slope"])
            pairs=[(table[t][k][0],table[t-1][k][1]) for k in groups]
            conversion(c,r,pairs,1)
            if name=="conversion":
                (y,z),=pairs
                c.check(r,dict(annual=Q(y,hist.RATE),lagged=Q(z,hist.RATE),coefficient=Q(y,4*z)))
    episodes=index(rows(FIRST,"rate_windows"),"adjustment","start","product")
    for r in rows(build,"episodes"):
        key=r["adjustment"],r["start"],r["asset"]
        table=tables[key[0]]
        vals=[table[t][key[2]] for t in range(hist.quarter(key[1]),hist.quarter(key[1])+9)]
        y,d=zip(*vals)
        prev=episodes[key]
        c=checks["episodes"].row(key)
        c.exact(r["end"],prev["end"])
        c.num(r["sum_quarter_rates"],prev["quarter_equivalent_pct"])
        c.check(r,dict(low_c=Q(min(y),hist.RATE),high_c=Q(max(y),hist.RATE),
                   low_d=Q(min(d),hist.RATE),high_d=Q(max(d),hist.RATE)))
    all_scores=index(rows(FIRST,"rate_scores"),"adjustment","omit","lag_support",
                     "product","period","model")
    trained=index(rows(FIRST,"rate_fit"),"adjustment","omit","lag_support","product")
    weight={}
    for k,table in tables.items():
        for omit in ("0","1"):
            train=[t for t in hist.support(table,int(omit),SUPPORT) if t<hist.TRAIN_END]
            coef,dyn,_=hist.predict(table,train,[])
            weight[k,omit]=(coef,dyn)
    for r in rows(build,"coefficients"):
        key=r["adjustment"],r["omit"],str(SUPPORT),r["asset"]
        prev=trained[key]
        c=checks["coefficients"].row(key)
        c.exact(r["n"],prev["quarters"])
        c.num(r["common"],trained[(*key[:3],"all")]["slope"])
        for k,j in zip(("separate","constant","lagC","lagD","Q2","Q3","Q4"),
                       ("slope","intercept","prior_c","prior_d","q2","q3","q4"),strict=True):
            c.num(r[k],prev[j])
    for r in rows(build,"predictions"):
        k,omit,g,quarter=r["adjustment"],r["omit"],r["asset"],r["quarter"]
        table=tables[k]
        co,dyn=weight[k,omit]
        t=hist.quarter(quarter)
        lagged=[Q(table[t-l][g][0],hist.RATE) for l in range(1,5)]
        x=Q(4*table[t-1][g][1],hist.RATE)
        val=sum(v*w for v,w in zip(hist.features(table,t,g),dyn[g],strict=True))
        checks["predictions"].row((k,omit,g,t)).check(r,dict(
            annual=Q(table[t][g][0],hist.RATE),last=lagged[0],year=lagged[-1],
            four=average(lagged),common=co["all"]*x,separate=co[g]*x,dynamic=Q(val,hist.RATE)))
    for r in rows(build,"forecast_scores"):
        period="holdout" if r["period"]=="test" else r["period"]
        key=(r["adjustment"],r["omit"],str(SUPPORT),r["asset"],period,
             RULES.get(r["rule"],r["rule"]))
        scores(checks["forecast_scores"].row(key),r,all_scores[key])


def accounting(build,banks,totals,checks):
    panel={(str(y),str(v["ix"])):v for y in YEARS for v in [totals[y],*banks[y]]}
    rec=index(rows(FIRST,"accounting"),"year","ix","item")
    for r in rows(build,"reconciliation"):
        year,i,name=r["year"],r["index"],r["item"]
        c=checks["reconciliation"].row((year,i,name))
        if name.startswith("appendix_"):
            value=Q(panel[year,i][name[9:]],cap.TICK)
            c.check(r,dict(delta=0,allow=0,display=value,reconstructed=value,fits="1"))
            continue
        a=dict(portfolio_sum="total_minus_components",aoci_movement="change_aoci_minus_oci")
        if name=="pretax" and year=="2026":
            a["pretax"]="pretax_printed_terms"
        sign=-1 if name.startswith("sum_") else 1
        old=rec[year,"-1" if sign<0 else i,a.get(name,name)]
        c.num(r["delta"],sign*Q(old["difference_usd"]))
        c.num(r["allow"],old["independent_allowance_usd"])
        c.exact(r["fits"],1-int(old["beyond"]))
    for r in rows(build,"capital_sum"):
        year=int(r["year"])
        t=r["date"]
        def amount(v,i):
            return Q((v["cet"+t]+i)*(v["rwa"+t]+i),40000)
        low,middle,high=[sum(amount(v,k) for v in banks[year]) for k in (-1,0,1)]
        a,b,d=[amount(totals[year],k) for k in (-1,0,1)]
        checks["capital_sum"].row((year,t)).check(r,dict(total=b,total_lo=a,total_hi=d,
               sum_banks=middle,sum_lo=low,sum_hi=high,overlap=int(max(low,a)<=min(high,d))))
    deltas=index(rows(FIRST,"denominators"),"year","ix")
    loanranges={}
    for r in rows(build,"depletion"):
        key=r["year"],r["index"]
        c=checks["depletion"].row(key)
        d=deltas[key]
        v=panel[key]
        for j,k in dict(dollars="z_usd",depletion="z_pct",ratio_drop="ratio_change",
                        target="shortfall_signed",drawdown="min_drop",bounce="recovery").items():
            c.num(r[j],d[k])
        c.num(r["denominator"],-Q(d["ratio_correction"]))
        x0,x1,y0,y1=cap.rank(v,"all_loss",1)
        x0=max(Q(0),x0)
        loanranges[key]=x0,x1,y0,y1
        c.check(r,dict(lower=y0*(v["rwa0"]-1)/2000,upper=y1*(v["rwa0"]+1)/2000,
                       loss=Q(100*v["loan"],v["rwa0"]),xlo=x0,xhi=x1,ylo=y0,yhi=y1,
                       d_aoci=Q(v["aoci1"]-v["aoci0"],20),
                       family=Q(cap.level(v,"household")[0],20)))
    rev={(r["year"],r["tick"],frozenset([r["lower_loss_ix"],r["higher_loss_ix"]]))
         for r in rows(FIRST,"reversals") if r["rule"]=="all_loss"}
    for r in rows(build,"ordering"):
        y,i,j=r["year"],r["i"],r["j"]
        pair=frozenset([i,j])
        first,second=panel[y,i],panel[y,j]
        l0,l1,z0,z1=loanranges[y,i]
        k0,k1,u0,u1=loanranges[y,j]
        loss=lambda v:Q(100*v["loan"],v["rwa0"])
        x=loss(second)-loss(first)
        d=cap.detail(second)["z_pct"]-cap.detail(first)["z_pct"]
        checks["ordering"].row((y,i,j)).check(r,dict(loss_diff=x,depletion_diff=d,tie=int(x*d==0),
            reverse=int((y,"0",pair) in rev),robust=int((y,"1",pair) in rev),
            loss_separation=max(l0-k1,k0-l1),capital_separation=max(z0-u1,u0-z1)))
    return panel


def supporting_lines(groups):
    """Post-disclosure comparison of the conservative variant.

    Each ordinate is normalized by the *largest* allowable initial RWA.
    Compute the upper hull of lines by sequential slope insertions. Flat
    stretches and a clipped interval of optima are both admitted.
    """
    intercepts={Q(0):Q(0)}
    for left,right in groups:
        denominator=right[-1][2]
        for triple in (left[0],right[-1]):
            intercept,slope=map(lambda t:Q(t,denominator),triple[:2])
            intercepts[slope]=max(intercepts.get(slope,intercept),intercept)
    active=[]
    for m,b in sorted(intercepts.items()):
        while active:
            pm,pb,breakpoint=active[-1]
            enter=(pb-b)/(m-pm)
            if breakpoint is None or enter>breakpoint:
                break
            active.pop()
        active.append((m,b,enter if active else None))
    candidates=[Q(0),Q(1)]+[x for m,b,x in active[1:] if 0<x<1]
    values={x:max(m*x+b for m,b,_ in active) for x in candidates}
    best=min(values.values())
    at=[x for x in values if values[x]==best]
    return best,min(at),max(at)


def fits(build,banks,panel,checks):
    kept=set.intersection(*({v["name"] for v in b} for b in banks.values()))
    old=index(rows(FIRST,"restrictions"),"year","panel","rule","half_tick","floor_losses")
    for name in ("joint_fit","bank_fit","omit_banks","exact_fit"):
        for r in rows(build,name):
            y=int(r["year"])
            k=MODELS[r["model"]]
            w=int(Q(r["half"])*20) if "half" in r else 1
            omit=r.get("omitted")
            floor=int(k!="income_aoci" and w and omit!="signed")
            key=str(y),"institutions",k,str(w),str(floor)
            c=checks[name].row((*key,omit,r.get("index")))
            if name=="exact_fit":
                v=old[key]
                c.num(r["minimum"],v["minimax_error_pp"])
                c.num(r["theta_low"],v["minimax_coefficient"])
                c.exact(r["compatible"],v["common"])
                # Independent intersection sweep with the actual RWA.
                groups=[cap.line_sets(v,k,w,floor) for v in banks[y]]
                loss,where=cap.minimax(groups)
                c.exact(r["numer"],loss.numerator)
                c.exact(r["denom"],loss.denominator)
                c.num(r["theta_low"],where)
                continue
            group=banks[y]
            if name=="bank_fit":
                group=[panel[str(y),r["index"]]]
            elif name=="omit_banks":
                group=[v for v in group if (v["name"] in kept if omit=="balanced"
                                              else v["name"]!=omit)]
                c.exact(r["n"],len(group))
            bands=[cap.line_sets(v,k,w,floor) for v in group]
            loss,lo,hi=supporting_lines(bands)
            cert(c,r,loss,lo,hi)
            c.exact(r["compatible"],int(cap.feasible(bands) is not None))
            if name=="joint_fit":
                capvalue=old[key]["minimax_error_pp"]
                if w:
                    c.le(r["minimum"],capvalue)
                else:
                    c.num(r["minimum"],capvalue)
            if name=="bank_fit":
                c.le(loss,cap.minimax(bands)[0])


def predictions(build,banks,panel,checks):
    old=index(rows(FIRST,"bank_scores"),"year","model","fit")
    def fit24(k):
        def x(v):
            return Q(100*cap.level(v,k)[0],v["rwa0"])
        def y(v):
            return cap.detail(v)["z_pct"]+Q(100*cap.level(v,k)[1],v["rwa0"])
        return fit([x(v) for v in banks[2024]],[y(v) for v in banks[2024]])
    betas={k:fit24(k) for k in MODELS.values()}
    coeffs,=rows(build,"fitted")
    checks["fitted"].row(2024).check(coeffs,{m:betas[k] for m,k in MODELS.items()})
    for r in rows(build,"compressed"):
        key=r["year"],r["index"]
        v=panel[key]
        def fitted(mode,co=Q(1)):
            x,a=cap.level(v,mode)
            return 100*(co*x-a)/v["rwa0"]
        values={tag:fitted(k) for tag,k in FIXED.items() if k!="zero"}
        values.update({tag+"_fit":fitted(k,betas[k]) for tag,k in MODELS.items()})
        checks["compressed"].row(key).check(r,dict(actual=cap.detail(v)["z_pct"],flat=0,**values))
    for r in rows(build,"account_scores"):
        m=r["rule"]
        key=(r["year"],*( (FIXED[m],"fixed") if m in FIXED else (MODELS[m[:-4]],"fit24")))
        c=checks["account_scores"].row(key)
        scores(c,r,old[key])
        c.exact(r["n_large"],old[key]["material"])
        c.num(r["wmae"],old[key]["weighted_mae"])
    temporal=index(rows(FIRST,"temporal"),"year","forecast")
    cross=index(rows(FIRST,"membership"),"year","name")
    for r in rows(build,"matched"):
        key=r["current"],r["bank"]
        v=cross.pop(key)
        prev,now=v["prior_index"],v["now_index"]
        gap=lambda b:cap.detail(b)["ratio_change"]
        checks["matched"].row(key).check(r,dict(
            old=gap(panel[r["previous"],prev]) if prev else "",
            new=gap(panel[r["current"],now]) if now else "",
            prior_mean=average([gap(b) for b in banks[int(r["previous"])]]),
            status="matched" if prev and now else "entry" if now else "exit"))
    assert not cross
    for name in ("matched_scores","matched_alt"):
        for r in rows(build,name):
            k="prior_matched" if name=="matched_alt" else dict(prior="same_name",mean="prior_all")[r["rule"]]
            y=r.get("year",r.get("current"))
            scores(checks[name].row((y,k)),r,temporal[y,k])


def supplemental(build,panel,checks):
    # Post-disclosure arithmetic. Evaluate the nominal and favorable
    # assignment corners directly in twentieths of the displayed units.
    for r in rows(build,"residual"):
        key=r["year"],r["index"]
        v=panel[key]
        m=Q(r["factor"])
        z=cap.detail(v)["z_usd"]
        shift=Q(v["aoci1"]-v["aoci0"]+m*v["pretax"],20)
        def residual(j):
            delta=((v["cet0"]+j)*(v["rwa0"]+j)-(v["cet1"]-j)*(v["rwa1"]-j))
            return Q(delta,40000)+shift+j*(2+m)/20
        low,hi=residual(-1),residual(1)
        checks["residual"].row((*key,m)).check(r,dict(center=z+shift,lo=low,hi=hi,
                 strict=int(low>0)-int(hi<0)))
    for r in rows(build,"scale"):
        v=panel[r["year"],"0"]
        m=Q(r["retention"])
        key=r["objective"]
        base=r["reprice"]
        names=["loan"] if base=="all" else cap.HH
        amounts=[]
        for j in range(-1,2):
            if key=="loss":
                amount=Q(v["loan"]+j,20)
            elif key=="capital":
                amount=Q((v["cet0"]+j)*(v["rwa0"]+j)-(v["cet1"]-j)*(v["rwa1"]-j),40000)
            else:
                assert key=="ratio"
                drop=v["cet0"]-v["cet1"]+2*j
                amount=Q(drop*(v["rwa1"]+(j if drop>=0 else -j)),40000)
            amounts.append(amount)
        balances=[sum(Q((v[k]+j)*100,v[k+"_pct"]-j) for k in names)
                  for j in (-1,0,1)]
        f=Q(10000,1)/(m*Q(9,4))
        rates=([f*Q(v["loan_pct"]+j,2000) for j in (-1,1)]
               if base=="all" and key=="loss" else [f*x/b for x,b in product(amounts,balances)])
        checks["scale"].row((v["year"],m,key,base)).check(r,dict(
            balance_low=balances[0],balance=balances[1],balance_high=balances[2],
            amount=amounts[1],annual_bp=f*amounts[1]/balances[1],bp_low=min(rates),bp_high=max(rates)))


def main(chapter,save=False):
    src=inputs(chapter)
    checks=bundle()
    build=chapter/("results" if (chapter/"results/constant.csv").is_file() else "build")
    history(build,src,checks)
    bank=list(map(cap.readbank,src["stress"]))
    byyear={y:[b for b in bank if b["year"]==y] for y in YEARS}
    totals={b["year"]:b for b in map(cap.readbank,src["totals"])}
    panel=accounting(build,byyear,totals,checks)
    fits(build,byyear,panel,checks)
    predictions(build,byyear,panel,checks)
    supplemental(build,panel,checks)
    verify(HERE/"comparison.csv",checks,save)


if __name__=="__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    p=argparse.ArgumentParser()
    p.add_argument("--chapter",type=Path,default=HERE.parent)
    p.add_argument("--save",action="store_true")
    args=p.parse_args()
    main(args.chapter,args.save)
