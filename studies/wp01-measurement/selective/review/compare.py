"""After disclosure. Reconstruct the main and tighter bounds independently.

No imports from analysis code outside this directory. The caller supplies
the neighboring table directory and the checksum-matched private input.
"""
from collections import defaultdict
from fractions import Fraction as F
from math import comb, inf, isfinite, sqrt
from statistics import NormalDist
import csv

from estimates import (arms, impute, time, bounds, marginal, policy, relevant, ols,
                       ideal, forecast, avg)
from rank import critical, outcomes, invert, project
from supplement_check import (calibration, directional, crossing, failure_prob)


MODES={"arm_mean":"fill","unbounded":"unknown","to60":"bounded","initial":"initial"}


def names(values):
    """Translate our independent endpoint labels to the paper's notation."""
    return {k.replace("inc_","share_").replace("_min","_lo").replace("_max","_hi")
            .replace("cost_","cost_limit_"):v for k,v in values.items()}


def aggregate(pair):
    out=names(project(pair))
    (dl,dh),(al,ah)=([list(map(lambda q:min(q,240),series)) for series in side[0]] for side in pair)
    return dict(**out,loss_lo=ideal(al,dh)[0],loss_hi=ideal(ah,dl)[1],
                net_lo=avg(dl)-avg(ah),net_hi=avg(dh)-avg(al))


def projection(rows,mode,blocks):
    """Three ways to project. Variant 1 forces only the initial K zeros.
    Variant 2 exploits K plus positive observed hits at every cut.
    Variant 3 also requires the same unknown split in both arms."""
    n=len(rows)
    m=n-blocks
    inputs=[outcomes(rows,mode,side) for side in (0,1)]
    out=[]
    for force in (False,True):
        pairs=[]
        for b0 in range(blocks+1):
            p=[]
            for z,b in enumerate((b0,blocks-b0)):
                q=[]
                for j in range(3):
                    both=[]
                    for side in (0,1):
                        v,cap,K,observed=inputs[side][z][j]
                        h=len(v)-b
                        d=critical(m,h)[0]
                        quant=invert(m,h,b,blocks,d,v,side,cap,
                                     K if force else 0,observed if force else 0)
                        both.append((0,)*K+quant[K:])
                    q.append(both)
                p.append(q)
            pairs.append(p)
        union=[[[tuple(map(op,zip(*(q[z][j][side] for q in pairs))))
                for side,op in enumerate((min,max))] for j in range(3)] for z in (0,1)]
        out.append(aggregate(union))
        if force:
            candidates=[aggregate(p) for p in pairs]
            joint={k:(min if k.endswith("_lo") else max)(z[k] for z in candidates) for k in out[-1]}
            out.append(joint)
    return out


def cells(data,mode,fill,which):
    groups=defaultdict(list)
    for x in data:
        key=(x.who if which in ("developer","developer_rule") else None,
             forecast(x,20) if which in ("rule","developer_rule") else None)
        groups[key].append(x)
    keep=[]
    dropped=[]
    sums=defaultdict(F)
    count=0
    for v in groups.values():
        if len({x.z for x in v})<2:
            dropped.extend(v)
            continue
        keep.extend(v)
        count+=1
        for k,t in names(relevant(v,mode,fill)).items():
            sums[k]+=t*len(v)
    q=dict(groups=len(groups),groups_both=count,overlap_n=len(keep),omitted_n=len(dropped),
           developers_with_omissions=len({x.who for x in dropped}),
           developers_without_overlap=len({x.who for x in data}-{x.who for x in keep}))
    pooled=names(relevant(keep,mode,fill))
    for k,v in sums.items():
        outside={"share":(0,1),"net":(-240,240),"gain":(0,240),"loss":(0,240)}[k.split("_")[0]]
        q[k]=v/len(keep)
        q["repooled_"+k]=pooled[k]
        q["outer_"+k]=(v+len(dropped)*outside[k.endswith("hi")])/len(data)
    return q


def selector(rows,mode,fill,pct,cap):
    p=names(policy(rows,mode,fill,pct,cap))
    p["n"]=len(rows)
    p["eligible_rate"]=p["eligible_share"]
    for z,group in enumerate(arms(rows)):
        j=sum(forecast(t,pct) for t in group)
        p["vs_never_n"+str(z)]=j
        p["vs_always_n"+str(z)]=len(group)-j
        for k,v in zip(("lo","hi"),marginal(group,mode,fill,cap)):
            p[("never_" if z==0 else "always_")+k]=avg(v)
            p["selected_"+k]=p.get("selected_"+k,F(0))+sum(q for q,x in zip(v,group) if forecast(x,pct)==z)/F(len(group))
    return p


def regression(rows,tag):
    scenario=impute(rows) if tag=="arm_mean" else None if tag=="initial" else tuple(map(int,tag.split("_")[1::2]))
    o=names(ols(rows,scenario))
    for k,j in [("log_effect","beta"),("effect","log_transform"),("raw","raw_ratio"),
                ("cluster_t15_lo","cluster_t_lo"),("cluster_t15_hi","cluster_t_hi")]:
        o[j]=o[k]
    return dict(**o,n=len(rows),developers=len({x.who for x in rows}),
                mean_0=avg(time(x,scenario) for x in rows if not x.z),
                mean_1=avg(time(x,scenario) for x in rows if x.z))


def omission(rows,m,mode,base):
    results={}
    for key,v in base.items():
        if key.startswith("vs_"):continue
        low,high={"share":(0,1),"net":(-240,240),"gain":(0,240),"loss":(0,240)}[key.split("_")[0]]
        results[key]=(v*len(rows)+m*(high if key.endswith("hi") else low))/(len(rows)+m)
    return dict(**results,released=len(rows),target_n=len(rows)+m)


def deletions(rows):
    ans=defaultdict(list)
    for who in sorted({x.who for x in rows}):
        kept=[x for x in rows if x.who!=who]
        f=impute(kept)
        for tag in ("arm_mean","unbounded"):
            mode=MODES[tag]
            a=names(relevant(kept,mode,f))
            p=names(policy(kept,mode,f))
            for k,v in a.items():ans[tag,k].append(v)
            for k,v in p.items():
                if k.startswith("vs_"):ans[tag,k].append(v)
        fit=regression(kept,"arm_mean")
        for k in ("raw_ratio","log_transform"):ans["arm_mean",k].append(fit[k])
    return ans


def compare(rows,input_path,tables):
    fill=impute(rows)
    summaries=[]
    def load(name):
        with (tables/(name+".csv")).open(newline="",encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def audit(name,fun,labels=()):
        records=load(name)
        ints=floats=0
        max_abs=0
        for r in records:
            target=fun(r)
            for k,v in r.items():
                if k in labels:continue
                value=target[k]
                if isinstance(value,str):
                    assert value==v,(name,k,v)
                elif isinstance(value,int):
                    assert int(v)==value,(name,k,v)
                    ints+=1
                else:
                    if isfinite(value):
                        err=abs(float(value)-float(v))
                        assert err<=1e-8,(name,k,float(value),v)
                        max_abs=max(max_abs,err)
                    else:
                        assert float(v)==value,(name,k,v)
                    floats+=1
        summaries.append(dict(table=name,rows=len(records),integer_checks=ints,
                              real_checks=floats,max_absolute_error=f"{max_abs:.4e}"))

    with input_path.open(encoding="utf-8",newline="") as f:
        raw=list(csv.DictReader(f))

    def sample(r):
        z=int(r["assigned"])
        g=arms(rows)[z]
        optional=[x["external_resource_needs_1_to_3"] for x in raw if F(x["ai_treatment"])==z]
        return dict(assigned=z,issues=len(g),developers=len({x.who for x in g}),
                    forecast_missing=sum(x.f1 is None for x in g),
                    f0_mean=avg(x.f0 for x in g),f1_mean=avg(x.f1 for x in g),
                    initial_mean=avg(x.initial for x in g),review_missing=sum(x.review is None for x in g),
                    review_zero=sum(x.review==0 for x in g),review_mean=fill[z],
                    optional_missing=optional.count(""),
                    optional_outside_scale=sum(t not in ("","1","2","3") for t in optional))

    def precision(r):
        sd=F(1,2) if r["benchmark"]=="binary" else 120
        se=float(sd)*sqrt(sum(1/len(x) for x in arms(rows)))
        normal=NormalDist()
        return dict(sd=sd,se=se,mde_normal_80_two_sided_05=se*(normal.inv_cdf(.8)+normal.inv_cdf(.975)))

    def gate(r):
        q=regression(rows,"arm_mean")[r["quantity"]]
        e=abs(q-float(r["displayed"]))
        assert e<=.0005
        return dict(recovered=q,abs_difference=e,tolerance=.0005)

    audit("sample",sample)
    audit("resolution",precision,("benchmark",))
    audit("replication",gate,("quantity","displayed"))
    audit("regressions",lambda r:regression(rows,r["review"]),("review",))
    def with_threshold(fun):
        return lambda r:fun(rows,MODES[r["review"]],fill,int(r["threshold"]),
                            inf if r["cap"]=="+inf" else int(r["cap"]))
    audit("marginals",with_threshold(lambda *args:names(relevant(*args))),("review","threshold","cap"))
    audit("selector",with_threshold(selector),("review","threshold","cap"))
    audit("cells",lambda r:cells(rows,MODES[r["review"]],fill,r["by"]),("review","by"))

    omit=deletions(rows)
    def omitted(r):
        vals=omit[r["review"],r["estimand"]]
        return dict(rounds=len(vals),minimum=min(vals),maximum=max(vals))
    audit("omit_one_developer",omitted,("review","estimand"))

    def path(r):
        b,g=int(r["arbitrary"]),int(r["arbitrary_allowed"])
        m,h=len(rows)-b,sum(x.z for x in rows)-g
        d,small,inside,total=critical(m,h)
        return dict(fair=m,fair_allowed=h,d=d,paths_total=total,paths_before=small,
                    paths_in_band=inside,achieved=F(inside,total))
    audit("critical_values",path,("arbitrary","arbitrary_allowed"))

    bands={(tag,b):projection(rows,MODES[tag],b) for tag in ("arm_mean","unbounded") for b in (0,25)}
    audit("projection",lambda r:dict(paths=6,family_coverage=.95,**bands[r["review"],int(r["arbitrary"])][0]),
          ("review","arbitrary"))
    audit("refined",lambda r:bands[r["review"],int(r["arbitrary"])][1 if r["order"]=="union_first" else 2],
          ("review","arbitrary","order"))

    def expanded(r):
        tag=r["review"]
        mode=MODES[tag]
        base=names(relevant(rows,mode,fill)) if r["basis"]=="empirical" else bands[tag,25][0]
        return omission(rows,int(r["added"]),mode,base)
    audit("omissions",expanded,("review","basis","added"))

    null={r["by"]:r for r in calibration(rows)}
    audit("null_calibration",lambda r:null[r["by"]])

    splits=directional(rows)
    def detail(r):
        v,=[x for x in splits if x["review"]==r["review"] and x["arbitrary"]==int(r["arbitrary"])
            and x["arbitrary_allowed"]==int(r["arbitrary_allowed"])]
        m=len(rows)-v["arbitrary"]
        h=sum(x.z for x in rows)-v["arbitrary_allowed"]
        allowance=int(r["u_error_per_1000"])
        k,u=int(r["k_quantile"]),int(r["u_quantile"])
        tails,n=failure_prob(m,h,v["min_failures"])
        assert 1000*tails[k]<=(50-allowance)*n and (not k or 1000*tails[k-1]>(50-allowance)*n)
        assert 1000*crossing(m,h,u)<=allowance*comb(m,h)<1000*crossing(m,h,u-1)
        assert v["critical_at_r"]==(m-h)*k+u
        return dict(**v,u_error_per_1000=allowance,k_quantile=k,u_quantile=u)
    audit("directional_splits",detail)

    def summary(r):
        vals=[v for v in splits if v["review"]==r["review"] and v["arbitrary"]==int(r["arbitrary"])]
        n=len(rows)
        u=min(v["min_failures"] for v in vals)
        return dict(n=n,at_least_below_threshold=u,at_most_meeting_threshold=n-u,
                    incidence_upper=F(n-u,n),deterministic_k_upper=1-F(min(v["simple_min_failures"] for v in vals),n))
    audit("directional",summary,("review","arbitrary"))

    def cut(r):
        mode=MODES[r["review"]]
        x,y=arms(rows)
        limit=F(r["control_cut"])
        match=limit*F(4,5)
        k=sum(bounds(v,mode,fill)[1]<=limit for v in x)
        j=sum(bounds(v,mode,fill)[0]<=match for v in y)
        diff=F(k,len(x))-F(j,len(y))
        assert 1-diff==relevant(rows,mode,fill)["inc_max"]
        return dict(permission_cut=match,control_at_most=k,permission_at_most=j,
                    control_n=len(x),permission_n=len(y),unmatched=diff,incidence_upper=1-diff)
    audit("witness_cuts",cut,("review","control_cut"))

    def area(r):
        mode=MODES[r["review"]]
        a,b=int(r["from_minutes"]),int(r["to_minutes"])
        def restrict(v):
            return [min(max(x-a,0),b-a) for x in v]
        (dl,dh),(al,ah)=[marginal(g,mode,fill,240) for g in arms(rows)]
        return dict(low_contribution=ideal(restrict(dl),restrict(ah))[0],
                    high_contribution=ideal(restrict(dh),restrict(al))[1])
    audit("witness_areas",area,("review","from_minutes","to_minutes"))
    return summaries
