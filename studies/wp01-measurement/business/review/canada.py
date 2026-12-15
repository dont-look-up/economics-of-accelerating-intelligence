"""Independent CSBC forecasts and WLS via pairwise differences."""
from itertools import combinations, product
from math import log, sqrt, isclose, fsum
from helpers import F, HERE, verify, rows, table, hull

STRICT=("21","23","31-33","41","44-45","48-49","51","53","54","56","71","72")
COVERED=STRICT+("52","62","81")
FULL=COVERED+("11",)
SIZES=("1-4","5-19","20-99","100+")


def ratio(n,d):
    return 100*(n/d-1)


def source_data(base,out):
    p=HERE/"primary"
    measured={(r["naics"],int(r["july"])):r for r in rows(p,"ca_labour","naics vacancies_flag rate_flag")}
    observed=list(rows(base,"ca_labour","naics vacancies_flag rate_flag"))
    need={(s,y) for s in COVERED for y in range(2023,2027)}
    verify(need==set(measured) and len(observed)==len(need),"Canada monthly support")
    for r in observed:
        verify(r==measured[r["naics"],r["july"]],"Daily table extraction")
    use,plan,grades={},{},{}
    for r in rows(p,"ca_use_plan","id letter"):
        key=(r["id"],int(r["year"]))
        use[key],plan[key],grades[key]=r["used"],r["plan"],r["letter"]
    verify({(s,y) for s in FULL+SIZES+("all",) for y in (2024,2025,2026)}==set(use),
           "CSBC full coverage")
    for name,look in [("ca_use",use),("ca_plans",plan)]:
        seen=set()
        for r in rows(base,name,"level id grade"):
            k=(r["id"],r["year"])
            verify(r["yes_pct"]==look[k] and
                   ("grade" not in r or r["grade"]==grades[k]),"CSBC source rows")
            seen.add(k)
        verify(seen==set(use),"CSBC cells")
    for r in rows(base,"ca_waves","from to"):
        source=(use if r["quarter"]==2 else plan)
        verify(source["all",r["year"]]==r["yes"],"CSBC national rates")
    w={s:float(measured[s,2025]["prior_seph_k"]) for s in COVERED}
    growth={"release":{},"first":{},"vacancies":{}}
    data=[]
    for (s,y),r in sorted(measured.items()):
        a,b,orig,x,z,v=[r[k] for k in ("prior_seph_k","seph_k","seph_yoy_pct",
                                        "jvws_payroll_k","vacancies_k","vacancy_pct")]
        half=F(1,20)
        # Each monthly estimate is printed at 0.1 thousand, each rate
        # at 0.1 points. Check intersection with the rounded ratio band.
        verify(ratio(b-half,a+half)<=orig+half and ratio(b+half,a-half)>=orig-half,
               "SEPH annual arithmetic rate")
        verify(100*(z-half)/(x+z)<=v+half and 100*(z+half)/(x+z)>=v-half,
               "JVWS vacancies over filled + unfilled")
        g=growth["release"][s,y]=100*log(float(b/a))
        first=vac=None
        if y>=2024:
            old=measured[s,y-1]
            first=growth["first"][s,y]=100*log(float(b/old["seph_k"]))
            vac=growth["vacancies"][s,y]=float(v-old["vacancy_pct"])
        data.append([s,y,orig,ratio(b,a),g,first,vac,r["rate_flag"]])
    table(out,"ca_growth","id end printed arithmetic log first_log change_vacancy rate_grade",data)
    return use,plan,grades,w,growth


def avg(d,w,subset):
    return fsum(w[i]*d[i] for i in subset)/fsum(w[i] for i in subset)


def scores(errors,w,codes):
    bias=avg(errors,w,codes)
    mae=avg({i:abs(errors[i]) for i in codes},w,codes)
    mse=avg({i:errors[i]**2 for i in codes},w,codes)
    variance=avg({i:(errors[i]-bias)**2 for i in codes},w,codes)
    verify(isclose(mse,bias*bias+variance,abs_tol=1e-10),"Score decomposition")
    return [mae,bias,sqrt(mse),sqrt(variance),sum(errors[i]>0 for i in codes),
            sum(errors[i]==0 for i in codes)]


def forecast(out,u,p,w,version):
    rows_by_model=[]
    omissions=[]
    for y in (2024,2025):
        for sample,codes in [("frame",("all",)),("size",SIZES),("all",FULL),("strict",STRICT),
                            ("strict_jobs",STRICT)]:
            weights=w if sample=="strict_jobs" else {s:1.0 for s in codes}
            predictions={"plan":{s:p[s,y] for s in codes},
                         "base":{s:u[s,y] for s in codes}}
            if y==2025:
                gain=u["all",2025]-u["all",2024]
                miss=u["all",2025]-p["all",2024]
                predictions.update({
                    "national_gain":{s:u[s,y]+gain for s in codes},
                    "own_trend":{s:2*u[s,y]-u[s,y-1] for s in codes},
                    "last_miss":{s:p[s,y]+miss for s in codes}})
            errors={m:{s:float(u[s,y+1]-min(100,max(0,by_code[s]))) for s in codes}
                    for m,by_code in predictions.items()}
            for m,d in errors.items():
                measures=scores(d,weights,codes)
                if len(codes)>1:
                    dropped=[(j,scores(d,weights,[s for s in codes if s!=j])) for j in codes]
                    scores1=[z[0] for _,z in dropped]
                    limits=[*hull(scores1),*hull(z[3] for _,z in dropped)]
                    if m!="plan":
                        compare=[]
                        for j,z in dropped:
                            plan=scores(errors["plan"],weights,[s for s in codes if s!=j])
                            compare.append([plan[0]-z[0],plan[3]-z[3]])
                        omissions.append([version,y,sample,m,*hull(z[0] for z in compare),
                                          *hull(z[1] for z in compare)])
                else:
                    limits=[None]*4
                rows_by_model.append([version,y,sample,m,len(codes),*measures,*limits])
    out[0].extend(rows_by_model)
    out[1].extend(omissions)


def slope(x,y,w,codes):
    # Pair formula does not require centering. The naive pairwise sample
    # size is not used for inference. Compare to a centered calculation.
    a=[(w[i]*w[j],x[i]-x[j],y[i]-y[j]) for i,j in combinations(codes,2)]
    val=10*fsum(v*dx*dy for v,dx,dy in a)/fsum(v*dx*dx for v,dx,dy in a)
    mx,my=avg(x,w,codes),avg(y,w,codes)
    direct=10*fsum(w[i]*(x[i]-mx)*(y[i]-my) for i in codes)/fsum(w[i]*(x[i]-mx)**2 for i in codes)
    verify(abs(val-direct)<1e-8,"Pair slope disagreement")
    return val


def association(out,u,p,w,changes,version):
    def levels(values,y):
        return {s:float(values[s,y]) for s in COVERED}
    def subtract(a,b):
        return {s:a[s]-b[s] for s in a}
    def record(sample,codes,ww,metric,year,predictor,outcome,x,y):
        value=slope(x,y,ww,codes)
        dropped=[(slope(x,y,ww,[j for j in codes if j!=i]),i) for i in codes]
        low,lo_id=min(dropped)
        high,hi_id=max(dropped)
        out.append([version,sample,metric,year,predictor,outcome,len(codes),value,
                    low,high,lo_id,hi_id,sum(v<0 for v,_ in dropped)])
    for metric,g in changes.items():
        for domain,base in (("strict",STRICT),("broad",COVERED)):
            for jobs in (False,True):
                ww=w if jobs else {i:1 for i in base}
                sample=domain+("_jobs" if jobs else "")
                for y in (2024,2025):
                    future,prior=levels(g,y+1),levels(g,y)
                    signals={"plan":levels(p,y),"use":levels(u,y),"next":levels(u,y+1)}
                    for kind,x in signals.items():
                        for label,target in (("future",future),("prior",prior),
                                             ("acceleration",subtract(future,prior))):
                            record(sample,base,ww,metric,y,kind,label,x,target)
                        b=[r[7] for r in out[-3:]]
                        verify(abs(b[0]-b[1]-b[2])<1e-8,"Difference in slopes")
                record(sample,base,ww,metric,2026,"plan","prior",levels(p,2026),levels(g,2026))
                for kind,d,year in (("plan",p,2025),("use",u,2025),("next",u,2026)):
                    record(sample,base,ww,metric,"change",kind,"acceleration",
                           subtract(levels(d,year),levels(d,year-1)),
                           subtract(levels(g,2026),levels(g,2025)))


def calculate(base,out):
    observed,plan,grades,w,changes=source_data(base,out)
    forecasts=[[],[]]
    slopes=[]
    for version in ("original","reversed"):
        use=observed.copy()
        if version=="reversed":
            use["52",2025],use["54",2025]=observed["54",2025],observed["52",2025]
        forecast(forecasts,use,plan,w,version)
        association(slopes,use,plan,w,changes,version)
    table(out,"ca_scores","mapping origin sample forecast n mae bias rmse centered positive zero mae_low mae_high centered_low centered_high",forecasts[0])
    table(out,"ca_score_omission","mapping origin sample comparator mae_gap_low mae_gap_high centered_gap_low centered_gap_high",forecasts[1])
    table(out,"ca_slopes","mapping sample measure origin predictor target n slope low high low_drop high_drop negative_deletions",slopes)
