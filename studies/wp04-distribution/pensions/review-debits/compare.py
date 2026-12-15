"""Portable after-disclosure crosswalk for the manager and notes checks."""
import csv
import argparse
from hashlib import sha256
from math import ceil, floor
from pathlib import Path
from tempfile import TemporaryDirectory

from balance import HERE, F, PARTS, TYPES, PROXIES, Y0, Y1, lock, inputs, portfolio, ledger
import transport, verify, support, note, retention, crosswalk


def rows(root, filename):
    with (root/(filename+".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def keyed(root, filename, key, expected):
    data=rows(root,filename)
    idx={tuple(r[k] for k in key.split()):r for r in data}
    assert len(idx)==len(data)==expected, (filename,len(idx),len(data),expected)
    return idx


def replay(chapter):
    for f in HERE.glob("*.sha256"):
        lock(HERE,f.name)
    if (HERE/"SHA256SUMS").exists():
        lock(HERE,"SHA256SUMS")
    lock(chapter,"JOINT.sha256","9b25cf48b1116e7e22364b3e24cac9abc81496f0e800ab8fe3ed75ac7e11b35a")
    lock(chapter,"ENTITLED.sha256","f694c066d652a9bacf8e394eea97874914d3cedf4715c96e779268f20cea03d2")
    raw=inputs(chapter)
    verify.tests()
    for label,compute,inp in [("first",verify.model,raw),
                             ("support",support.run,chapter),("note",note.run,raw),
                             ("retention",retention.run,chapter)]:
        with TemporaryDirectory() as name:
            root=Path(name)
            compute(inp,root)
            files=sorted(x.name for x in root.glob("*.csv"))
            assert files==sorted(x.name for x in (HERE/label).glob("*.csv"))
            n=0
            for f in files:
                assert (root/f).read_bytes()==(HERE/label/f).read_bytes(), f
                n+=len(rows(root,f[:-4]))
            print(label,len(files),"tables,",n,"rows regenerated identically")
    return raw


class Audit:
    def __init__(self):
        self.values=0
        self.largest=F()

    def __call__(self,r,**expected):
        for k,v in expected.items():
            got=r[k]
            if v is None:
                assert got=="", (r,k)
            else:
                diff=abs(F(got)-F(v))
                assert diff<=F("1e-9"), (r,k,v,float(diff))
                self.largest=max(diff,self.largest)
            self.values+=1


def check_accounts(out,raw,check):
    first=HERE/"first"
    ledger_rows=keyed(first,"report_checks","date manager fund",60)
    for k,d in keyed(out,"debit_checks","end manager type",60).items():
        s=ledger_rows[k]
        check(d, benefits_gap_k=-int(s["debit_gap"]),stock_gap_k=s["closing_gap"],
              asset_gap_k=s["asset_gap_thousand"],reconciles_at_half_million=s["half_month_ok"],
              programmed_positive_width1=int(s["programmed"])>1)
    cover=keyed(first,"coverage","end types",16)
    for (dt,t),d in keyed(out,"debit_coverage","end type",12).items():
        s=cover[dt,TYPES if t=="total" else t]
        check(d,monthly_total_mn=s["monthly_million"],rows_gap_mn=s["monthly_gap_million"],
              assets_reported_k=s["observed_thousand"],uno_monthly_mn=s["uno_million"],
              gap_k=s["combined_gap_thousand"],pct_assets=100*F(s["coverage"]))
    totals=keyed(first,"totals","end manager types",112)
    def pool(dt,m,types):
        return [r for r in raw["fundflows"] if r["period_end"]==dt and r["fund"] in types
                and (m=="Combined" or m==r["manager"])]
    def match(m):
        return m if m!="Combined" else "All"
    for (dt,m,t),d in keyed(out,"accruals","end manager types",52).items():
        s=totals[dt,match(m),t]
        data=pool(dt,m,t)
        p=sum(int(r["patrimony"]) for r in data)
        a=sum(int(r["mandatory"]) for r in data)
        check(d,cells=s["n"],**{k:s[k] for k in ("benefits",*PARTS)},
              patrimony=p,mandatory=a,min_programmed=s["minimum_programmed"],
              positive=sum(int(r["programmed"])>0 for r in data),
              positive_width1=len(data)-int(s["failed_positive"]),pct_mandatory=F(100*a,p))
    for (dt,m,ch),d in keyed(out,"ab","end manager channel",42).items():
        x,y=[int(totals[dt,match(m),t][ch]) for t in ("AB","CDE")]
        def changed(group,shift):
            return sum(max(0,int(r[ch])+shift) for r in pool(dt,m,group))
        l,h=changed("AB",-1),changed("AB",1)
        check(d,amount_ab_k=x,amount_cde_k=y,share_pct=F(100*x,x+y),
              pct_lo_width1=F(100*l,l+changed("CDE",1)),
              pct_hi_width1=F(100*h,h+changed("CDE",-1)))


def placements(out,raw,check):
    # Re-solve all combinations after disclosure. Keep a separate comparison
    # with the restricted set of ranges computed in the first sealed pass.
    first=HERE/"first"
    fixed=keyed(first,"overlap","scope per_wrapper den metric",40)
    feasible=keyed(first,"feasibility","scope per_wrapper",7)
    mapped=keyed(first,"reporters","manager fund",30)
    other=keyed(HERE,"foreign20","manager fund",30)
    support_rows=keyed(out,"debit_support","manager type",35)
    with TemporaryDirectory() as folder:
        managers,mo,bal,flows,panel,usd,clp=ledger(raw,Path(folder))
        x,a,_=portfolio(raw,Path(folder))
    rate=clp/usd
    system=10000*sum(x[j]*a[j] for j in x)/usd
    caps={t:F(panel[t]["etf"]) for t in TYPES}
    scale=1000*rate
    typ={i:i[1] for i in support_rows}
    h,p,foreign,equity,wide={},{},{},{},{}
    for i,d in support_rows.items():
        m,t=i
        if m=="Uno":
            h[i]=equity[i]=foreign[i]=wide[i]=F(mo[Y0,m][t])/rate
        else:
            data=bal[Y0,m,t]
            h[i]=F(data["total_assets"])/scale
            p[i]=F(flows[Y0,m,t]["patrimony"])/scale
            equity[i]=F(data["foreign_equity"])/scale
            foreign[i]=min(h[i],sum(F(data[col]) for col in PROXIES)/scale)
            wide[i]=min(h[i],foreign[i]+F(other[i]["line_01025020"])/scale)
            check(mapped[i],H=h[i],P=p[i],broad=foreign[i])
        check(d,fx_clp_per_usd=rate,gross_mn=h[i],net_mn=p.get(i),equity_mn=equity[i],
              envelope_mn=foreign[i],wide_mn=wide[i])
    def coeff(dt,key,den):
        r={i:F(flows[(dt,)+i][key]) for i in p}
        total=sum(r.values())
        return {i:10000*r[i]/(den[i]*total) if i in r else F() for i in h}
    scores={"programmed":coeff(Y0,"programmed",h),"net":coeff(Y0,"programmed",p),
            "later":coeff(Y1,"programmed",h),"premiums":coeff(Y0,"premiums",h)}
    scores["contrast"]={i:scores["programmed"][i]-scores["premiums"][i] for i in h}
    metrics={"programmed":"programmed25","later":"programmed26","premiums":"premium25",
             "net":"programmed25","contrast":"difference"}
    total={t:sum(h[i] for i in h if typ[i]==t) for t in TYPES}
    scopes={"gross":h,"pooled":total,"equity":equity,"wide":wide,"foreign":foreign}
    comparison={"gross":"gross","foreign":"broad","pooled":"proportional"}
    room=keyed(out,"debit_rooms","model type",25)
    for (model,t),r in room.items():
        v=total[t] if model=="pooled" else sum(scopes[model][i] for i in h if typ[i]==t)
        check(r,etf_mn=caps[t],room_mn=v,slack_mn=v-caps[t],fits=(v>=caps[t]))
        if model in comparison:
            check(r,slack_mn=feasible[comparison[model],""][t])
    values={}
    before=0
    for (model,c,name),d in keyed(out,"debit_overlap","model cap measure",50).items():
        lim=F(c) or None
        sizes=scopes[model]
        base=h
        kind=typ
        score=scores[name]
        if model=="pooled":
            base=sizes
            kind={t:t for t in TYPES}
            score={t:sum(h[i]*score[i] for i in h if typ[i]==t)/total[t] for t in TYPES}
        possible=(all(room[model,t]["fits"]=="1" for t in TYPES)
                  and min(r[-1] for r in transport.cuts(x,sizes,base,kind,caps,lim))>=0)
        check(d,feasible=possible)
        k=(comparison.get(model),"" if lim is None else "0.050000000000")
        if k in feasible:
            before+=1
            check(d,feasible=feasible[k]["full_possible"])
        if not possible:
            assert all(v=="" for v in list(d.values())[4:])
            continue
        lo,hi=[transport.solve(x,a,sizes,base,kind,caps,score,lim,u)[0] for u in (False,True)]
        ref=system if name!="contrast" else F()
        check(d,low_bp=lo,high_bp=hi,up10_low_bp=lo/10,up10_high_bp=hi/10,
              admits_zero=(lo<=0<=hi),reference_bp=ref,admits_reference=(lo<=ref<=hi))
        if k in feasible:
            s=fixed[k+("P" if name=="net" else "H",metrics[name])]
            check(d,low_bp=s["lo_bp"],high_bp=s["hi_bp"],up10_low_bp=s["positive10_lo"],
                  up10_high_bp=s["positive10_hi"],admits_zero=s["zero"],
                  admits_reference=s["zero" if name=="contrast" else "system_inside"])
        values[model,c,name]=(lo,hi)
    assert before==25 and len(values)==30
    print("50 model rows checked, including 25 covered in the first pass")
    witness=keyed(out,"debit_witness","model cap bound manager type",140)
    for c in ("0","0.05"):
        for pos,label in enumerate(("min","max")):
            d={i:witness[("gross",c,label)+i] for i in h}
            z={(i,j):F(d[i][j]) for i in h for j in (*x,"other")}
            assert min(z.values())>=0
            assert all(sum(z[i,j] for i in h)==x[j] for j in x)
            assert not F(c) or all(z[i,j]<=h[i]*F(c) for i in h for j in x)
            totals={i:sum(z[i,j] for j in (*x,"other")) for i in h}
            assert all(totals[i]<=h[i] for i in h)
            assert all(sum(totals[i] for i in h if typ[i]==t)==caps[t] for t in caps)
            bill=0
            for i in h:
                local=sum(a[j]*z[i,j] for j in x)
                cost=local*scores["programmed"][i]
                check(d[i],local_mn=local,cost_bp=cost)
                bill+=cost
            assert bill==values["gross",c,"programmed"][pos]

def supplement(out,check):
    cases=keyed(HERE/"support","support","cap5 measure",6)
    touch=keyed(out,"touch","cap width",4)
    for c in ("0","0.05"):
        d=touch[c,"0"]
        s=cases[str(int(F(c)>0)),"programmed25"]
        check(d,cost_k=s["minimum"],denominator_k=s["total"],count=s["cells"],
              necessary_share_pct=100*F(s["share"]),restricted_feasible=1)
        assert sorted(d["cells"].replace("_",".").split())==s["holders"].split("+")
    room=keyed(HERE/"first","room","type width",15)
    fit=keyed(out,"scope_fit","width lower_fx_pct type",15)
    for width in ("0","1"):
        for t in TYPES:
            s=room[t,width]
            check(fit[width,"0",t],max_room_mn=s["broad_high"],min_etf_mn=s["cap_low"],
                  shortfall_mn=max(0,F(s["deficit"])))


def records(extra,check):
    data=keyed(extra,"entitlements","manager fund etf",60)
    records=sorted("|".join([m,t,j,d["clp_k"]]) for (m,t,j),d in data.items() if m!="Habitat")
    assert len(records)==45
    assert sha256(("\n".join(records)+"\n").encode()).hexdigest()=="2387b59e55f6c7a4de364ad568579d4ab6f62deab93af5922797ef5d88ee5188"
    rates=keyed(extra,"rates","ticker",3)
    for ident,(ticker,rate) in note.ISSUERS.items():
        d=rates[ticker,]
        assert (d["isin"],d["ex"],d["record"],d["pay"])==(ident,"2025-09-29","2025-09-29","2025-10-01")
        check(d,usd=rate)
    for r in rows(HERE,"habitat"):
        d=data["Habitat",r["fund"],note.ISSUERS[r["isin"]][0]]
        check(d,note_page=31,clp_k=r["clp_thousand"],usd=r["usd"],fx=note.FX)
        assert d["date_listed"]=="2025-10-01"
    sec=rows(extra,"class_marks")
    assert len(sec)==8
    for t,cents in (("VOO",61238),("VUG",47961),("VTV",18649)):
        q=[(F(r["quantity"]),F(r["usd"])) for r in sec if r["ticker"]==t]
        left=ceil(max((100*d-50)/n for n,d in q))
        right=floor(min((100*d+50)/n for n,d in q))
        assert left==right==cents
    print("Reconciled all 60 CLP note cells, 15 USD amounts, three rates and eight SEC marks")


def main():
    if not __debug__:
        raise RuntimeError("Assertions required")
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--chapter",type=Path,default=HERE.parent)
    chapter=cli.parse_args().chapter.resolve()
    out=chapter/"results"
    raw=replay(chapter)
    check=Audit()
    check_accounts(out,raw,check)
    placements(out,raw,check)
    supplement(out,check)
    records(chapter/"extra",check)
    crosswalk.results(chapter/"extra",out,rows,keyed,check)
    print(check.values,"field comparisons, largest absolute deviation",f"{float(check.largest):.6g}")


if __name__=="__main__":
    main()
