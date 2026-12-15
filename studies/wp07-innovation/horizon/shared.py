"""Exploratory common-slope restriction. Only M informs the shared slope."""
from math import fsum, log, log2
from extract import compress, read, require, sigmoid, write
from replay import ROSTER, chosen, comparison, day, fit, load, select


def offset(points, slope):
    lo, hi = -90.,90.
    for _ in range(55):
        mid=(lo+hi)/2
        if fsum(w*sigmoid(mid+slope*x)-y for x,w,y in points)>0:
            hi=mid
        else:
            lo=mid
    require(abs(fsum(w*sigmoid(mid+slope*x)-y for x,w,y in points))<1e-12,
            "conditional intercept")
    return mid


def pool(blocks):
    def score(b):
        def gradient(points):
            a=offset(points,b)
            return 1.e-5*b + fsum(x*(w*sigmoid(a+b*x)-y) for x,w,y in points)
        return fsum(gradient(points) for points in blocks)
    lo, hi=-5.,0.
    require(score(lo)<0<score(hi), "pooled root outside bracket")
    for _ in range(47):
        mid=(lo+hi)/2
        if score(mid)>0:
            hi=mid
        else:
            lo=mid
    require(abs(score(mid))<1e-10,"shared score")
    return mid


def generate(inputs, source):
    # Caller has already checked both SHA-256 and Git blob identifiers.
    data=load(source)
    result=[]
    for v in ("M","L0"):
        raw=read(inputs,v)
        blocks={}
        for r in select(data,v):
            if not (r["key"] in ROSTER if v=="M" else day(r)>0):
                continue
            g=raw[r["alias"]]
            total=fsum(r.inv for r in g)
            blocks[r["key"]]=compress(g,[u.inv/total for u in g])
        if v=="M":
            require(tuple(blocks)==ROSTER, "pool training")
            b=pool(list(blocks.values()))
        for k,x in blocks.items():
            result.append(dict(vintage=v,key=k,intercept=offset(x,b),slope=b))
    write(source,"shared.csv",result)
    from replay import read as read_meta
    aliases=[r for r in read_meta(source,"january.csv") if r["flagged"]!="0"]
    one,=aliases
    key=one["key"]
    old=read(inputs,"J")[key]
    total=fsum(r.inv for r in old)
    score=offset(compress(old,[u.inv/total for u in old]),b)
    write(source,"offset.csv",[dict(key=key,intercept=score,slope=b)])


def analyze(source,out):
    from replay import read as table
    shared=table(source,"shared.csv")
    require(len(shared)==26 and len({r["slope"] for r in shared})==1,"shared coefficients")
    data=load(source)
    result=[]
    for s in ("late","early","equal","shared"):
        if s=="shared":
            panel=[{**data[z["vintage"],"all","archive",z["key"]],**z} for z in shared]
            train=[r for r in panel if r["vintage"]=="M"]
            later=[r for r in panel if r["vintage"]=="L0"]
        else:
            train=[data["M","all",s,k] for k in ROSTER]
            later=[r for r in select(data,"L0",s) if day(r)>0]
        require(tuple(r["key"] for r in train)==ROSTER and len(later)==15, "projection roster")
        for group in ("primary","broad"):
            test=[r for r in later if group=="broad" or chosen(r)]
            for method in ("flat","ols","published"):
                for p in (80,50):
                    metrics=comparison(train,test,p,method)
                    result.append(dict(spec=s,group=group,method=method,p=p,
                                  fit_days=1/fit(train,p).slope,**metrics))
                a,b=result[-2:]
                if s=="shared" and method!="published":
                    require(all(abs(a[k]-b[k])<1e-9 for k in
                                ("mae","flat_mae","fit_days","signed_mean","signed_median")),
                            "common slope identity")
    write(out,"common.csv",result)
    from replay import horizon
    old,=[r for r in table(source,"january.csv") if r["flagged"]!="0"]
    name=old["key"]
    new=data["L0","all","archive",name]
    sj,=table(source,"offset.csv")
    sl,=[r for r in shared if r["key"]==name]
    require(sj["key"]==name and sj["slope"]==sl["slope"], "offset alias or slope")
    require(old["changed_scores"]==old["from_zero"]=="5" and int(old["changed_tasks"])==2
            and float(old["old_success"])<float(old["new_success"]), "upward shifts")
    x=(float(old["intercept"])-float(new["intercept"]))/(float(new["slope"])-float(old["slope"]))
    pivot=100*sigmoid(float(old["intercept"])+float(old["slope"])*x)
    require(50 < pivot < 80, "crossing outside headline interval")
    points=[]
    grid=sorted([*range(40,96),pivot])
    for p in grid:
        y,z=[horizon(r,p) for r in (old,new)]
        c,d=[horizon(r,p) for r in (sj,sl)]
        require(abs((d-c)-(horizon(sl,50)-horizon(sj,50)))<1e-10 and d>c, "shared response")
        require(min(y,z,c,d)>log2(float(new["minimum"])) and
                max(y,z,c,d)<log2(float(new["maximum"])), "extrapolated crossing")
        if p==pivot:
            require(abs(y-z)<1e-10 and abs(y-x)<1e-10, "bad intersection")
        points.append(dict(p=p, january=2**y, march=2**z, percent=100*(2**(z-y)-1),
                           shared_january=2**c,shared_march=2**d,shared_percent=100*(2**(d-c)-1),
                           pivot=int(p==pivot)))
    write(out,"crossing.csv",points)
