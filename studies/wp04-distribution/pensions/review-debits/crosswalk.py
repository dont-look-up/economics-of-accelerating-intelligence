"""Final crosswalk of same-specification conditional lower-bound cases."""
from balance import HERE, F
import retention
import note


def results(extra,out,rows,keyed,check):
    entries=rows(extra,"entitlements")
    generated={k:retention.marks(entries,False,bool(int(k))) for k in ("0","1")}
    for (k,m,t,j),r in keyed(out,"entitlement_floor","width manager type ticker",120).items():
        gross=generated[k][(m,t),j]
        check(r,rate_implied_units=gross*10**6/retention.MARK[j],mark_mn=gross)
    for (k,p,j,g),r in keyed(out,"entitlement_amount","width source ticker group",36).items():
        amount=sum(a for ((m,t),v),a in generated[k].items() if v==j and t in g
                 and (p=="AllFour" or m==p))
        check(r,sum_mn=amount)
    caps={("0" if not F(r["cap"]) else "0.05",r["stress"],
           "AllFour" if r["scope"]=="four" else r["scope"]):r
          for r in rows(HERE/"retention","maximum")}
    for k,r in keyed(out,"entitlement_limit","cap width source",8).items():
        b=F(caps[k]["maximum"])
        check(r,maximum_factor=b,min_common_receipt_if_unchanged=1/b)
        assert r["binding"]==("etf:VOO" if not F(k[0]) else "cell:Habitat-A-VTV")
    compare={(F(r["cap"]),r["stress"],"AllFour" if r["scope"]=="four" else r["scope"],
               F(r["retention"])):r for r in rows(HERE/"retention","sensitivity")}
    names={"CDE_pct":"cde_pct","gross_bp":"programmed_bp"}
    count=0
    for r in rows(out,"entitlement_overlap"):
        if r["measure"] not in names or F(r["price_scale"])!=1:
            continue
        s=compare[F(r["cap"]),r["width"],r["source"],F(r["retained"])]
        k=names[r["measure"]]
        check(r,low=s["low_"+k],high=s["high_"+k],feasible=s["feasible"])
        count+=1
    assert count==32
    u=keyed(HERE/"note","units","wrapper fund",15)
    for (j,t,f),r in keyed(out,"whole_shares","ticker fund fraction",60).items():
        z=u[j,t]
        price=F(z["distribution"])*F(f)
        n=round(F(z["usd"])/price)
        delta=F(z["usd"])-n*price
        check(r,units=n,usd_residual=delta,cent_fit=(abs(delta)<=note.CENT),
              fx_display_gap_k=z["clp_gap"])
    dollars=[(F(r["usd"]),F(r["clp_thousand"])) for r in u.values()]
    for (width,),r in keyed(out,"cash_fx","width",2).items():
        low=max(1000*(c-F(width))/(v+note.CENT) for v,c in dollars)
        high=min(1000*(c+F(width))/(v-note.CENT) for v,c in dollars)
        check(r,max_lower=low,min_upper=high,common_rate=low<=high,
              published_rate_works=(low<=note.FX<=high))
    print("Verified 120 floor inputs, 8 limiting ratios and",count,"shared interval rows")
