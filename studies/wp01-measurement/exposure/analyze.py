"""Offline comparison of recorded national exposure and use. See design.md and README.md."""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations
from math import fsum
from pathlib import Path
from statistics import fmean, median

from inputs import ROOT, PINS, world_folder, verify, indexed, read, write, check, digest
from work_use import work_results
from ranking import boxes, certify, corr, pair_counts, precedes, ranks, stats, worst

WX = ("population","age","employment","gdp")
LAC = "Latin America & Caribbean"
CASES = (("point",0,0,False), ("rounding",50,5,False), ("moderate",5000,100,False),
         ("stress",10000,200,False), ("stress_free",10000,200,True),
         ("free_only",0,0,True))
XUNIT, YUNIT = 1000000, 100


def units(v, unit):
    z = Decimal(str(v))*unit
    check(z == z.to_integral_value(), f"center precision {v}")
    return int(z)


def task_scores():
    """Grant equal weight to scored occupations within two-digit cells. Test alternatives."""
    group = defaultdict(list)
    audit = []
    for r in read(ROOT/"data/occupation.csv"):
        k = r["isco4"]
        m, n = float(r["published_mean"]), int(r["tasks"])
        task_mean = float(r["task_sum"])/n
        g = int(r["gradient4"])
        audit.append(dict(isco4=k, published=m, raw=task_mean, gap=m-task_mean,
                          outside_half_unit=abs(m-task_mean) > .00500000001))
        group[k[:2]].append((m, task_mean, n, g))
    scores = {}
    for k, data in sorted(group.items()):
        m, raw, n, g = zip(*data)
        scores[k] = dict(n4=len(m), ntasks=sum(n), published=fmean(m), reraw=fmean(raw),
                         pooled=fsum(t*u for t,u in zip(n,raw))/sum(n),
                         lo=min(m), hi=max(m), gmin=min(g), gmax=max(g), g_equal=fmean(g))
    check(len(scores) == 40, "invalid score matrix")
    return scores, audit


def extract():
    scores, audit = task_scores()
    weights = indexed(read(ROOT/"data/weights.csv"))
    exposure = {}
    for r in read(ROOT/"data/exposure.csv"):
        c = "XKX" if r["code"] == "KOS" else r["code"]
        check(c not in exposure, "code collision")
        q = {k:(float(v) if v else None) for k,v in r.items() if k not in ("code","quality")}
        q.update(quality=r["quality"], original=r["code"])
        if c in weights or r["code"] in weights:
            row = weights[r["code"]]
            w = {k:float(v) for k,v in row.items() if k != "code" and v != ""}
            check(w.keys() <= scores.keys() and len(w) == q["cells"], "cell count")
            check(abs(fsum(w.values())-1) < 1e-10, "weights not normalized")
            check(abs(fsum(v for k,v in w.items() if int(k)<50)-q["wc"]) < 1e-10,
                  "composition disagreement")
            for var in ("published","reraw","pooled","lo","hi","gmin","gmax","g_equal"):
                q[var] = fsum(p*scores[k][var] for k,p in w.items())
            q["gap"] = q["published"]-q["x"]
            q["flag"] = abs(q["gap"]) > .0000500001
        exposure[c] = q
    return exposure, scores, audit


def load(global_dir):
    for f,h in PINS.items():
        verify(ROOT/f,h)
    g = world_folder(global_dir)
    frame, eu = indexed(read(g/"data/frame.csv")), indexed(read(g/"data/europe.csv"))
    marked = {c for row in read(g/"imputation/flags.csv") for c in row["codes_with_marker"].split()}
    check(len(marked) == 36, "unexpected imputation flags")
    exp, scores, audit = extract()
    ms = {k for k,r in frame.items() if r["q2_26"]}
    check(all((c in marked) == bool(frame[c]["repeated"]) for c in ms), "flag alignment")
    countries = {k for k,r in eu.items() if r["eu"]=="1"}
    region = indexed(read(ROOT/"data/lac.csv"))
    early = indexed(read(ROOT/"data/wp121.csv"))
    check(len(region)==21 and len(early)==15 and early.keys() <= region.keys(), "regional panels")
    for c,r in region.items():
        check(c == "MSR" or frame[c]["region"] == LAC, "unexpected chart key")
        check(abs(sum(float(r[k]) for k in ("automation","augmentation","uncertain"))
                  -float(r["total"])) < 1e-10, f"chart labels {c}")
    identity = set(exp) | ms | countries | set(region)
    data = {}
    for c in sorted(identity):
        f = frame.get(c,{})
        r = dict(exp.get(c,{}))
        r.update(marker=c in marked, in_eu=c in countries, core=c in exp and r["quality"]!="low",
                 region=f.get("region"), income=f.get("wdi_income_group"), status=f.get("status"))
        for k in (*WX,"h1_25","h2_25","q1_26","q2_26","prior_q1_26"):
            r[k] = float(f[k]) if f.get(k) else None
        r["gdppc"] = r["gdp"]/r["population"] if r["population"] and r["gdp"] else None
        for k in ("persons","firms","firms_later"):
            r[k] = float(eu[c][k]) if c in countries and eu[c][k] else None
        if c in region:
            for k in ("total","automation","augmentation","uncertain"):
                r[k] = float(region[c][k])
        if c in early:
            r["early_total"] = float(early[c]["display_total"])
        data[c] = r
    return data, {k:float(frame["WLD"][k]) for k in WX}, scores, audit


def col(data, ids, key):
    q = {c:data[c].get(key) for c in sorted(ids)}
    check(all(v is not None for v in q.values()), f"missing {key} in requested panel")
    return q


def subset(data, ids, *keys):
    return {c for c in ids if all(data[c].get(key) is not None for key in keys)}


def run(out, global_dir=None):
    d, world, scores, audit = load(global_dir)
    out.mkdir(parents=True,exist_ok=True)
    files = []
    def save(name, rows):
        filename = name + ".csv"
        write(out/filename, rows)
        files.append(filename)
    save("task_audit",audit)
    save("groups",(dict(isco2=k, **v) for k,v in sorted(scores.items())))
    x_all = {k for k,r in d.items() if r["core"]}
    ms = subset(d, d, "q2_26")
    broad = subset(d, ms, "x")
    core = x_all & ms
    marked = {c for c in core if d[c]["marker"]}
    wages = subset(d,core,"enriched","mechanism")
    eu = {c for c in d if d[c]["in_eu"]} & x_all
    common_eu = eu & ms
    lac = {c for c in core if d[c]["region"] == LAC}
    chart = subset(d,ms,"total")
    allweights = subset(d,core,*WX)
    check((len(ms),len(x_all),len(core),len(broad)) == (147,141,107,110), "frame counts")
    check(len(marked) == 24 and len(chart)==17 and len(lac)==19, "sub-sample counts")
    check(len(eu)==25 and len(common_eu)==21, "EU sample counts")
    def field(c,key):
        return d[c].get(key)
    def select(ids, pred):
        return {c for c in ids if pred(d[c])}

    def joinrow(c):
        return dict(code=c,source_code=field(c,"original"), exposure=c in x_all,
                    ms=c in ms, extended=c in broad, main=c in core, unflagged=c in core-marked,
                    allweights=c in allweights, wage_common=c in wages, eu=field(c,"in_eu"),
                    eu_survey=c in eu,eu_common=c in common_eu, regional17=c in chart,
                    **{k:field(c,k) for k in ("marker","status","region","income","quality",
                                              "year","coverage","cells","x","q2_26")})
    save("join",(joinrow(c) for c in sorted(d)))
    def score_row(c):
        keys = ("x","published","gap","flag","reraw","pooled","lo","hi","gmin","gmax","g_equal")
        return dict(code=c, matched=c in core, **{k:field(c,k) for k in keys})
    save("rebuild",(score_row(c) for c in sorted(x_all)))
    def disagree(c,a,b):
        return None if field(c,a) is None or field(c,b) is None else field(c,a) != field(c,b)
    def wage_row(c):
        return dict(code=c, matched=c in core, common=c in wages,
                    **{k:field(c,k) for k in ("x","m_x","enriched","mechanism","e_year","m_year","m_coverage")},
                    diff_x=disagree(c,"x","m_x"), diff_w=disagree(c,"enriched","mechanism"),
                    diff_year=disagree(c,"e_year","m_year"))
    save("wages",(wage_row(c) for c in sorted(subset(d,x_all,"enriched"))))
    rank_results, membership, loo = [], [], []
    def compare(name, ids, x="x", y="q2_26", leave=False):
        xv,yv = col(d,ids,x),col(d,ids,y)
        res=stats(xv,yv)
        rank_results.append(dict(case=name,x=x,y=y,**res))
        membership.append(dict(case=name,codes=" ".join(sorted(ids))))
        if leave:
            for c in sorted(ids):
                part=ids-{c}
                s=stats(col(d,part,x),col(d,part,y))
                loo.append(dict(case=name,omitted=c,**{k:s[k] for k in
                                 ("n","strict","discordant","reversal","tau","rho","top_common")}))
        return res
    primary=compare("primary",core,leave=True)
    for y in ("prior_q1_26","h1_25","h2_25","q1_26"):
        benchmark=compare(y,core,y=y)
        if y=="prior_q1_26":
            check(abs(benchmark["rho"]-.8035469551902152)<1e-12, "benchmark mismatch")
    for name,ids in (
        ("extended",broad), ("unflagged",core-marked), ("economic",select(core,lambda r:r["status"]=="in frame")),
        ("high",select(core,lambda r:r["quality"]=="high")),
        ("since2022",select(core,lambda r:r["year"]>=2022)),
        ("through2022",select(core,lambda r:r["year"]<=2022)),
        ("all_weights",allweights),
        ("exclude_four",core-{"USA","CHN","IND","DEU"})):
        compare(name,ids)
    for c in ("USA","CHN","IND","DEU"):
        if c in core:
            compare("omit_"+c,core-{c})
    for x in ("published","reraw","pooled","g_equal","wc"):
        compare("sensitivity_"+x,core,x)
    for key in ("region","income"):
        for group in sorted(set(col(d,core,key).values())):
            ids={c for c in core if field(c,key)==group}
            if len(ids)>=5:
                compare(group,ids,leave=ids==lac)
                if len(ids-marked)>=5:
                    compare(group+" unflagged",ids-marked)
    for name,ids in (("common",wages),
                     ("recent",select(wages,lambda r:min(r["e_year"],r["m_year"])>=2022)),
                     ("agree",{c for c in wages if not disagree(c,"enriched","mechanism")}),
                     ("all_agree",{c for c in wages if not any(
                         [disagree(c,"enriched","mechanism"),disagree(c,"x","m_x"),disagree(c,"e_year","m_year")])})):
        for x in ("x","enriched","mechanism","m_x"):
            compare("wage_"+name+"_"+x,ids,x)
    for name,ids in (("survey",eu),("common",common_eu),("without_NLD",common_eu-{"NLD"})):
        ys=("persons","firms","firms_later") if name=="survey" else ("h1_25","persons","firms","firms_later")
        for y in ys:
            compare("eu_"+name+"_"+y,ids,y=y,leave=name=="common" and y!="firms_later")
    for name, ids in (("figure",chart), ("matched",chart & core), ("unflagged",chart-marked)):
        for x in ("total","automation","augmentation","uncertain"):
            compare("lac_"+name+"_"+x,ids,x,leave=name=="figure" and x!="uncertain")
        if ids <= core:
            compare("lac_"+name+"_x",ids)
    old=subset(d,chart,"early_total")
    check(old == chart-marked, "early-label overlap")
    compare("lac_old_total",old,"early_total")
    compare("lac_old_new",old,"early_total","total")
    compare("lac_unflagged_common_x",old & core)
    for k in ("total","automation","augmentation"):
        compare("lac_unflagged_common_"+k,old & core,k)
    save("comparisons",rank_results)
    save("members",membership)
    save("leave_one",loo)
    more(d,core,world,allweights,marked,eu,chart,save)
    certificates(d,core,marked,save)
    work_results(d,save)
    with (out/"SHA256SUMS").open("w",encoding="utf-8",newline="\n") as f:
        for name in sorted(files):
            print(digest(out/name),name,sep="  ",file=f)
    print(f"Q1 rank benchmark verified. Q2 n={len(core)}, rho={primary['rho']:.8f}, "
          f"reversals={primary['discordant']}/{primary['strict']}. {len(files)} output tables.")

def more(d,core,world,allweights,marked,eu,chart,save):
    weighted=[]
    panels=[("available",core),("strict",allweights),
            ("strict_no4",allweights-{"USA","CHN","IND","DEU"}),
            ("strict_unflagged",allweights-marked)]
    for entry,panel in panels:
        for k in WX:
            ids=subset(d,panel,k)
            x,y,w=col(d,ids,"x"),col(d,ids,"q2_26"),col(d,ids,k)
            a,b=pair_counts(x,y),pair_counts(x,y,w)
            weighted.append(dict(panel=entry,weight=k,n=len(ids),missing=" ".join(sorted(panel-ids)),
                                 numerator=fsum(w.values()),world=world[k],coverage=fsum(w.values())/world[k],
                                 raw_pairs=a["strict"],raw_reversed=a["discordant"],raw=a["reversal"],
                                 weighted_pairs=b["strict"],weighted_reversed=b["discordant"],
                                 reversal=b["reversal"],tau=b["tau"]))
    save("weights",weighted)
    partition=[]
    for name,ids in (("core",core),("unflagged",core-marked)):
        x,y=col(d,ids,"x"),col(d,ids,"q2_26")
        for g in ("income","region"):
            for same in (True,False):
                result=pair_counts(x,y,keep=lambda i,j:(d[i][g]==d[j][g])==same)
                partition.append(dict(sample=name,partition=g,scope=("within" if same else "between"),**result))
    save("partition",partition)
    adjusted=[]
    for name,ids in (("core",core),("unflagged",core-marked),("strict",allweights),
                     ("lac",{c for c in core if d[c]["region"]==LAC})):
        a=subset(d,ids,"wc","x","gdppc")
        control=col(d,a,"gdppc")
        for f in ("x","wc"):
            x,y=col(d,a,f),col(d,a,"q2_26")
            adjusted.append(dict(sample=name,n=len(a),x=f,raw=corr(x,y),partial=corr(x,y,control),
                                 x_gdp=corr(x,control),y_gdp=corr(y,control),x_wc=corr(x,col(d,a,"wc")),
                                 without=" ".join(sorted(ids-a))))
    save("partial",adjusted)

    rows=[]
    for sample,ids,keys in (("primary",core,("x","q2_26")),
                           ("survey",eu,("x","persons","firms")),
                           ("eu_common",eu&core,("x","h1_25","persons","firms")),
                           ("lac17",chart,("total","automation","augmentation","uncertain","q2_26"))):
        for key in keys:
            values=col(d,ids,key)
            for c,r in ranks(values).items():
                rows.append(dict(sample=sample,variable=key,code=c,value=values[c],highest_first=len(ids)+1-r))
    save("ranks",rows)
    chart_checks=[]
    for var in ("automation","augmentation","uncertain","total"):
        x={k:units(d[k][var],100) for k in chart}
        y={k:units(d[k]["q2_26"],100) for k in chart}
        for name,r,s,free in (("point",0,0,set()),("rounding",50,5,set()),
                              ("rounding_free",50,5,chart&marked)):
            b=boxes(x,y,r,s,free,10000,10000)
            succ,keep,forced=certify(b)
            chart_checks.append(dict(variable=var,case=name,n=len(chart),forced=forced,
                                     removed=len(succ),kept=len(keep)))
    save("regional_intervals",chart_checks)


def certificates(d,core,marked,save):
    x={k:units(d[k]["x"],XUNIT) for k in core}
    y={k:units(d[k]["q2_26"],YUNIT) for k in core}
    table,cert,boxes_by_case=[],[],{}
    for name,r,s,free_marker in CASES:
        free=marked if free_marker else set()
        b=boxes(x,y,r,s,free,XUNIT,100*YUNIT)
        boxes_by_case[name]=b
        succ,keep,forced=certify(b)
        worst_gap,a,h=worst(b,y,free)
        # Worst adverse half-gap may be half an integer unit. Double precision grid first.
        bx=boxes(x,{k:2*v for k,v in y.items()},r,worst_gap,free,XUNIT,200*YUNIT)
        check(not certify(bx)[0], "radius should attain full feasibility")
        if worst_gap:
            bx=boxes(x,{k:2*v for k,v in y.items()},r,worst_gap-1,free,XUNIT,200*YUNIT)
            check(bool(certify(bx)[0]), "smaller radius should fail")
        table.append(dict(case=name,n=len(core),x_radius=r/XUNIT,y_radius=s/YUNIT,
                          unrestricted=len(free),forced=forced,removed=len(succ),kept=len(keep),
                          share_deleted=len(succ)/len(core),min_y_radius=worst_gap/(2*YUNIT),
                          lower_x=a,higher_x=h,gap=worst_gap/YUNIT))
        for c in sorted(core):
            l,u,v,w=b[c]
            order,p,q=keep.get(c,(None,None,None))
            cert.append(dict(case=name,code=c,xmin=l,xmax=u,ymin=v,ymax=w,
                             chain_successor=succ.get(c),order=order,xstar=p,ystar=q))
    save("intervals",table)
    save("certificates",cert)

    def pair(i,j):
        if x[i]>x[j]:
            i,j=j,i
        def sgn(z):
            return (z>0)-(z<0)
        row=dict(left=i,right=j,dx=(x[j]-x[i])/XUNIT,dy=(y[j]-y[i])/YUNIT,
                 order=sgn(x[j]-x[i])*sgn(y[j]-y[i]),same_income=d[i]["income"]==d[j]["income"],
                 same_region=d[i]["region"]==d[j]["region"])
        row.update({k:precedes(b[i],b[j]) for k,b in boxes_by_case.items()})
        return row
    save("pairs",(pair(i,j) for i,j in combinations(sorted(core),2)))

    # Exploratory: sensitivity to unobserved employment within two-digit cells.
    # Round exposure extrema OUTWARD on a 1e-10 grid. Approximation affects only this extension.
    from math import floor,ceil
    grid=10**10
    extra=[]
    for lam in (0,.05,.1,.25,.5,1):
        b={}
        for c in core:
            r=d[c]
            lo=(1-lam)*r["published"]+lam*r["lo"]
            hi=(1-lam)*r["published"]+lam*r["hi"]
            b[c]=(floor(grid*lo),ceil(grid*hi),y[c],y[c])
        succ,keep,forced=certify(b)
        f={i:(box[0],box[1],0,100*YUNIT) if i in marked else box for i,box in b.items()}
        f_succ,_,f_forced=certify(f)
        extra.append(dict(lambda_fraction=lam,forced=forced,removed=len(succ),kept=len(keep),
                          forced_free=f_forced,removed_free=len(f_succ),
                          max_lower=max(r[0] for r in b.values())/grid,
                          min_upper=min(r[1] for r in b.values())/grid))
    save("composition",extra)
    stress=boxes_by_case["stress_free"]
    major=[]
    for c in sorted(core):
        ids=core-{c}
        for name in ("point","stress_free"):
            b={i:boxes_by_case[name][i] for i in ids}
            succ,keep,forced=certify(b)
            gap,low,high=worst(b,y,marked if name=="stress_free" else set())
            major.append(dict(case=name,omitted=c,n=len(ids),forced=forced,removed=len(succ),
                              kept=len(keep),min_y_radius=gap/(2*YUNIT),lower_x=low,higher_x=high))
    save("omit_intervals",major)
    p=boxes_by_case["point"]
    check(sum(precedes(p[i],p[j]) for i in core for j in core)==pair_counts(x,y)["discordant"],
          "point reversals")
    rows=[]
    for c in sorted(core):
        # Scatterplot and exact comparisons. Ascending coordinates, no random jitter.
        rows.append(dict(code=c,x=d[c]["x"],use=d[c]["q2_26"],marker=d[c]["marker"],
                         forced_out=sum(precedes(stress[c],stress[j]) for j in core),
                         forced_in=sum(precedes(stress[j],stress[c]) for j in core)))
    save("plot",rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--global-dir",type=Path)
    parser.add_argument("--out",type=Path,default=ROOT/"results")
    args=parser.parse_args()
    run(args.out,args.global_dir)
