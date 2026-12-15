"""Follow-up on Canadian release timing, fixed-profile gradients and rounding."""
from collections import defaultdict
import csv
from itertools import product
from math import log,fsum
from pathlib import Path
import sys
from canada import STRICT,COVERED
from helpers import F, HERE, verify, rows, table, mean
from checks import check_inputs, compare

MONTHS=tuple(f"{2023+t//12}-{t%12+1:02d}" for t in range(6,45))
QUARTER=("07","08","09")
HALF=F(1,20)


def yearback(t):
    return str(int(t[:4])-1)+t[4:]


def slope_weights(p,w,codes):
    # A linear contrast in the outcomes, in points per 10 plan points.
    xbar=sum(w[s]*p[s] for s in codes)/sum(w[s] for s in codes)
    numerator={s:w[s]*(p[s]-xbar) for s in codes}
    denom=sum(numerator[s]*p[s] for s in codes)
    b={s:10*numerator[s]/denom for s in codes}
    verify(sum(b.values())==0 and sum(b[s]*p[s] for s in b)==10,"Slope identity")
    return b


def level(d):
    v,e=d["vacancies_k"],d["jvws_payroll_k"]
    return 100*v/(v+e)


def interval(d,combined):
    r=d["vacancy_pct"]
    v,e=d["vacancies_k"],d["jvws_payroll_k"]
    if not combined:
        return r-HALF,r+HALF
    low=max(r-HALF,100*(v-HALF)/(v+e))
    high=min(r+HALF,100*(v+HALF)/(v+e))
    verify(low<=high,"JVWS shares and counts have disjoint rounding bands")
    return low,high


def components(a,b):
    # Closed forms of the two replacement-order means.
    x,y=a["vacancies_k"],b["vacancies_k"]
    u,v=a["jvws_payroll_k"],b["jvws_payroll_k"]
    open_part=50*(y-x)*sum(t/((t+x)*(t+y)) for t in (u,v))
    filled_part=50*(u-v)*sum(t/((t+u)*(t+v)) for t in (x,y))
    actual=b["vacancy_pct"]-a["vacancy_pct"]
    verify(level(b)-level(a)==open_part+filled_part,"Rate calculation")
    return open_part,filled_part,actual-open_part-filled_part


def bounds(contrasts,d0,d1):
    result=[]
    for both in (False,True):
        lo=hi=F(0)
        for s,b in contrasts.items():
            a,z=interval(d0[s],both)
            c,u=interval(d1[s],both)
            x,y=b*(c-z),b*(u-a)
            lo+=min(x,y)
            hi+=max(x,y)
        result+=[lo,hi]
    verify(result[0]<=result[2]<=result[3]<=result[1],"Nested vacancy intervals")
    return result


def load_source(root):
    check_inputs(root,"MONTHLY.sha256")
    check_inputs(root,"FOLLOWUP.sha256")
    check_inputs(root,"BASE.sha256")
    panel=defaultdict(dict)
    for r in rows(root/"monthly","sector","month naics jvws_flag vacancies_flag rate_flag"):
        t,s=r["month"],r["naics"]
        verify(s not in panel[t],"Repeated industry")
        panel[t][s]=r
        for value,flag in [("jvws_payroll_k","jvws_flag"),("vacancies_k","vacancies_flag"),
                           ("vacancy_pct","rate_flag")]:
            verify((r[value] is None)==(r[flag]=="F"),f"Suppression {t} {s}")
        if r["vacancy_pct"] is not None:
            interval(r,True)
        a,b=r["prior_seph_k"],r["seph_k"]
        verify(100*((b-HALF)/(a+HALF)-1)<=r["seph_yoy_pct"]+HALF and
               100*((b+HALF)/(a-HALF)-1)>=r["seph_yoy_pct"]-HALF,f"SEPH {t} {s}")
    verify(sorted(panel)==list(MONTHS) and all(set(g)==set(COVERED) for g in panel.values()),
           "Monthly support")
    for r in rows(HERE/"primary","ca_labour","naics vacancies_flag rate_flag"):
        d=panel[f"{int(r['july'])}-07"][r["naics"]]
        verify(all(d[k]==v for k,v in r.items() if k!="july"),"July discrepancy")
    profiles={year:{} for year in (2024,2025)}
    for r in rows(HERE/"primary","ca_use_plan","id letter"):
        if r["year"] in profiles:
            profiles[int(r["year"])][r["id"]]=r["plan"]
    fixed={s:panel["2025-07"][s]["prior_seph_k"] for s in COVERED}
    return panel,profiles,fixed


def caution(row):
    return "E" in [row[k] for k in ("jvws_flag","vacancies_flag","rate_flag")]


def run(root):
    panel,profiles,pay=load_source(root)
    complete={s for s in COVERED if all(u[s]["vacancy_pct"] is not None for u in panel.values())}
    unrestricted={s:1 for s in COVERED}
    calendar=[]
    summary=[]
    shifts=[]
    quarterly=[]
    pressure=[]
    for metric in ("payroll","vacancy"):
        for scope,codes in (("strict",STRICT),("broad",COVERED)):
            for wt,w in (("equal",unrestricted),("jobs",pay)):
                modes=("pair",) if metric=="payroll" else ("pair","drop_E","complete")
                for mode in modes:
                    trends=defaultdict(dict)
                    band=defaultdict(dict)
                    decomposition=defaultdict(dict)
                    ids={}
                    for t in MONTHS[12:]:
                        d0,d1=panel[yearback(t)],panel[t]
                        if metric=="payroll":
                            values={s:100*log(float(d1[s]["seph_k"]/d1[s]["prior_seph_k"])) for s in codes}
                            warnings=[]
                        else:
                            values={s:d1[s]["vacancy_pct"]-d0[s]["vacancy_pct"] for s in codes
                                    if all(d[s]["vacancy_pct"] is not None for d in (d0,d1))}
                            warnings=[s for s in values if caution(d0[s]) or caution(d1[s])]
                            if mode=="drop_E":
                                values={s:v for s,v in values.items() if s not in warnings}
                            if mode=="complete":
                                values={s:v for s,v in values.items() if s in complete}
                        ids[t]=set(values)
                        for year,p in profiles.items():
                            b=slope_weights(p,w,values)
                            beta=(sum(b[s]*v for s,v in values.items()) if metric=="vacancy" else
                                  fsum(float(b[s])*v for s,v in values.items()))
                            trends[year][t]=beta
                            if metric=="vacancy":
                                c={s:components(d0[s],d1[s]) for s in values}
                                parts=[sum(b[s]*c[s][k] for s in b) for k in range(3)]
                                verify(sum(parts)==beta,"Linearity of vacancy slope")
                                decomposition[year][t]=parts
                                band[year][t]=bounds(b,d0,d1)
                            calendar.append([metric,scope,wt,mode,year,t,len(values),
                                             "+".join(sorted(set(codes)-ids[t])),
                                             "+".join(sorted(set(warnings)&ids[t])),beta])
                    for profile in profiles:
                        for quarter in sorted({t[:4]+"Q"+str((int(t[5:])+2)//3) for t in MONTHS[12:]}):
                            sequence=[x for t,x in trends[profile].items()
                                      if t[:4]+"Q"+str((int(t[5:])+2)//3)==quarter]
                            verify(len(sequence)==3,"Calendar quarter coverage")
                            quarterly.append([metric,scope,wt,mode,profile,quarter,
                                              sum(x>0 for x in sequence),sum(x<0 for x in sequence)])
                    for label,months in [("July",("07",)),("August",("08",)),
                                         ("September",("09",)),("extra",("08","09")),("Q3",QUARTER)]:
                        aggregate={}
                        for year in (2024,2025,2026):
                            dates=[f"{year}-{k}" for k in months]
                            # Medians and counts can be computed monthwise, but
                            # compare means only on common industry support.
                            if any(ids[t]!=ids[dates[0]] for t in dates):
                                continue
                            for profile in profiles:
                                val=mean(trends[profile][t] for t in dates)
                                aggregate[year,profile]=val
                                parts=[None]*3
                                if metric=="vacancy":
                                    parts=[mean(v) for v in zip(*(decomposition[profile][t] for t in dates))]
                                    if mode=="pair":
                                        ans=[mean(v) for v in zip(*(band[profile][t] for t in dates))]
                                        pressure.append([scope,wt,year,profile,label,val,*ans])
                                summary.append([metric,scope,wt,mode,label,year,profile,val,*parts])
                        if all((year,k) in aggregate for year in (2025,2026) for k in profiles):
                            a,b,c,d=(aggregate[y,k] for y in (2025,2026) for k in profiles)
                            # 2x2 interaction shared in equal parts.
                            it=d-c-b+a
                            profile_shift=b-a+it/2
                            calendar_shift=c-a+it/2
                            verify(abs((d-a)-(profile_shift+calendar_shift))<1e-10,"Slope shift")
                            shifts.append([metric,scope,wt,mode,label,a,b,c,d,d-a,profile_shift,calendar_shift])
    out={}
    table(out,"slopes","measure sample weight filter profile end n dropped E_kept slope",calendar)
    table(out,"quarter_counts","measure sample weight filter profile quarter positive negative",quarterly)
    table(out,"q3_windows","measure sample weight filter window end profile slope vacancy_component filled_component discrepancy",summary)
    table(out,"q3_shifts","measure sample weight filter window end25_p24 end25_p25 end26_p24 end26_p25 shift plan time",shifts)
    table(out,"rounding","sample weight end profile window slope rates_lo rates_hi joint_lo joint_hi",pressure)
    return out


if __name__=="__main__":
    root=Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent
    out=run(root)
    if len(sys.argv)>2:
        dst=Path(sys.argv[2])
        dst.mkdir(parents=True,exist_ok=True)
        for name,data in out.items():
            with (dst/name).open("xb") as f:
                f.write(data)
    else:
        compare(out,HERE/"calendar")
    print(f"{len(out)} supplemental calendar tables {'created' if len(sys.argv)>2 else 'matched'}")
