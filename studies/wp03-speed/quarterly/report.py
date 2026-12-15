"""Publication rows, plotted observations and data-derived counts."""
from collections import Counter
from statistics import mean,median
from processes import add_terms
from processes import DESIGNS,direction,qstr,check,quarter,same
from experiment import tag


def fmt(x,n=4):
    return f"{x:.{n}f}"


def interval(a,b,n=3,scale=1):
    if a=="":
        return "none"
    return "$["+fmt(a*scale,n)+","+fmt(b*scale,n)+"]$"


def nums(xs,n=4):
    return tuple("$"+fmt(v,n)+"$" for v in xs)


def line(rows):
    return "\n".join(" & ".join(map(str,row))+r" \\" for row in rows)+"\n"


def plot(x,y):
    return " ".join(f"({a:.3f},{b:.8f})" for a,b in zip(x,y))


def tables(out):
    result={}
    def put(key,rows):
        result[key+".tex"]=line(rows)
    def read(key,**kw):
        return [r for r in out[key] if all(r[k]==v for k,v in kw.items())]
    def signs(records,a,b):
        return add_terms(direction(r[a])*direction(r[b])<0 for r in records)
    def positive(records,k):
        return add_terms(direction(r[k])>0 for r in records)
    def count(records,pred):
        return add_terms(pred(r) for r in records)

    D,E,F,G=map(tag,DESIGNS)
    check(len(read("us_bridge",design=D))==84)
    baseline=read("us_bridge",design=D)
    rows=[]
    for t in (D,E,F,G,"early","cross","late","covid","outside"):
        if t in (D,E,F,G):
            a=read("us_bridge",design=t)
            label=t.replace("_","/")
        elif t in ("covid","outside"):
            a=[r for r in baseline if r["covid"]==int(t=="covid")]
            label="Shock" if t=="covid" else "Other"
        else:
            a=[r for r in baseline if r["split"]==t]
            label=t.title()
        rows.append((label,len(a),*(positive(a,j) for j in "MARQ"),
                     *(signs(a,x,y) for x,y in ("MA","AR","RQ","MQ"))))
    put("bridge",rows)
    put("changed",[(r["start"],*nums([r[k] for k in "MARQ"],5))
                   for r in baseline if direction(r["M"])*direction(r["Q"])<0])
    put("omitted",[(r["start"],*nums([r[k] for k in "MARQ"],5))
                   for r in read("us_bridge",design=E)
                   if direction(r["R"])*direction(r["Q"])<0])
    x=[quarter(r["start"])/4 for r in baseline]
    result["usgraph.tex"]="".join(
        r"\addplot["+style+r"] coordinates {"+plot(x,[r[key] for r in baseline])+"};\n"
        for key,style in (("M","blue,line width=1.1pt"),
                          ("Q","coral,dashed,line width=1pt")))
    put("uslevels",[(label,*nums([func([v[k] for v in baseline]) for func in
                                 (min,median,max)])) for label,k in
        (("Release $A-M$","release"),("Round-up $R-A$","roundup"),
         ("Missed status $Q-R$","omit"),("Slow level, $Q-R$","omit_level_slow"),
         ("Fast level, $Q-R$","omit_level_fast"))])
    put("ba",[(r["origin"],r["lattice"],interval(r["miss_lo"],r["miss_hi"],2),
               *(interval(r["via_"+h+"_lo"],r["via_"+h+"_hi"],2) for h in "EUN"))
              for r in out["ba_panel"]])
    put("ba2",[(v["middle"],v["high_origin"],v["low_origin"],
                *nums([v[a] for a in ("min_gap","common_minimax","nonE_minimax")],2))
               for v in out["ba_conflict"]])
    put("fr",[(v["year"],*nums([v["he"],v["re"]],1),
             interval(v["stock_lo"],v["stock_hi"],2,100),
             interval(v["entry_lo"],v["entry_hi"],2,100),
             *nums([v["entry_next"]],2)) for v in out["fr_attachment"]])
    put("frwait",[(v["year"],v["k"],*nums([v["detailed"],v["pooled"],v["difference"]],3),
                 interval(v["relaxed_low"],v["relaxed_high"],3))
                for v in out["fr_wait"] if v["year"]=="2025" or v["k"]==20])
    put("vintage",[(v["period"],v["next_release"],
             interval(v["incoming_low"],v["incoming_high"]),
             interval(v["as_origin_lo"],v["as_origin_hi"]),*nums([v["separation"]],3))
              for v in out["eu_vintage"] if v["separation"]>1e-10])
    put("predict",[(label,*nums([mean(v["abs_pp"] for v in
        read("eu_holdout",cell=key,method=m)) for key in ("ue","un","ne")],3))
        for label,m in (("Frozen mean","fixed"),("Previous quarter","last"),
                        ("Rolling four","four"))])
    put("eu",[(v["start"],*nums([v[key] for key in ("slow_wait","fast_wait",
         "gap_wait","gap_exit","gap_peak","gap_at","gap_through")],4))
         for v in read("windows",country="EU",design=E)])
    put("eubounds",[(v["start"],*(interval(v[k+"_low"],v[k+"_high"],4)
          for k in ("taylor","witness","separate")))
          for v in read("rounding",country="EU",design=E,precision="nominal")])
    put("za",[(v["period"],*nums([v["de"],v["re"],v["ne"]],1),
          interval(v["d_share_lo"],v["d_share_hi"],2,100),
          interval(v["d_entry_lo"],v["d_entry_hi"],2,100))
          for v in out["za_q4"]])
    put("zaduration",[(v["period"],*nums([v["pooled_e"],v["short_e"],v["long_e"]],1),
          interval(v["short_share_low"],v["short_share_high"],2,100))
          for v in out["za_duration"] if v["period"].endswith("Q4")])
    put("orient",[(v["period"],"Q4" if v["header"]=="rows_q4" else "Q3",
        *nums([v["as_rows"],v["as_columns"]],3)) for v in out["za_q4"]])
    samples=[]
    eras=[]
    matches=[]
    rounded=[]
    for country in ["EU","ZA"]:
        for d in [E,F,G]:
            a=read("windows",country=country,design=d)
            s=[r["gap_wait"] for r in a]
            samples.append((country,d.replace("_","/"),len(a),positive(a,"gap_wait"),
                *nums([min(s),max(s)],4),positive(a,"gap_peak"),positive(a,"gap_at"),
                positive(a,"gap_through")))
            m=read("matched",pair=country+"_US",design=d)
            matches.append((country,d.replace("_","/"),len(m),positive(m,"gap"),
                positive(m,"us_gap"),add_terms(r["opposite"] for r in m)))
            if country=="ZA":
                items=[]
                for era in ("pre","touch","post"):
                    z=[r for r in a if r["era"]==era]
                    items.append(f"{positive(z,'gap_wait')}/{len(z)}" if z else "--")
                eras.append((d.replace("_","/"),*items))
            b=read("rounding",country=country,design=d,precision="nominal")
            rounded.append((country,d.replace("_","/"),len(b),
                  count(b,lambda r:r["taylor_low"]*r["taylor_high"]>0),
                  count(b,lambda r:max(r["taylor_low"],r["slope_low"])>0 or min(r["taylor_high"],r["slope_high"])<0),
                  signs(b,"witness_low","witness_high"),
                  count(b,lambda r:r["separate_low"]*r["separate_high"]>0)))
    for key,z in [("markets",samples),("eras",eras),("matched",matches),("rounded",rounded)]:
        put(key,z)
    pools=[]
    for v in ("pool0.0","pool0.25","pool0.5","pool0.75","pool1.0","poolentry"):
        vals=[]
        for d in (E,F,G):
            by={a["start"]:a for a in read("windows",country="ZA",design=d)}
            rows=read("counter",model=v,design=d)
            vals.extend([add_terms(direction(r["gap_wait"])*direction(by[r["start"]]["gap_wait"])<0
                       for r in rows),*nums([max(abs(r["gap_wait"]-by[r["start"]]["gap_wait"])
                                             for r in rows)],4)])
        pools.append((v[4:].title(),*vals))
    put("pool",pools)
    age=[]
    for v in read("duration_bounds",model="age4_restart",design=E):
        z=read("windows",country="ZA",design=E,start=v["start"])[0]
        w=read("duration_bounds",model="age4_long",design=E,start=v["start"])[0]
        age.append((v["start"],*nums([z["gap_wait"],v["literal"]],3),
          interval(v["unrestricted_low"],v["unrestricted_high"]),
          *nums([w["literal"]],3),interval(w["unrestricted_low"],w["unrestricted_high"])))
    put("clock",age)
    put("mask",[(name,*(interval(z["low"],z["high"],4)
        for s in ("ZA3_rates","ZA4") for z in read("mask_paths",source=s,rule=k)))
        for name,k in [("Zero changes","switch0"),("At most one","switch1"),
                       ("At most two","switch2"),("At most three","switch3"),
                       ("Any sequence","library"),("Any stochastic rows","all")]])
    put("maskscore",[(label,len(a),add_terms(r["failed_dates"] for r in a),
        add_terms(r["in_fixed_envelope"] for r in a),add_terms(r["in_library_interval"] for r in a),
        count(a,lambda r:r["matched_fixed_signs"]==0))
        for s,label in (("US","US endpoint"),("ZA4","South Africa"),("EU5","EU, five anchors"))
        for a in [read("mask_score",source=s)]])
    put("future",[(r["start"],r["end"],r["missing"],interval(r["low"],r["high"],4),
         interval(r["unknown_r_lo"],r["unknown_r_hi"],4))
         for r in out["future_bounds"]])
    put("forecast",[(r["start"],r["rule"].title(),
        *nums([r["slow"],r["fast"],r["gap"]],6)) for r in out["future_forecast"]])
    put("cert",[(r["start"],*nums([r[k] for k in ("center","linear",
        "remainder","certified_lower","attained","flexible_low")],6))
        for r in out["certificate"]])
    put("futuremodel",[(label,*(interval(r["low"],r["high"],4)
        for r in out["future_models"] if r["model"]==x))
        for x,label in [("full","Four states"),("entry","Reset at entry"),
                        (0.,"All other inactive"),(.5,"Half discouraged"),
                        (1.,"All discouraged"),("U_exit","First exit from $U$")]])
    p=read("future_shifts",start="2016Q1")
    result["sagraph.tex"]="".join(
        r"\addplot["+style+r"] coordinates {"+plot([r["offset"] for r in p],
        [r[key] for r in p])+"};\n" for key,style in
        (("no_E","sea,mark=*,mark size=1.15pt,line width=1pt"),
         ("all_E","coral,dashed,mark=square*,mark size=1.15pt,line width=1pt")))
    put("stress",[(b,len(x),positive(x,"same_low"),positive(x,"free_low"),
            z["date"],z["replacement_low"],*nums([z["same_low"]],4))
         for b in ("2016Q1","2016Q2") for x in [read("leave_date",start=b)]
         for z in [min(x,key=lambda r:r["same_low"])]])
    return result
