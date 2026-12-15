"""CSBC survey comparisons. These are changes of published margins."""
from datetime import date
from helpers import F, HERE, verify, rows, table, product, hull, split, percent_band


def overlap(x,y):
    # Windows as half-open calendar periods, with survey dates as anchors.
    def days(i,j):
        return (date.fromisoformat(j)-date.fromisoformat(i)).days
    return days(x["to"],y["from"]),days(x["from"],y["to"])


def undecided(z,target):
    # Q3 triplet, a common total and independent Q2 level. At most one
    # planning category can be interior at a vertex of a 3-cell simplex.
    r=[percent_band(z[k],1) for k in ("yes","no","unsure")]
    feasible=set()
    for i in range(3):
        u,v=[k for k in range(3) if k!=i]
        for a,b in product(r[u],r[v]):
            x=[None]*3
            x[u],x[v],x[i]=a,b,100-a-b
            if r[i][0]<=x[i]<=r[i][1]:
                feasible.add(tuple(x))
    values=[100*(n-p)/w for (p,_,w),n in product(feasible,percent_band(target,1))]
    return [100*(target-z["yes"])/z["unsure"],*hull(values)]


def calculate(base,out):
    waves={(int(x["year"]),int(x["quarter"])):x for x in rows(base,"ca_waves","from to")}
    answers={(int(x["year"]),int(x["quarter"])):x for x in rows(base,"ca_responses","")}
    paired=[]
    items=[]
    boundary=[]
    scenarios=[]
    conditional={}
    for (y,q),d in sorted(answers.items()):
        z=waves[y,q]
        adoption=z["yes"]
        x={k:d[k] for k in ("up","down","same","hire","train","workflow","no_practice")}
        delta=d["up"]-d["down"]
        x["directional"]=d["up"]+d["down"]
        x["balance"]=delta
        verify(x["directional"]+x["same"]+(d["unknown"] or 0)==100,"Staffing sums")
        if q==2:
            verify(d["unknown"] is None and
                   sum(d[k] for k in ("large","moderate","small","none"))==100,"Task sums")
            x["at_least_moderate"]=d["large"]+d["moderate"]
            x["any_task_reduction"]=100-d["none"]
            # If the publication had excluded a fraction h of 'don't know'
            # from staffing, assigning it a one-sided direction could offset
            # the net balance at this threshold. It is not a missing-rate estimate.
            crit=100*abs(delta)/(100+abs(delta))
            boundary.append([y,q,delta,None,None,crit])
        else:
            h=d["unknown"]
            x["unknown"]=h
            for k in ("up","down","same","directional","balance"):
                x[k+"_known"]=x[k]*100/(100-h)
            boundary.append([y,q,delta,delta-h,delta+h,None])
        conditional[y,q]=x
        for k,r in x.items():
            items.append([y,q,k,adoption,r,r*adoption/100])
    # Include within-quarter changes and separately matched plan and
    # retrospective windows. For staffing the known-only planning denominator
    # is an alternative to the published all-planner split.
    for comparison,a,b in (("observed",(2024,2),(2025,2)),("expected",(2024,3),(2025,3)),
                           ("plan_to_next",(2024,3),(2025,2))):
        old,new=conditional[a],conditional[b]
        for k,r in old.items():
            alias=k.removesuffix("_known") if comparison=="plan_to_next" else k
            if alias not in new:
                continue
            later=new[alias]
            eq=split(waves[a]["yes"],waves[b]["yes"],r,later)
            prior=conditional[2024,2].get(alias)
            paired.append([comparison,k,r,later,later-r,*eq,
                           later-prior if comparison=="plan_to_next" and prior is not None else None])
    for y in (2024,2025):
        x=waves[y,3]
        next_wave=waves[y+1,2]
        target=next_wave["yes"]
        scenarios.append([y,x["from"],x["to"],next_wave["from"],next_wave["to"],*overlap(x,next_wave),
                          target-x["yes"],target-waves[y,2]["yes"],*undecided(x,target)])
    training=[]
    for r in rows(base,"ca_training_2026","size"):
        code=r["size"]
        a,=[r["used"] for r in rows(HERE/"primary","ca_use_plan","id letter")
            if r["id"]==code and r["year"]==2026]
        for k,c in r.items():
            if k!="size" and c is not None:
                training.append([code,k,c,a*c/100])
    table(out,"ca_respond","year quarter feature use_pct conditional_pct frame_equivalent",items)
    table(out,"ca_resp_change","window feature old new change frame_change use_component conditional_component change_from_prior_actual",paired)
    table(out,"ca_unknown","year quarter balance allocated_min allocated_max assumed_missing_threshold",boundary)
    table(out,"ca_dates","origin plan_from plan_to retrospective_from retrospective_to min_overlap_days max_overlap_days plan_error persistence_error unsure_conversion simplex_min simplex_max",scenarios)
    table(out,"ca_training","group attribute conditional frame_equivalent",training)
