"""Public reserve and pension-account ledger, keeping exact yen."""
from fractions import Fraction as F
from common import index,save

BILLION=10**9


def exact(raw,root):
    data=raw["jp_entity"]
    first,=raw["jp_opening"]
    old={k:int(first[k]) for k in ("principal","trust_assets","retained_close","cash_close")}
    summaries=[]
    bridges=[]
    controls=[]
    prior={}
    for year in ("2024","2025"):
        v={r["field"]:int(r["fy"+year]) for r in data}
        payments=-v["cash_redemption"]-v["cash_treasury"]
        net=payments-v["cash_entrusted"]
        def balance(k,observed,model):
            controls.append(dict(fy=year,item=k,observed=observed,recomputed=model,gap=observed-model))
        balance("revenue",v["ordinary_revenue"],v["investment_income"]+v["misc_income"])
        balance("profit",v["net_profit"],v["ordinary_revenue"]-v["ordinary_cost"]-v["extra_loss"])
        balance("opening_retained",v["retained_open"],old["retained_close"])
        balance("change",v["retained_change"],v["net_profit"]+v["cash_treasury"])
        balance("retained_close",v["retained_close"],v["retained_open"]+v["retained_change"])
        balance("net_assets",v["net_assets"],v["retained_close"]+v["capital"])
        balance("closing_principal",v["principal"],old["principal"]+v["cash_entrusted"]+v["cash_redemption"])
        balance("opening_cash",v["cash_open"],old["cash_close"])
        balance("cash_subtotal",v["cash_subtotal"],sum(v["cash_"+j] for j in
              ("placement","staff","other_exp","entrusted","redemption","recovery",
               "operating_receipt","other_receipt")))
        balance("operations",v["cash_operations"],v["cash_subtotal"]+v["cash_treasury"])
        balance("investing",v["cash_investing"],v["cash_tangible"]+v["cash_intangible"])
        balance("cash_change",v["cash_change"],sum(v["cash_"+j] for j in
              ("operations","investing","financing","fx")))
        balance("cash_close",v["cash_close"],v["cash_open"]+v["cash_change"])
        funds=[r for r in raw["jp_accounts"] if r["fy"]==year]
        for k in ("principal","retained_open","retained_close","net_profit","entrusted","redemption","treasury"):
            key="cash_"+k if k in ("entrusted","redemption","treasury") else k
            sign=-1 if k in ("treasury","redemption") else 1
            balance("accounts_"+k,v[key],sign*sum(int(f[k]) for f in funds))
        for row in funds:
            label=row["scheme"]
            a={k:int(x) for k,x in row.items() if k not in ("fy","scheme","source")}
            balance(label+"_retained",a["retained_close"],a["retained_open"]+a["net_profit"]-a["treasury"])
            opening=a["principal"]-a["entrusted"]+a["redemption"]
            if prior:
                if label in prior:
                    balance(label+"_opening_principal",opening,prior[label][0])
                    balance(label+"_opening_retained",a["retained_open"],prior[label][1])
            prior[label]=a["principal"],a["retained_close"]
            gross=a["treasury"]+a["redemption"]
            bridges.append(dict(fy=year,scheme=label,principal_open=opening,
                 **a,outward=gross,net_outward=gross-a["entrusted"]))
        # Distinguish the return accrual from movements into and out of trust custody.
        trust_change=v["trust_assets"]-old["trust_assets"]
        implied=v["investment_income"]-v["cash_placement"]-v["cash_recovery"]
        summaries.append(dict(fy=year,earnings=v["net_profit"],investment=v["investment_income"],
                     new_principal=v["cash_entrusted"],redemptions=-v["cash_redemption"],
                     treasury=-v["cash_treasury"],outward=payments,net_outward=net,
                     trust_change=trust_change,trust_residual=trust_change-implied,
                     other_assets=v["assets"]-v["trust_assets"],
                     other_liabilities=v["assets"]-v["net_assets"]-v["principal"],
                     cash_change=v["cash_change"],cash_close=v["cash_close"]))
        old=v
    save(root,"entity_checks",controls)
    save(root,"account_bridge",bridges)
    save(root,"reserve",summaries)


def quotation(raw,root):
    series=sorted(raw["jp_portfolio"],key=lambda r:r["fy"])
    plants=index(raw["us_nport"],"date","ticker")
    prices=[]
    ownership=[]
    values=[]
    for row in series:
        year=row["fy"]
        d=row["date"]
        unit=int(row["scale_yen"])
        nv=F(row["nv_value"])*unit
        shares=int(row["nv_shares"])
        implicit=nv/shares
        forex=F(row["usd_jpy"])
        display_tick=unit*F(1,10) if "." in row["nv_value"] else unit
        for j in ("VUG","VOO","IVV"):
            v=plants[d,j]
            assert v["search"]=="matched"
            usd=F(v["nvda_usd"])/int(v["nvda_shares"])
            market=shares*usd*forex
            delta=nv-market
            scenarios={k:int(abs(delta)<=display_tick/2+shares*(e*forex+a*usd+e*a))
                       for k,e,a in [("mark_only",0,0),("rounded_fx",0,F(".005")),
                                     ("rounded_both",F(".005"),F(".005"))]}
            # The final check is a conservative envelope around the USD
            # and currency corners. Also check the exact directed interval.
            lo=shares*(usd-F(".005"))*(forex-F(".005"))
            hi=shares*(usd+F(".005"))*(forex+F(".005"))
            prices.append(dict(fy=year,wrapper=j,usd=usd,fx=forex,implied_yen=implicit,
                      market_value=market,marked_value=nv,mark_minus_market=delta,
                      half_mark=display_tick/2,**scenarios,
                      directed=int(lo<=nv+display_tick/2 and hi>=nv-display_tick/2)))
        sizes={k:F(row[k])*BILLION for k in ("aum_bn","broader_bn","broader_eq_bn")}
        sizes["foreign_equity"]=F(row["foreign_equity"])*unit
        bound=F(row["tenth"])*unit
        tsmc=F(row["tsmc_value"])*unit if row["tsmc_value"] else None
        for label,denominator in sizes.items():
            ownership.append(dict(fy=year,perimeter=label,amount=denominator,
                       nvidia=nv,nvidia_ratio=nv/denominator,shock10=nv/(10*denominator),
                       tsmc=tsmc,tsmc_ratio=tsmc/denominator if tsmc else None,
                       omitted_single_row_ceiling=bound/denominator))
        values.append((shares,implicit,nv,sizes))
    q0,p0,y0,s0=values[0]
    q1,p1,y1,s1=values[1]
    change=(q1-q0)*(p0+p1)/2
    repricing=(p1-p0)*(q0+q1)/2
    assert y1-y0==change+repricing
    movements=[]
    for name in ("yen",*s0):
        a,b=(F(1),F(1)) if name=="yen" else (1/s0[name],1/s1[name])
        factor=(a+b)/2
        denom=(y0+y1)*(b-a)/2
        actual=y1*b-y0*a
        assert actual==change*factor+repricing*factor+denom
        movements.append(dict(perimeter=name,opening=y0*a,closing=y1*b,
            quantity=change*factor,revaluation=repricing*factor,denominator=denom,change=actual,
            old_qty_price=(p1-p0)*q0*factor,new_qty_price=(p1-p0)*q1*factor))
    save(root,"price_check",prices)
    save(root,"ownership",ownership)
    save(root,"jp_changes",movements)
