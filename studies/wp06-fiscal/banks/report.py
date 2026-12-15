"""Tables and figure data for the stand-alone manuscript."""
from fractions import Fraction as Q
from itertools import product
from core import check, mean


def num(value,d=3,sign=False):
    if value is None or value=="":
        return r"\textendash"
    v=float(value)
    v=v if abs(v)>=.5*10**(-d) else 0.
    t=f"{v:.{d}f}"
    return "$"+("+" if sign and v>0 else "")+t+"$"


def pc(x,d=2):
    return num(100*x,d)


def label(case):
    return {"reference":"Reference","fragile":"Fragile","supply":"Supply gain",
            "no_offset":"No offsets"}[case]


def valstat(r):
    return "Both" if r["fast"]==r["slow"]=="ok" else (
           "Neither" if r["fast"]==r["slow"] else ("Slow" if r["slow"]=="ok" else "Fast"))


def tables(out):
    tab={}
    def add(name,rows):
        check(rows and name+".tex" not in tab)
        tab[name+".tex"]="".join(" & ".join(map(str,row))+r" \\"+"\n" for row in rows)
    def data(name,head,rows):
        tab[name+".dat"]=head+"\n"+"".join(" ".join(f"{v:.9f}" for v in row)+"\n" for row in rows)
    def sub(table,**keys):
        return [r for r in out[table] if all(r.get(k)==v for k,v in keys.items())]
    def one(table,**keys):
        r,=sub(table,**keys)
        return r
    def forward(r,key,d=4,scale=1):
        return num(r[key]*scale,d) if key in r else num(None)
    def mainpaths(table,keys):
        labels={"fast":"12","slow":"60"}
        add(table,[(label(r["case"]) if r["style"]=="fast" else "",labels[r["style"]],
                    *(num(r[name]*factor,d) for name,factor,d in keys))
                   for r in out["main"]])
    mainpaths("outcomes",[("wage_loss",1,4),("loss",1,4),("peak_gap",100,3),
                ("writeoff",100,3),("end_n",100,2),("end_J",1,4)])
    mainpaths("wealth",[("end_worker",1,3),("end_home",1,3),("end_foreign",1,3),
                        ("end_P",1,3),("end_K",1,3),("end_imbalance",1,4)])
    mainpaths("offsets",[("nominal_loss",1,4),("price_benefit",1,4),("discount",1,4),
                         ("investment",1,3),("sales_extra",1,3)])
    paths=[sub("monthly_fragile",style=m) for m in ("fast","slow")]
    data("fragile","month wf ws cf cs gf gs nf ns",[
         [a["month"]]+[k*r[v] for v,k in (("W",1),("real_C",1),("gap",100),("n",100))
                                for r in (a,b)] for a,b in zip(*paths)])
    add("timing",[(min(60,d),max(60,d),*(num(one("timing_gap",duration=d,alignment=z)[key],5)
        for z,key in (("early","loss"),("center","loss"),("late","loss"),("center","discount"))))
        for d in (6,12,24,120,240)])
    names={"fixed_reset":"Reset","fixed_indexed":"Indexed","fixed_locked":"Locked",
           "no_transfer":"No transfers","stable_house":"Stable house price",
           "no_settlement":"No exits","quadratic":"Smooth trigger","underwater":"Equity gate",
           "low_rent":"Cheaper rent","high_rent":"Costlier rent","recap":"Private recapitalisation",
           "wealth":"Owner wealth effect","real_owner":"Fixed real owner spending",
           "elastic":"Higher price elasticity","domestic":"All domestic","retain":"Full reinvestment",
           "remit":"No foreign project","no_price":"No price decline",
           "no_investment":"No investment","below":"Start below target","above":"Start above target"}
    add("variants",[(names[r["variant"]],valstat(r),forward(r,"loss",5),
                  forward(r,"peak_gap",3,100),forward(r,"writeoff",3,100))
            for r in sub("contract_grid",case="fragile",s=4) if r["variant"] in names])
    def finish(r,k):
        return "OK" if r[k]=="ok" else num(r[k+"_time"],2)
    rows=[]
    for policy,name in (("fixed","Anchor"),("ease","Ease"),("tight","Tighten")):
        for contract,tag in (("reset","Reset"),("indexed","Indexed"),("locked","Locked")):
            a=one("contract_grid",case="fragile",variant=policy+"_"+contract,s=4)
            rows.append((name,tag,finish(a,"fast"),finish(a,"slow"),forward(a,"loss",5),
                         forward(a,"peak_gap",3,100),forward(a,"writeoff",3,100)))
    add("policy",rows)
    add("funding",[(r["policy"].title(),num(r["deposit"],1),num(r["tau"],2),
                    finish(r,"fast"),finish(r,"slow"),forward(r,"loss",5))
        for r in sub("funding_diff",case="fragile",rho=.5) if r["policy"]!="fixed"
        and r["deposit"] in (.7,1.) and r["tau"] in (0.,3.)])
    add("room",[(num(r["t"],2),num(r["cap"],3),finish(r,"fast"),finish(r,"slow"),
            forward(r,"loss",5),forward(r,"end_J",4),forward(r,"writeoff",2,100))
           for r in sub("fiscal_room_diff",case="fragile") if r["t"] in (.25,.65)
                                             and r["cap"] in (.01,.03,.05,.075,.10,.16)])
    gridnames={"loss":"Spending loss","peak_gap":"Peak shortfall","writeoff":"Principal loss",
               "end_n":"Surviving share"}
    add("grid",[(gridnames[r["metric"]],r["positive"],r["zero"],r["negative"],
                 num(r["min"],4),num(r["max"],4),num(r["avg"],5))
                 for r in sub("grid_summary",s=4,factor="all")])
    turns={"P0":"Higher initial price","mu":"Faster settlement","transfer":"Transfers on",
           "rho":"Bank repricing","invest":"More investment","price":"Falling prices",
           "speed":"Faster adaptation","policy":"Easing","m":"Earnings cushion"}
    add("changes",[(turns[r["factor"]],r["paired"],r["flip"],r["stop_change"],
          num(r["min"],4),num(r["max"],4)) for r in sub("switches",metric="loss",s=4)])
    add("limits",[(gridnames[r["metric"]]+(" "+num(r["cap"],2) if r["cap"] else ""),
              r["min_positive"],r["max_positive"],r["min_negative"],r["max_negative"],
              num(r["mean_low"],5),num(r["mean_high"],5)) for r in out["censor"]])
    add("groups",[(num(r["wage"],3),pc(r["property"],0),r["rule"].title(),valstat(r),
        forward(r,"loss",5),forward(r,"writeoff",3,100),
        forward(r,"loss1",4),forward(r,"loss2",4)) for r in sub("groups_diff",case="fragile",
                  contract="reset") if r["wage"] in (.025,.05)])
    add("loans",[(pc(r["floor"],1),pc(r["rho"],0),valstat(r),forward(r,"refused",4),
                forward(r,"writeoff",3,100),forward(r,"loss",5)) for r in sub(
             "loans_diff",case="fragile",ra=.025,share=1.,s=4) if r["floor"] in (0.,.095,.1)])
    add("long",[(num(r["P"],2),r["s"],num(r["a"],5),num(r["c"],5),num(r["annual_log"],4),
           pc(r["peak"],3),num(r["months"],3) if r["status"]=="capital" else "Survives")
            for r in out["long"]])
    add("critical",[(r["s"],"$10^{"+str(t)+"}$",num(r["leading"],5),num(r["current"],7),
                 num(r["ratio_lower"],6),num(r["ratio_upper"],6))
          for t in (-4,-6,-7) for r in sub("critical",seed=10.**t)])
    # An upper envelope is affine between the reported breakpoints.
    cal=dict(case="fragile",f=.30,m=4,policy="renew",timing="sync",finance="advance",eta=0.)
    seq=sub("envelope4",**cal)
    data("boundary","rho delta",[(100*r["lower"],100*r["excess_lower"]) for r in seq]
             +[(100,100*seq[-1]["excess_upper"])])
    rec=[]
    for name,ratio in (("gross",0),("partial",80),("renewed",100)):
        for speed in (4,20):
            row=one("placement_"+name,n=speed,**cal)
            rec.append((ratio,speed,row["quarter"],pc(row["F_at_peak"],3),pc(row["B_at_peak"],3),
                         pc(row["peak"],3),pc(row["extra"],3),pc(row["upper"],3)))
    add("auctions",rec)
    add("buyers",[(pc(r["f"],0),r["n"],r["policy"].title(),
                  pc(r["max_replace"],2),num(r["min_implied"],4),num(r["stop_month"],2),
                  num(r["foreign_dividends"],4))
       for r in sub("buyers",m=4,case="fragile") if r["policy"] in ("renew","half","both")])
    add("fx",[(pc(r["fx_loan"],0),pc(r["fx_funding"],0),pc(r["epsilon"],0),
               pc(r["ratio"],2),forward(r,"coupon",3,100),forward(r,"due",4),
               forward(r,"exit",3,10000)) for r in sub("currency",P=1.5,rho=.50) if
               r["epsilon"] in (.2,.4)])
    portfolios=("res","card","other")
    tags={"res":"Residential","card":"Cards","other":"Other consumer","all":"Pooled"}
    add("conversion",[(tags[k],*(num(one("constant",asset=k,adjustment=adj,omit=0,
                  sample="full",half_unit=Q(1,200))[m],4) for adj in ("NSA","SA")
                  for m in ("theta_low","minimum")),
             *(num(one("rate_breaks",asset=k,adjustment="NSA",span=span)["minimum"],4)
               for span in ("nonnegative","from2011"))) for k in (*portfolios,"all")])
    rows=[]
    for m,name in (("last","Previous"),("year","Year ago"),("four","Trailing four"),
                   ("common","Common slope"),("separate","By portfolio"),("dynamic","Credit dynamics")):
        p=[one("forecast_scores",asset=k,rule=m,adjustment="NSA",omit=0,period="test")
           for k in portfolios]
        rows.append((name,*(num(r["mae"],4) for r in p),
                     *(num(one("rate_pool",rule=m,omit=0,adjustment=adj)[key],4)
                          for adj,key in (("NSA","mae"),("NSA","rmse"),("SA","mae")))))
    add("forecast",rows)
    ref=dict(adjustment="NSA",partial=0,delay=0,scheme="expanding",asset="all")
    rows=[]
    for m,name in (("carry","Previous"),("credit","Credit dynamics"),("labour","Add unemployment"),
                   ("price","Add prices"),("both","Add both"),("interaction","Also interact")):
        p=one("macro_scores",rule=m,period="all",**ref)
        v=one("macro_deletion",rule=m,**ref) if m!="credit" else None
        rows.append((name,*(num(p[k],5) for k in ("mae","rmse","bias")),
                     *(num(v[k],5) if v else num(None) for k in ("min_delete","max_delete"))))
    add("signals",rows)
    rows=[]
    for rate in ("NSA","SA"):
        for delay in (0,1):
            for scheme in ("expanding","fixed"):
                item=dict(adjustment=rate,partial=0,delay=delay,scheme=scheme,rule="both")
                r=one("macro_deletion",asset="all",**item)
                rows.append((rate,delay,scheme.title(),*(num(one("macro_deletion",asset=k,
                      **item)["change"],5) for k in (*portfolios,"all"))))
    add("robust",rows)
    signals=[(int(r["quarter"][:4])+.25*(int(r["quarter"][-1])-1),
              r["annual"],r["credit"],r["both"])
             for r in sub("macro_nsa",asset="card",partial=0,delay=0,scheme="expanding")]
    # Break every line over the unsupported target date. This marker is
    # solely for PGFPlots and does not enter any score or regression.
    check(signals[-3][0]==2025.75 and signals[-2][0]==2026.25)
    signals.insert(-2,(2026.,)+(float("nan"),)*3)
    data("signals","time annual credit both",signals)
    add("bank",[(r["year"],r["count"],r["blocked_loan"],r["blocked_house"],
          r["blocked_income"],r["pairs"],r["reverse"],r["robust"]) for r in out["stress_summary"]])
    add("minimax",[(r["year"],r["model"].title(),num(r["theta_low"],4),
          num(one("joint_fit",year=r["year"],model=r["model"],half=0)["minimum"],3),
          num(r["minimum"],3),r["witness1"].split("/")[0],
          r["witness2"].split("/")[0] or r"\textendash") for r in out["exact_fit"]])
    rows=[]
    for key,name in (("flat","No change"),("loss","Loan losses"),("family","Household losses"),
           ("net_provision","Provisions less earnings"),("negative_income","Negative pre-tax income"),
           ("income_aoci","Include AOCI"),("loan_fit","Loan fit"),("house_fit","Household fit"),
           ("income_fit","Income fit")):
        rows.append((name,*(num(one("account_scores",year=y,rule=key)[v],3) for y,v in
                     ((2024,"mae"),(2025,"mae"),(2026,"mae"),(2026,"rmse"),(2026,"wmae")))))
    add("bank_fit",rows)
    for y in (2024,2025,2026):
        data("ordering"+str(y),"loss depletion",[(float(r["loss"]),float(r["depletion"]))
             for r in sub("depletion",year=y) if r["index"]])
    add("residual",[(r["year"],num(one("residual",factor=Q(1),year=r["year"],index=0)["center"],3),
            r["strict_one"],num(one("residual",factor=Q(".79"),year=r["year"],index=0)["center"],3),
            r["strict_tax"],r["gain"],r["opposite_ratio"]) for r in out["stress_summary"]])
    add("scale",[(y,*(num(one("scale",reprice="all",retention=Q(1),year=y,objective=goal)[k],2)
               for goal,k in (("loss","balance"),("loss","amount"),("loss","annual_bp"),
                              ("capital","annual_bp"),("ratio","annual_bp"))),
               num(one("house_scale",year=y)["annual_bp"],2)) for y in (2024,2025,2026)])
    add("britain",[(("Mortgage" if r["book"]=="M" else "Consumer"),r["case"].title(),
            *(num(r[key],2) for key in ("gross0","gross1","delta_charge",
                                        "via_rate","via_exposure"))) for r in out["uk_exposure"]])
    add("france",[(caption,num(r["factor"],7),pc(r["annual_nom"],3),pc(r["mean"],2),
                 pc(r["above"],2),pc(r["volume"],2)) for r,caption in zip(out["fr_payment"],
                   ("Published factor","Nominal rate","Effective rate"))])
    add("brazil",[(r["vintage"][-2:],pc(r["shock"],0),pc(r["V"],0),pc(r["same"],2),
                  pc(r["debt_min"],2),pc(r["debt_max"],2),pc(r["value_max"],2))
                  for r in sub("br_ltv",eta=.90) if r["shock"] in (.40,.45)])
    return tab

