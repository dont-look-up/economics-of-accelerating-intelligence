"""Brazilian survey reach, eligibility, denominators and rounding."""
from helpers import (F, HERE, verify, mean, hull, rows, product, table, split,
                     percent_band, change_range)

FEATURES=("adopt","hr","workflow","machines")
SIZE={"all":"all","small":"10-49","medium":"50-249","large":"250+"}


def field_bounds(d):
    # Questionnaire asks F8 after any non-yes on P03. For an alternative
    # using only explicit "no", retain the reported unknown / missing margins.
    a,b,c,u,m=d["it_yes"],d["it_no"],d["specialist_if_no"],d["it_unknown"],d["it_missing"]
    if c is None:
        return a,percent_band(a),a,percent_band(a)
    total=a+(100-a)*c/100
    exact=a+b*c/100
    a0,a1=percent_band(a)
    b0,b1=percent_band(b)
    u0,u1=percent_band(u)
    m0,m1=percent_band(m)
    c0,c1=percent_band(c)
    amin=max(a0,100-b1-u1-m1)
    amax=min(a1,100-b0-u0-m0)
    bmin=max(b0,100-amin-u1-m1)
    bmax=min(b1,100-amax-u0-m0)
    verify(amin<=amax and b0<=bmin<=b1 and b0<=bmax<=b1,
           "Department margin simplex")
    # Increasing department mass raises the eligible share even when
    # explicit no falls one-for-one. Hence extrema use the indicated corners.
    bounds=[amin+(100-amin)*c0/100,amax+(100-amax)*c1/100]
    alt=[amin+bmin*c0/100,amax+bmax*c1/100]
    return total,bounds,exact,alt


def calculate(base,out):
    original={(r["year"],r["size"]):r for r in rows(base,"br_enterprises","size")}
    vetted={}
    for r in rows(HERE/"primary","br","size"):
        key=(int(r["year"]),SIZE[r["size"]])
        d=original[key]
        for a,b in zip(("department","specialist","adopt","hr","workflow","machines"),
                       ("it_yes","specialist_if_no","ai","hr","workflow","movement")):
            verify(r[a]==d[b],f"Brazil {key} {a}")
        vetted[key]=r
    verify(set(vetted)==set(original),"Brazil source check")
    annual={}
    route={}
    totals=[]
    decomposition=[]
    screening=[]
    gate_effect=[]
    reversal=[]
    for y in (2021,2023,2024,2025):
        for sz in SIZE.values():
            r=vetted[y,sz]
            a=r["adopt"]
            q,band,q0,band0=field_bounds(original[y,sz])
            for label,gate,limits in [("non_yes",q,band),("no",q0,band0)]:
                verify(0<a<=gate<=100,"Routing levels")
                lo,hi=percent_band(a)
                inner=100*a/gate
                route[y,sz,label]=[gate,inner]
                screening.append([y,sz,label,gate,*limits,inner,100*lo/limits[1],100*hi/limits[0],
                                  a,a+100-gate])
            for k in FEATURES:
                c=r[k] if k!="adopt" else F(100)
                values=percent_band(c) if k!="adopt" else (F(100),)
                reach=a*c/100
                br=hull(x*z/100 for x,z in product(percent_band(a),values))
                annual[y,sz,k]=[reach,*br]
                totals.append([y,sz,k,reach,*br,100*reach/q])
        for k in FEATURES:
            g=[annual[y,sz,k] for sz in list(SIZE.values())[1:]]
            record=[mean(vals) for vals in zip(*g)]
            annual[y,"equal",k]=record
            totals.append([y,"equal",k,*record,None])
    for sz in SIZE.values():
        old=vetted[2024,sz]
        new=vetted[2025,sz]
        for k in FEATURES:
            cond=(old[k],new[k]) if k!="adopt" else (F(100),F(100))
            effects=split(old["adopt"],new["adopt"],*cond)
            br=change_range(annual[2024,sz,k][1:],annual[2025,sz,k][1:])
            decomposition.append([sz,k,*effects,*br])
            if sz=="all":
                # Hold prevalence outside the screen at zero in 2025.
                # The target is prevalence of this reported practice in
                # the unscreened 2024 frame needed to erase the comparison.
                q,bq,_,_=field_bounds(original[2024,sz])
                thresholds=hull(100*delta/(100-gate) for gate,delta in product(bq,br))
                q1=route[2025,sz,"non_yes"][0]
                reversal.append([k,100*effects[0]/(100-q),*thresholds,
                                 *hull([effects[0],effects[0]-(q1-q)])])
        for y0,y1 in [(2021,2023),(2024,2025)]:
            for label in ("no","non_yes"):
                a,b=route[y0,sz,label]
                c,d=route[y1,sz,label]
                gate_effect.append([sz,y0,y1,label,c-a,d-b,*split(a,c,b,d)])
    for k in FEATURES:
        group=[row[2:] for row in decomposition if row[0]!="all" and row[1]==k]
        decomposition.append(["equal",k,*[mean(x) for x in zip(*group)]])
    table(out,"br_reach","year size feature frame low high eligible",totals)
    table(out,"br_change","size feature delta adoption conditional low high",decomposition)
    table(out,"br_gate","year size convention eligible low high admitted_rate rate_low rate_high all_min all_max",screening)
    table(out,"br_eligibility","size from to convention d_gate d_rate d_adoption gate_effect rate_effect",gate_effect)
    table(out,"br_skips","feature required_pct lower upper common_outside_min_delta common_outside_max_delta",reversal)
