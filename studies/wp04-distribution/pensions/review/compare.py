"""Post-disclosure comparison of pre-comparison and supplementary results."""
import argparse,csv
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import common,denominator,exposure,verify,withdrawal

HERE=common.HERE
BILLION=10**9


def rows(folder,name):
    with (folder/(name+".csv")).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))


def key(folder,name,*keys):
    return common.index(rows(folder,name),*keys)


def compare(base):
    first=HERE/"first"
    other=base/"results"
    raw=common.load(base)
    count=Counter()
    def test(table,x,y,tol=F("0.000000001")):
        if tol==0:
            assert x==y,(table,x,y)
        else:
            assert abs(F(x)-F(y))<=tol,(table,x,y)
        count[table]+=1
    def series(table,a,b,keys):
        for j,k in keys.items():
            if isinstance(k,tuple):
                col,mul=k
            else:
                col,mul=k,1
            if a[j]=="":
                test(table,a[j],b[col],0)
            else:
                test(table,a[j],F(b[col])*mul)

    mat=key(first,"materiality","date")
    for r in rows(other,"exposure"):
        series("exposure",r,mat[r["date"],],{"stock_mn":"S","direct_mn":"D",
            "all_sch_mn":"schedule","times_direct":"ratio","erosion_pct":("equality_erosion",100),
            "premium5":"premium5","discount5":"discount5","one_tenth_mn":"gain10"})
    for r in rows(other,"displays"):
        tag="half" if F(r["width"])==F(".5") else "full"
        series("displays",r,mat[r["date"],],{"min_mn":"low_"+tag,"max_mn":"high_"+tag})
    pos=key(first,"positions","date","wrapper")
    for r in rows(other,"matched"):
        p=pos[r["date"],r["ticker"]]
        series("matched",r,p,{"x_mn":"wrapper_m","primary_pct":("primary",100),
             "schedule_pct":("alternate",100),"primary_price":"price",
             "schedule_price":"schedule_price","primary_mn":"interest_m","schedule_mn":"schedule_m"})
        test("matched",r["primary"].replace("-","").upper(),p["basis"].upper(),0)
    for r in rows(other,"omit"):
        test("omit",r["omit_mn"],mat[r["date"],]["no_"+r["ticker"]])
    mv=key(first,"movement","start","end","wrapper")
    for r in rows(other,"changes"):
        z=mv[r["earlier"],r["later"],r["ticker"].replace("All","sum")]
        series("changes",r,z,{"wrapper_mn":"amount","weight_mn":"weight","total_mn":"change"})
    summed=key(first,"sum_checks","date")
    for r in rows(other,"reconcile"):
        z=summed[r["date"],]
        series("reconcile",r,z,{"domestic_foreign_less_total":("system_gap",-1),
              "t8_less_foreign":("foreign_gap",-1),"direct_gap":"sum_minus_total_direct",
              "etf_gap":"sum_minus_total_etf","equity_gap":"sum_minus_total_foreign_equity",
              "foreign_t8_gap":"sum_minus_total_foreign_t8","clp_gap":"sum_minus_total_monthly_clp"})
    labels={"base":("primary","equity_pct"),"expanded":("extended","equity_pct"),
            "monthly":("primary","clp_scale")}
    rules={"single":"single","none":"single","provider":"group"}
    terms={"ABCDE":"free","AB":"none","CDE":"all"}
    cuts=key(first,"critical","date","scope","assets","grouping","placement")
    for r in rows(other,"threshold"):
        z=cuts[(r["date"],*labels[r["model"]],rules[r["rule"]],terms[r["allowed"]])]
        test("threshold",r["feasible"],z["possible"],0)
        if z["possible"]=="1":
            x=F(z["intercept"])/F(z["multiplier"])
            test("threshold",F(r["exact_k"]),x,0)
            test("threshold",r["critical_pct"],100*x)
        else:
            assert r["critical_pct"]==r["exact_k"]==""
    lookup={}
    for a in rows(first,"capacity"):
        code=(a["date"],a["scope"],a["assets"],a["grouping"],F(a["cap"] or 0),a["target"])
        lookup[code]=a
    systems={r["date"]:r for r in raw["cl_system"]}
    funds=common.index(raw["cl_funds"],"date","fund")
    with TemporaryDirectory() as d:
        _,_,weights=exposure.marks(raw,Path(d))
    for r in rows(other,"allocation"):
        day=r["date"]
        panel,source=labels[r["model"]]
        scheme=rules[r["rule"]]
        rate=F(r["cap"] or 0)
        target=r["target"]
        code=day,panel,source if rate else "free",scheme,rate,target
        if code in lookup:
            report="allocation"
            z=lookup[code]
        else:
            # Per-type capped endpoints were not part of the blind output.
            assert panel=="primary" and target!="CDE" and source=="equity_pct"
            report="allocation_added"
            c={t:F(funds[day,t]["etf"]) for t in exposure.TYPES}
            size=exposure.sizes(day,systems,funds)[source]
            x={k:F(systems[day][k]) for k in exposure.VISIBLE}
            z,_,_=exposure.plan(x,weights[day],c,size,scheme,rate,target)
        series(report,r,z,{"feasible":"feasible","lo_mn":"minimum","hi_mn":"maximum",
            "lo_pct":("share_low",100),"hi_pct":("share_high",100),
            "zero":"zero","half":"half","all":"all"})
    assert count["allocation"]+count["allocation_added"]==280*8
    ac=key(first,"account_bridge","fy","scheme")
    res=key(first,"reserve","fy")
    for r in rows(other,"pension_accounts"):
        t=r["fy"]
        if r["scheme"]=="All":
            a=res[t,]
            keys={"profit":"earnings","principal_in":"new_principal","principal_out":"redemptions"}
        else:
            a=ac[t,r["scheme"]]
            keys={"profit":"net_profit","principal_in":"entrusted","principal_out":"redemption"}
        series("pension_accounts",r,a,{**keys,"treasury":"treasury",
                   "outward_gross":"outward","outward_net":"net_outward"})
    income=next(x for x in raw["jp_entity"] if x["field"]=="cash_operating_receipt")
    for r in rows(other,"trust"):
        a=res[r["fy"],]
        series("trust",r,a,{"gain_yen":"investment","net_profit_yen":"earnings","trust_change_yen":"trust_change"})
        test("trust",-int(a["trust_residual"]),int(income["fy"+r["fy"]]),0)
        test("trust",int(r["unbridged_yen"]),0,0)
    assert all(r["gap"]=="0" for r in rows(first,"entity_checks"))
    jp=key(first,"jp_changes","perimeter")["yen",]
    delta,=rows(other,"jp_changes")
    series("jp_changes",delta,jp,{k:(v,F(1,BILLION)) for k,v in [
               ("quantity_bn","quantity"),("valuation_bn","revaluation"),("total_bn","change"),
               ("repricing_old_units_bn","old_qty_price"),("repricing_new_units_bn","new_qty_price")]})
    market=key(first,"price_check","fy","wrapper")
    ownership=key(first,"ownership","fy","perimeter")
    for r in rows(other,"securities"):
        year=str(int(r["date"][:4])-1)
        a=market[year,"IVV"]
        series("securities",r,a,{"us_price_usd":"usd","implied_yen":"implied_yen","fx_reference":"fx",
                "check_bn":("market_value",F(1,BILLION)),"difference_bn":("mark_minus_market",F(1,BILLION)),
                "compatible":"rounded_fx"})
        for k,j in [("pct_list","foreign_equity"),("pct_broader_foreign","broader_eq_bn"),
                    ("pct_broader","broader_bn")]:
            test("securities",r[k],F(ownership[year,j]["nvidia_ratio"])*100)
    moments={r["metric"]:r["value"] for r in rows(first,"moments")}
    known=F(moments["known"])
    all_n=F(moments["requests"])
    for r in rows(other,"local"):
        name=r["metric"]
        if name in ("slope_by_person","elasticity_by_value_stylised"):
            j="slope" if name.startswith("slope") else "elasticity"
            for field in ("known","all_low","all_high"):
                test("local",r[field],moments[j+"_"+field])
        if name=="depletion_share":
            test("local",r["known"],moments["depleted_known"])
            test("local",r["all_low"],moments["depleted_all"])
        if name.startswith("early_"):
            test("local",r["known"],moments["elasticity_first_known"])
    checked=key(first,"request_checks","scope","field")
    for r in rows(other,"status"):
        z=checked[r["version"].replace("pooled_active","working_active"),"mean_clp"]
        series("status",r,z,{"persons":"overall","printed_mean":"printed",
                            "reconstructed_mean":"direct_mean","compatible_nearest_peso":"display_overlap"})
    terms={"first":"early","both":"maximum"}
    by={(F(r["change"]),r["band"],r["metric"]):r for r in rows(first,"finite_bands") if r["method"]=="open"}
    for r in rows(other,"finite_by_band"):
        a=by[F(r["change"]),r["band"],terms[r["horizon"]]]
        series("finite_by_band",r,a,{"inf_uf":"low","sup_uf":"high"})
    total={(F(r["change"]),r["sample"],r["metric"]):r for r in rows(first,"finite_totals") if r["method"]=="open"}
    for r in rows(other,"finite"):
        for side,keyname in (("min","low"),("max","high")):
            a=total[F(r["change"]),"known",terms[r["horizon"]]]
            b=total[F(r["change"]),"all",terms[r["horizon"]]]
            test("finite",r["known_"+side+"_per_person"],a[keyname])
            test("finite",F(r["known_"+side+"_uf"])/known,a[keyname])
            test("finite",F(r["missing_included_"+side])/all_n,b[keyname])
    for r in rows(other,"payment_choice"):
        balance=F(r["balance"])
        q=1+F(r["change"])
        change=withdrawal.responses(balance,q,0)
        if r["choice"]=="best_early":
            amount=withdrawal.maximum(balance*q)
            feasible=min(100,int(F(3500)/amount))
            pick=feasible if feasible>50 else 100
            test("payment_choice_added",int(r["pct_of_new_max"]),pick,0)
        else:
            fixed=r["choice"]=="fixed_if_continuous"
            test("payment_choice_added",r["total_delta"],change["fixed" if fixed else "maximum"])
            test("payment_choice_added",r["early_delta"],change["fixed_early" if fixed else "early"])
    cp={(r["cap"],F(r["haircut"]),r["margin"]):r for r in rows(HERE/"extra","cap_moments")}
    for r in rows(other,"cap_test"):
        a=cp[r["uf_amount"],F(r["repricing"]),r["individual_margin"]]
        series("cap_test_added",r,a,{"support_lo":"L","support_hi":"U","min_mean_if_full":"lower",
                  "max_mean_if_full":"upper","min_incompatible_n":"necessary_underpayment",
                  "compatible":"possible","min_erosion_pct":("erosion",100)})
    print("Checked fields",dict(sorted(count.items())))
    print("Total",sum(count.values()),"of which post-disclosure additions",
          sum(v for k,v in count.items() if k.endswith("_added")))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chapter",type=Path,default=HERE.parent)
    a=parser.parse_args()
    for f in ("PLAN.sha256","BEFORE.sha256","FIRST.sha256","DENOM.sha256",
              "PROOF.sha256","FURTHER.sha256","SHA256SUMS"):
        if (HERE/f).exists():
            common.lock(HERE,f)
    with TemporaryDirectory() as d:
        verify.generate(a.chapter,Path(d))
        denominator.generate(a.chapter,Path(d))
        for label in ("first","extra"):
            files=list((HERE/label).glob("*.csv"))
            for file in files:
                assert file.read_bytes()==(Path(d)/file.name).read_bytes(),file.name
            print("Replayed",label,len(files),"tables")
    compare(a.chapter)
