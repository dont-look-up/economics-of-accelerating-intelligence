"""WP01-S blinded reconstruction. No original rows or keys written."""
from bisect import bisect_left, bisect_right
from collections import defaultdict, namedtuple
from fractions import Fraction as F
from math import expm1, fsum, inf, isfinite, log, sqrt
from pathlib import Path
from statistics import NormalDist
import csv
import hashlib
import io

HERE=Path(__file__).resolve().parent
R=namedtuple("R","who z f0 f1 initial review")
SHA="1493fc46dc379b15d2c39273fa7a7ee98767ff0d90dea113f300d7338f165746"
NORMAL=NormalDist().inv_cdf(.975)
T15=2.131449545559323
MODES=("fill","unknown","bounded","initial")


def read(source):
    b=Path(source).read_bytes()
    assert hashlib.sha256(b).hexdigest()==SHA and len(b)==8819
    assert hashlib.sha1(b"blob 8819\0"+b).hexdigest()=="b61294d8214aa723d2b15986ab050e516955004a"
    raw=list(csv.DictReader(io.StringIO(b.decode("utf-8"))))
    assert len(raw)==len({r["issue_id"] for r in raw})==246
    assert {r["ai_treatment"] for r in raw}=={"0.0","1.0"}
    result=[]
    for x in raw:
        def parse(k):
            return F(x[k]) if x[k] else None
        r=R(x["dev_id"],int(F(x["ai_treatment"])),parse("predicted_time_no_ai"),
            parse("predicted_time_ai_allowed"),parse("initial_implementation_time"),
            parse("post_review_implementation_time"))
        assert min(r.f0,r.initial)>0 and (r.f1 is None or r.f1>0)
        assert r.review is None or r.review>=0
        result.append(r)
    assert len({r.who for r in result})==16 and sum(x.z for x in result)==136
    return result


def avg(seq):
    seq=list(seq)
    if not seq: raise ValueError("An empty arm has no mean.")
    if inf in seq:return inf
    return sum(seq,F(0))/len(seq)


def arms(rows):
    return tuple([r for r in rows if r.z==z] for z in (0,1))


def impute(rows):
    return tuple(avg(x.review for x in a if x.review is not None) for a in arms(rows))


def time(x,fill):
    if fill is None:return x.initial
    return x.initial+(x.review if x.review is not None else fill[x.z])


def ols(rows,fill):
    """Within-arm orthogonalization gives leverages and the treatment row of X+."""
    ns=len(rows)
    data=arms(rows)
    groups=len({x.who for x in rows})
    logs=[[(x.who,log(x.f0),log(time(x,fill))) for x in arm] for arm in data]
    bx=[fsum(x for g,x,y in arm)/len(arm) for arm in logs]
    by=[fsum(y for g,x,y in arm)/len(arm) for arm in logs]
    centered=[(g,z,x-bx[z],y-by[z]) for z,arm in enumerate(logs) for g,x,y in arm]
    xx=fsum(x*x for g,z,x,y in centered)
    assert xx>0 and groups>1
    slope=fsum(x*y for g,z,x,y in centered)/xx
    b=by[1]-by[0]-slope*(bx[1]-bx[0])
    weights=[(2*z-1)/len(data[z])-x*(bx[1]-bx[0])/xx for g,z,x,y in centered]
    e=[y-x*slope for g,z,x,y in centered]
    hat=[1/len(data[z])+x*x/xx for g,z,x,y in centered]
    assert abs(fsum(hat)-3)<1e-10 and max(hat)<1
    assert abs(fsum(w*(y+by[z]) for w,(_,z,x,y) in zip(weights,centered))-b)<1e-11
    cluster=defaultdict(list)
    for (g,z,x,y),w,err in zip(centered,weights,e,strict=True):
        cluster[g].append(w*err)
    standard=sqrt(fsum(i*i for i in e)/(ns-3)*fsum(w*w for w in weights))
    hc3=sqrt(fsum((w*v/(1-h))**2 for w,v,h in zip(weights,e,hat,strict=True)))
    vce=fsum(fsum(terms)**2 for terms in cluster.values())*groups/(groups-1)*(ns-1)/(ns-3)
    clustered=sqrt(vce)
    raw=avg(time(x,fill) for x in data[1])/avg(time(x,fill) for x in data[0])-1
    record=dict(log_effect=b,effect=expm1(b),raw=raw)
    for name,se,c in [("classical",standard,NORMAL),("hc3",hc3,NORMAL),
                      ("cluster",clustered,NORMAL),("cluster_t15",clustered,T15),
                      ("cluster_196",clustered,1.96)]:
        record[name+"_se"]=se
        record[name+"_min"]=expm1(b-c*se)
        record[name+"_max"]=expm1(b+c*se)
    return record


def bounds(x,mode,fill):
    if mode=="initial":return x.initial,x.initial
    if mode=="fill" or x.review is not None:
        t=time(x,fill)
        return t,t
    assert mode in ("unknown","bounded")
    return x.initial,x.initial+(60 if mode=="bounded" else inf)


def forecast(x,cut):
    return x.f1 is not None and 100*x.f1<=(100-cut)*x.f0


def cost(x,mode,fill,cap):
    u,v=bounds(x,mode,fill)
    return min(u,cap),min(v,cap)


def incidence(a,b,cut=20):
    """a and b are fixed marginals under denial and permission respectively.
    For X<=x and Y>k*x, failure is compulsory. For X>=x and Y<=k*x,
    success is compulsory. The nested neighborhoods attain both inequalities.
    """
    x,y=sorted(a),sorted(b)
    n,m=len(x),len(y)
    ge=bisect_right if cut else bisect_left
    low,high=0,n*m
    for t in sorted(set(x)):
        threshold=t*F(100-cut,100)
        matches=ge(y,threshold)
        low=max(low,n*matches-m*bisect_left(x,t))
        high=min(high,n*matches+m*(n-bisect_right(x,t)))
    assert 0<=low<=high<=n*m
    return F(low,n*m),F(high,n*m)


def ideal(a,b):
    """Integrate min/max feasible mass on X>t>=Y. Equal ranks minimize,
    reverse ranks maximize at every t, giving simultaneous attainability.
    """
    x,y=sorted(a),sorted(b)
    n,m=len(x),len(y)
    grid=sorted(set(x+y))
    lo,hi=F(0),F(0)
    for l,r in zip(grid,grid[1:]):
        below=bisect_right(x,l)*m
        above=bisect_right(y,l)*n
        mi,ma=max(0,above-below),min(n*m-below,above)
        if mi:lo+=mi*(r-l)
        if ma:hi+=ma*(r-l)
    assert 0<=lo<=hi
    return lo/(n*m),hi/(n*m)


def marginal(seq,mode,fill,cap=240):
    return [[cost(x,mode,fill,cap)[i] for x in seq] for i in (0,1)]


def relevant(rows,mode,fill,cut=20,cap=240):
    d,a=arms(rows)
    (dl,dh),(al,ah)=[marginal(v,mode,fill,inf) for v in (d,a)]
    il=incidence(dl,ah,cut)[0]
    ih=incidence(dh,al,cut)[1]
    dl,dh,al,ah=([min(cap,x) for x in q] for q in (dl,dh,al,ah))
    gl,up=ideal(dl,ah)
    low,gh=ideal(dh,al)
    cost_min,cost_max=ideal(al,dh)[0],ideal(ah,dl)[1]
    net_min=avg(dl)-avg(ah)
    net_max=avg(dh)-avg(al)
    if isfinite(net_min):
        assert up-cost_max==net_min
    if isfinite(net_max):
        assert low-cost_min==net_max
    return dict(inc_min=il,inc_max=ih,gain_min=gl,gain_max=gh,
                loss_min=cost_min,loss_max=cost_max,net_min=net_min,net_max=net_max)


def policy(rows,mode,fill,cut=20,cap=240):
    n=len(rows)
    data=arms(rows)
    p=sum(forecast(x,cut) for x in rows)
    fraction=F(p,n)
    out=dict(eligible=p,eligible_share=fraction,
             eligible_denied=sum(forecast(x,cut) for x in data[0]))
    for cond,(k0,k1),tag in [(True,(0,1),"vs_never"),(False,(1,0),"vs_always")]:
        subgroup=[[x for x in arm if forecast(x,cut)==cond] for arm in data]
        mass=F(sum(map(len,subgroup)),n)
        intervals=[marginal(v,mode,fill,cap) for v in subgroup]
        for j,s in enumerate(("min","max")):
            g=intervals[k0][j]
            h=intervals[k1][1-j]
            unadjusted=sum(g,F(0))/len(data[k0])-sum(h,F(0))/len(data[k1])
            conditional=avg(g)-avg(h)
            out[tag+"_"+s]=unadjusted
            out[tag+"_std_"+s]=conditional*mass
            if cond:
                out["cost_"+s]=unadjusted/mass
                out["cost_std_"+s]=conditional
    return out


def strata(rows,mode,fill,level):
    key={"developer":lambda r:r.who,"rule":lambda r:forecast(r,20),
         "intersection":lambda r:(r.who,forecast(r,20))}[level]
    cells=defaultdict(list)
    for r in rows:cells[key(r)].append(r)
    missing_groups=0
    missing_owners=set()
    rem_cap=0
    kept=[]
    vals=defaultdict(int)
    for v in cells.values():
        n=len(v)
        if len({x.z for x in v})==1:
            missing_groups+=1
            missing_owners.update(x.who for x in v)
            rem_cap+=sum(240-cost(x,mode,fill,240)[0] if x.z else cost(x,mode,fill,240)[1] for x in v)
            continue
        kept.extend(v)
        for k,value in relevant(v,mode,fill).items():
            vals[k]+=value*n
    obs=len(kept)
    missing=len(rows)-obs
    uncond=relevant(kept,mode,fill)
    out=dict(kept=obs,omitted=missing,cells=len(cells),empty_arm_cells=missing_groups,
             affected_developers=len(missing_owners),fully_omitted_developers=len(missing_owners-{x.who for x in kept}))
    for name,cap in (("inc",1),("gain",240)):
        for ext in ("min","max"):
            label=name+"_"+ext
            w=vals[label]
            out["same_pool_"+label]=uncond[label]
            out["overlap_"+label]=w/obs
            out["all_"+label]=(w+cap*missing*(ext=="max"))/len(rows)
            if label=="gain_max":out["one_side_gain_max"]=(w+rem_cap)/len(rows)
    return out


def aggregate(rows):
    fill=impute(rows)
    effects=[]
    for tag,f in (("fill",fill),("initial",None),("0/60",(0,60)),("60/0",(60,0)),("0/0",(0,0)),("60/60",(60,60))):
        effects.append(dict(scenario=tag,**ols(rows,f)))
    summaries=[]
    for mode in MODES:
        for cut in (0,10,20,30):
            summaries.append(dict(mode=mode,cut=cut,cap=240,**relevant(rows,mode,fill,cut)))
        for cap in (120,480,inf):
            summaries.append(dict(mode=mode,cut=20,cap=cap,**relevant(rows,mode,fill,20,cap)))
    decisions=[dict(mode=m,cut=t,**policy(rows,m,fill,t)) for m in MODES for t in (10,20,30)]
    strata_records=[dict(mode=m,level=l,**strata(rows,m,fill,l))
                    for m in MODES for l in ("developer","rule","intersection")]
    deleted=[]
    for who in sorted({x.who for x in rows}):
        data=[x for x in rows if x.who!=who]
        fill=impute(data)
        v=ols(data,fill)
        record=dict(effect=v["effect"],raw=v["raw"])
        for mode in ("fill","unknown"):
            for source in (relevant(data,mode,fill),policy(data,mode,fill)):
                for key,result in source.items():
                    if key.startswith(("inc_","gain_","vs_")):
                        record[mode+"_"+key]=result
        deleted.append(record)
    ranges=[dict(measure=k,minimum=min(r[k] for r in deleted),maximum=max(r[k] for r in deleted)) for k in deleted[0]]
    sensitivity=[]
    for add in (13,37):
        n=len(rows)
        for mode in ("fill","unknown"):
            main=relevant(rows,mode,impute(rows))
            p=policy(rows,mode,impute(rows))
            values={}
            for label,src,low,high in (("inc",main,0,1),("gain",main,0,240),
                      ("vs_never",p,-240,240),("vs_always",p,-240,240)):
                for tag,limit in (("min",low),("max",high)):
                    k=label+"_"+tag
                    values[k]=(n*src[k]+add*limit)/(n+add)
            sensitivity.append(dict(mode=mode,extra=add,**values))
    return dict(effects=effects,distributions=summaries,policies=decisions,cells=strata_records,deletions=ranges,added=sensitivity)
