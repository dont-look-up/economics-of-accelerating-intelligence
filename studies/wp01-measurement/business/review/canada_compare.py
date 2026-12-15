"""Post-comparison checks for the Canadian timing exercises."""
from math import fsum
from itertools import product
from canada import COVERED,FULL,STRICT,SIZES,scores,source_data
from helpers import F, HERE, verify, rows, mean
from compare_tables import pick,lookup,read,sources
from months_review import MONTHS,QUARTER,caution,load_source,components,yearback,slope_weights

FIRST=HERE/"first"
GROUP={"strict":STRICT,"broad":COVERED,"frame":("all",),"sector":FULL,"size":SIZES}
SERIES={"payroll":"release","initial":"first","vacancy":"vacancies"}
ORDER={"direct":"original","reversed":"reversed"}
PROFILE={"none":"none","p25":"plan2025","p24":"plan2024","p26":"plan2026","u25":"used2025"}
WEIGHT={"equal":"equal","payroll":"jobs"}


def root(x,y,w):
    # Find the zero by bisection on the support function of the clipped box.
    # Inputs may be exact numbers or logs. Confirm a nonconstant witness.
    codes=list(w)
    avg=sum(w[s]*y[s] for s in codes)/sum(w.values())
    gradients={s:w[s]*(y[s]-avg) for s in codes}
    cov=sum(gradients[s]*x[s] for s in codes)
    direction=1 if cov>=0 else -1
    signed={s:float(g)*direction for s,g in gradients.items()}
    def adverse(h):
        return {s:max(0.,min(100.,float(x[s])+(-h if d>0 else h)))
                for s,d in signed.items()}
    lo,hi=0.,100.
    for _ in range(60):
        middle=(lo+hi)/2
        candidate=adverse(middle)
        if fsum(signed[s]*v for s,v in candidate.items())>0:
            lo=middle
        else:
            hi=middle
    result=adverse(hi)
    verify(abs(fsum(signed[s]*v for s,v in result.items()))<1e-7,"Radius residual")
    verify(max(result.values())-min(result.values())>1e-7,"Constant witness")
    return hi,sum(abs(float(x[s])-z)<hi-1e-8 for s,z in result.items()),result


def levels(d,yr):
    return {s:d[s,yr] for s in COVERED}


def arrangement(use,order):
    values=use.copy()
    if order=="reversed":
        values["52",2025],values["54",2025]=use["54",2025],use["52",2025]
    return values


def annual(audit):
    use,plan,grade,pay,g=source_data(audit.root/"data",{})
    first=lookup(FIRST,"ca_growth","id end")
    july=lookup(HERE/"primary","ca_labour","naics july")
    def growth(s,t):
        u=str(int(t)+1)
        rev=F(july[s,u]["prior_seph_k"])-F(july[s,t]["seph_k"])
        return pay[s],rev,*pick(first[s,u],"arithmetic printed first_log log change_vacancy")
    audit.test("ca_growth",45,"naics origin",
               "weight_k prior_revision_k arithmetic_pct printed_pct payroll_log_initial payroll_log_revised vacancy_pp",
               growth)

    first_fits=lookup(FIRST,"ca_slopes","mapping sample measure origin predictor target")
    def annual_model(order,group,weight,series,t,exposure,window):
        metric=SERIES[series]
        key=(ORDER[order],group+("_jobs" if weight=="payroll" else ""),metric,
             "change" if t=="difference" else t,"next" if exposure=="later_use" else exposure,
             {"forward":"future","previous":"prior","between":"acceleration"}.get(window,window))
        fit=pick(first_fits[key],"n slope low high low_drop high_drop")
        if t=="difference":
            return *fit,None,None
        yr=int(t)
        codes=GROUP[group]
        w={s:pay[s] if weight=="payroll" else 1. for s in codes}
        data=plan if exposure=="plan" else arrangement(use,order)
        x=levels(data,yr+int(exposure=="later_use"))
        if window=="acceleration":
            y={s:g[metric][s,yr+1]-g[metric][s,yr] for s in codes}
        else:
            y=levels(g[metric],yr+int(window=="forward"))
        radius,clipped,_=root(x,y,w)
        return *fit,radius,clipped
    audit.test("ca_slopes",432,"order group weight series origin predictor window",
               "n slope delete_min delete_max min_drop max_drop root_pp clipped",annual_model)

    def observation(order,s,t,model):
        yr=int(t)
        u=arrangement(use,order)
        x,p,target=u[s,yr],plan[s,yr],u[s,yr+1]
        pred={"flat":x,"plan":p}
        if yr==2025:
            pred.update(linear=2*x-u[s,yr-1],national_gain=x+u["all",yr]-u["all",yr-1],
                        corrected_plan=p+u["all",yr]-plan["all",yr-1])
        val=min(100,max(0,pred[model]))
        return x,p,target,grade[s,yr+1],val,target-val
    def cell(order,level,s,t,model):
        verify(s in GROUP[level],"CSBC geography")
        return observation(order,s,t,model)
    audit.test("ca_forecast_cells",259,"order level id origin forecast",
               "prior plan target letter predicted residual_pp",cell)
    def score(order,group,weight,t,model,drop=None):
        codes=[i for i in GROUP[group] if i!=drop]
        w={i:pay[i] if weight=="payroll" else 1. for i in codes}
        e={i:float(observation(order,i,t,model)[-1]) for i in codes}
        mae,b,rmse,centered,plus,equal=scores(e,w,codes)
        return len(codes),plus,equal,len(codes)-plus-equal,mae,b,rmse,centered
    audit.test("ca_forecasts",84,"order group weight origin forecast",
               "n above tied below mae_pp bias_pp rmse_pp centred_rmse_pp",score)
    def pairs(order,group,weight,t,model):
        def gap(drop):
            return (score(order,group,weight,t,model,drop)[4]-
                    score(order,group,weight,t,"plan",drop)[4])
        deleted=[gap(s) for s in GROUP[group]]
        return gap(None),min(deleted),max(deleted)
    audit.test("ca_forecast_pairs",55,"order group weight origin comparison",
               "advantage_pp delete_min delete_max",pairs)



def calendar(audit):
    sources(audit.root)
    panel,profiles,pay=load_source(audit.root)
    hist=lookup(HERE/"calendar","slopes","measure sample weight filter profile end")
    quarter=lookup(HERE/"calendar","quarter_counts","measure sample weight filter profile quarter")
    grid=lookup(HERE/"calendar","q3_windows","measure sample weight filter window end profile")
    split=lookup(HERE/"calendar","q3_shifts","measure sample weight filter window")
    timing={"Jul":"July","Aug":"August","Sep":"September","AugSep":"extra","Q3":"Q3"}
    def base(group,wt,metric,screen):
        f={"available":"pair","history":"complete","clean":"drop_E"}
        return metric,group,WEIGHT[wt],f[screen]
    def history(group,wt,metric,screen,year,end):
        d=hist[(*base(group,wt,metric,screen),year,end)]
        parts=[None]*3
        if metric=="vacancy":
            keys=[s for s in GROUP[group] if s not in d["dropped"].split("+")]
            w=pay if wt=="payroll" else {s:1 for s in keys}
            b=slope_weights(profiles[int(year)],w,keys)
            c={s:components(panel[yearback(end)][s],panel[end][s]) for s in keys}
            parts=[sum(b[s]*c[s][j] for s in keys) for j in range(3)]
        return *pick(d,"n dropped slope"),*parts
    audit.test("mo_history",864,"group weight series screen plan_year end",
               "n omitted slope vacancy_part payroll_part residual",history)
    def quarterly(group,wt,metric,screen,year,q):
        keys=(*base(group,wt,metric,screen),year)
        start=int(q[-1])*3-2
        subset=[hist[(*keys,f"{q[:4]}-{m:02d}")] for m in range(start,start+3)]
        return (len(subset),min(int(r["n"]) for r in subset),
                *pick(quarter[(*keys,q)],"positive negative"),
                mean(F(r["slope"]) for r in subset))
    audit.test("mo_quarters",288,"group weight series screen plan_year quarter",
               "n min_n positive negative mean_slope",quarterly)
    def count(key,win,yr,profile):
        months={"Jul":["07"],"Aug":["08"],"Sep":["09"],"AugSep":["08","09"],"Q3":QUARTER}
        omitted={hist[(*key,profile,yr+"-"+m)]["dropped"] for m in months[win]}
        verify(len(omitted)==1,"Moving Q3 sample")
        excluded=next(iter(omitted))
        return len(GROUP[key[1]])-(len(excluded.split("+")) if excluded else 0)
    def window(group,wt,metric,screen,win,profile,yr):
        key=base(group,wt,metric,screen)
        n=count(key,win,yr,profile)
        d=grid[(*key,timing[win],yr,profile)]
        return n,*pick(d,"slope vacancy_component filled_component discrepancy")
    audit.test("mo_grid",320,"group weight series screen window plan_year end_year",
               "n slope vacancy_part payroll_part residual",window)
    def shift(group,wt,metric,screen,win):
        key=base(group,wt,metric,screen)
        n={count(key,win,yr,p) for yr,p in product(("2025","2026"),("2024","2025"))}
        verify(len(n)==1,"Shifts under unequal support")
        d=split[(*key,timing[win])]
        return n.pop(),*pick(d,"end25_p24 end26_p25 shift time plan")
    audit.test("mo_split",80,"group weight series screen window",
               "n early late change calendar profile",shift)



def direct_solve(x,y,w,skip=None):
    # Exact elimination on the normal equations. This separate check is
    # performed after the initial prediction exercise was sealed.
    codes=[s for s in w if s!=skip]
    def dot(a,b):
        return sum(w[s]*a[s]*b[s] for s in codes)
    m=[[dot(u,v) for v in x+[y]] for u in x]
    for col in range(len(x)):
        d=m[col][col]
        verify(d>0,"Normal equations lose rank")
        m[col]=[v/d for v in m[col]]
        for i in range(len(x)):
            if i==col:
                continue
            m[i]=[z-m[i][col]*u for z,u in zip(m[i],m[col])]
    coef=[r[-1] for r in m]
    errors={s:y[s]-sum(b*v[s] for b,v in zip(coef,x)) for s in w}
    verify(all(dot(errors,v)==0 for v in x),"Normal equation discrepancy")
    return errors,coef[-1]


def cycle(audit):
    earlier=lookup(HERE/"cycle","fits","scope caution weights signal controls")
    def fitted(group,screen,wt,signal,controls):
        key=(group,{"all":"keep","clean":"clean"}[screen],WEIGHT[wt],
             PROFILE[signal],{"yes":"1","no":"0"}[controls])
        return pick(earlier[key],"n slope min_slope max_slope mae rmse")
    audit.test("ca_cycle",80,"group screen weight exposure controls",
               "n slope delete_min delete_max omitted_mae omitted_rmse",fitted)
    panel,profiles,pay=load_source(audit.root)
    use,plan,*_=source_data(audit.root/"data",{})
    q3={t:{s:mean(panel[f"{t}-{m}"][s]["vacancy_pct"] for m in QUARTER) for s in COVERED}
        for t in range(2023,2027)}
    y={s:q3[2026][s]-q3[2025][s] for s in COVERED}
    ok={s:all(not caution(panel[f"{t}-{m}"][s]) for t,m in product(q3,QUARTER))
        for s in COVERED}
    constant={s:F(1) for s in COVERED}
    # Equivalent basis in levels avoids subtracting the 2024 rate twice.
    pre=[constant,q3[2023],q3[2024]]
    def matrices(group,screen,wt,signal):
        keys=[s for s in GROUP[group] if screen=="all" or ok[s]]
        w={s:pay[s] if wt=="payroll" else F(1) for s in keys}
        if signal=="none":
            return w,[]
        return w,[levels(plan if signal[0]=="p" else use,2000+int(signal[1:]))]
    def omitted(group,screen,wt,signal,controls,drop):
        w,col=matrices(group,screen,wt,signal)
        x=(pre if controls=="yes" else [constant])+col
        e,b=direct_solve(x,y,w,drop)
        return y[drop],y[drop]-e[drop],10*b if col else None
    audit.test("ca_cycle_folds",1020,"group screen weight exposure controls omitted",
               "observed predicted slope_outside",omitted)
    def projection(group,screen,wt,signal):
        w,(x,)=matrices(group,screen,wt,signal)
        v,_=direct_solve(pre,x,w)
        u,_=direct_solve(pre,y,w)
        _,raw=direct_solve([constant,x],y,w)
        _,part=direct_solve(pre+[x],y,w)
        rv=sum(w[s]*v[s]**2 for s in w)
        mx=sum(w[s]*x[s] for s in w)/sum(w.values())
        tv=sum(w[s]*(x[s]-mx)**2 for s in w)
        r2=1-rv/tv
        residual=part*(1-r2)
        radius,clipped,endpoint=root(x,u,w)
        changed={s:F(z) for s,z in endpoint.items()}
        # A zero partial numerator alone might also eliminate all independent
        # variation. Check that the endpoint still defines a partial slope.
        _,zero=direct_solve(pre+[changed],y,w)
        verify(abs(zero)<1e-8,"Partial slope undefined or nonzero")
        return len(w),r2,10*raw,10*(raw-residual),10*residual,10*part,radius,clipped
    audit.test("ca_projection",32,"group screen weight exposure",
               "n exposure_r2 raw fitted_component residual_component partial radius_pp clipped",
               projection)



def staffing(audit):
    direct=lookup(FIRST,"ca_respond","year quarter feature")
    dates=lookup(FIRST,"ca_dates","origin")
    raw=lookup(audit.root/"data","ca_responses","year quarter")
    survey=lookup(HERE/"primary","ca_use_plan","id year")
    train=lookup(FIRST,"ca_training","group attribute")
    stress=lookup(FIRST,"ca_unknown","year quarter")
    def values(y,q,item):
        k={"any":"directional","substantial":"at_least_moderate"}.get(item,item)
        use=F(survey["all",y]["used" if q=="2" else "plan"])
        if (y,q,k) in direct:
            d=direct[y,q,k]
            v=F(d["conditional_pct"])
        else:
            v=F(raw[y,q][k])
        known=direct.get((y,q,k+"_known"))
        extra=pick(known,"conditional_pct frame_equivalent") if known else (None,None)
        return use,v,use*v/100,*extra
    audit.test("ca_direct",48,"year quarter item",
               "use_pct conditional_pct equivalent_pct known_pct known_equivalent_pct",values)
    def change(q,item):
        a,x,p,*_=values("2024",q,item)
        b,y,r,*_=values("2025",q,item)
        return y-x,r-p,(b-a)*(x+y)/200,(y-x)*(a+b)/200
    audit.test("ca_direct_change",24,"quarter item",
               "conditional_change_pp frame_change_pp adoption_pp conditional_pp",change)
    def stress_test(t):
        reduction=values(t,"2","substantial")[1]
        return (stress[t,"2"]["assumed_missing_threshold"],
                max(0,reduction-values(t,"2","down")[1]),
                max(0,reduction+values(t,"2","same")[1]-100))
    audit.test("ca_direct_stress",2,"year",
               "balance_erasing_missing_pct minimum_task_no_fall_pct minimum_task_same_pct",
               stress_test)
    def forecast(t,item,base):
        k={"conditional":1,"equivalent":2,"known":3,"known_equivalent":4}[base]
        old=values(t,"2",item)[k if k<=2 else k-2]
        target=values(str(int(t)+1),"2",item)[k if k<=2 else k-2]
        projected=F(values(t,"3",item)[k])
        return old,projected,target,target-projected,target-old,abs(target-old)-abs(target-projected)
    audit.test("ca_plan_match",28,"origin item base",
               "previous plan next_observed next_less_plan_pp next_less_previous_pp plan_error_advantage_pp",
               forecast)
    audit.test("ca_windows",2,"origin",
               "overlap_min_days overlap_max_days actual_less_plan_pp undecided_conversion_pct actual_less_prior_pp",
               lambda t:pick(dates[t,],"min_overlap_days max_overlap_days plan_error unsure_conversion persistence_error"))
    audit.test("ca_training",10,"size item","use_pct conditional_pct equivalent_pct",
               lambda s,k:(survey[s,"2026"]["used"],*pick(train[s,k],"conditional frame_equivalent")))

