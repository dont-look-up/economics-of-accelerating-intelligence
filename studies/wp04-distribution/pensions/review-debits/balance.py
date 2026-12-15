"""Manager and fund margins. No outcomes are imputed for the missing firm."""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction as F
from csv import DictReader,writer
from collections import defaultdict

HERE=Path(__file__).resolve().parent
CROSS="ec62b98bdc3a1f489d08509bb9a509f244a3bf0717379d9b3450fde1f8155715"
OLD="ace3596c920c08c0f8368477886230e979229e98feb6bbc14d53a20ea9ac5824"
Y0="2025-09-30"
Y1="2026-09-30"
TYPES="ABCDE"
PROXIES=("foreign_equity","foreign_excess","loan","loan_excess")
PARTS=("programmed","temporary","inheritance","premiums","funeral","surplus","redistributed")
PRICED=("VUG","VOO","IVV")
NAMED=PRICED+("VTV","EWT","smallcap")


def lock(folder,name,expected=None):
    file=folder/name
    if expected:
        assert sha256(file.read_bytes()).hexdigest()==expected
    for row in file.read_text(encoding="utf-8").splitlines():
        value,rel=row.split(maxsplit=1)
        assert sha256((folder/rel).read_bytes()).hexdigest()==value,rel


def inputs(base):
    lock(base,"CROSS.sha256",CROSS)
    lock(base,"DEBITS.sha256")
    lock(base,"STATEMENTS.sha256")
    lock(base,"INPUTS.sha256",OLD)
    def read(path):
        with (base/(path+".csv")).open(encoding="utf-8-sig",newline="") as f:
            return list(DictReader(f))
    files={name:read("extra/"+name) for name in ("months","fundassets","fundflows","managers")}
    for name in ("cl_funds","cl_system","us_nport","us_schedules"):
        files[name]=[r for r in read("data/"+name) if r["date"]==Y0]
    return files


def value(z):
    if z is None:
        return ""
    if not isinstance(z,F) or z.denominator==1:
        return str(z)
    t=round(z*10**12)
    a,b=divmod(abs(t),10**12)
    return ("-" if t<0 else "")+f"{a}.{b:012d}"


def save(folder,name,records):
    assert records
    with (folder/(name+".csv")).open("w",encoding="utf-8",newline="") as f:
        out=writer(f,lineterminator="\n")
        out.writerow(records[0])
        for r in records:
            assert tuple(r)==tuple(records[0])
            out.writerow([value(z) for z in r.values()])


def ledger(raw,folder):
    cov=[]
    totals=[]
    checks=[]
    month={(r["month"],r["manager"]):r for r in raw["months"]}
    managers=[r["manager"] for r in raw["managers"]]
    assert len(set(managers))==len(managers)==6
    aset={(r["period_end"],r["manager"],r["fund"]):r for r in raw["fundassets"]}
    debit={(r["period_end"],r["manager"],r["fund"]):r for r in raw["fundflows"]}
    assert len(aset)==len(debit)==60 and aset.keys()==debit.keys()
    for d in (Y0,Y1):
        for m in managers:
            for t in TYPES:
                a=aset[d,m,t]
                f=debit[d,m,t]
                sub=sum(int(f[k]) for k in PARTS)
                debit_gap=int(f["benefits"])-sub
                closing_gap=int(f["patrimony_flow"])-int(f["patrimony"])
                monthly_gap=int(a["total_assets"])-1000*int(month[d,m][t])
                assert all(int(f[k])>=0 for k in PARTS)
                assert int(a["total_assets"])>=int(f["patrimony"])>=int(f["mandatory"])>0
                checks.append(dict(date=d,manager=m,fund=t,programmed=int(f["programmed"]),
                    premiums=int(f["premiums"]),benefits=int(f["benefits"]),sum_parts=sub,
                    debit_gap=debit_gap,half_debit_ok=int(abs(debit_gap)<=4),
                    closing_gap=closing_gap,half_close_ok=int(abs(closing_gap)<=1),
                    asset_gap_thousand=monthly_gap,half_month_ok=int(abs(monthly_gap)<=500),
                    full_month_ok=int(abs(monthly_gap)<=1001)))
        for ts in (*TYPES,"AB","CDE",TYPES):
            all_assets=sum(int(month[d,"All"][t]) for t in ts)
            available=sum(int(aset[d,m,t]["total_assets"]) for m in managers for t in ts)
            uno=sum(int(month[d,"Uno"][t]) for t in ts)
            coverage=F(available,1000*all_assets)
            expanded=available+1000*uno
            marked=sum(int(month[d,m][t]) for t in ts for m in managers+["Uno"])
            cov.append(dict(end=d,types=ts,observed_thousand=available,monthly_million=all_assets,
                      uno_million=uno,coverage=coverage,combined_thousand=expanded,
                      combined_gap_thousand=expanded-1000*all_assets,monthly_gap_million=marked-all_assets))
            for manager in ["All",*managers]:
                cells=[debit[d,m,t] for m in managers if m==manager or manager=="All" for t in ts]
                fields={k:sum(int(r[k]) for r in cells) for k in ("benefits",*PARTS)}
                p=[int(r["programmed"]) for r in cells]
                sums={k:sum(int(debit[d,m,t][k]) for m in managers if m==manager or manager=="All"
                      for t in TYPES) for k in ("programmed","premiums")}
                totals.append(dict(end=d,manager=manager,types=ts,n=len(cells),**fields,
                     failed_positive=sum(z<=1 for z in p),minimum_programmed=min(p),
                     share_programmed=F(fields["programmed"],sums["programmed"]),
                     share_premiums=F(fields["premiums"],sums["premiums"])))
    save(folder,"report_checks",checks)
    save(folder,"coverage",cov)
    save(folder,"totals",totals)
    marks=raw["cl_system"][0]
    total=F(marks["total_usd"])
    clp=F(month[Y0,"All"]["total"])
    monthly={r["fund"]:r for r in raw["cl_funds"]}
    assert clp==F(monthly["All"]["monthly_clp"])
    assert all(int(month[Y0,"All"][t])==int(monthly[t]["monthly_clp"]) for t in TYPES)
    return managers,month,aset,debit,monthly,total,clp


def portfolio(raw,folder):
    amounts=raw["cl_system"][0]
    primary={r["ticker"]:r for r in raw["us_nport"]}
    schedule={r["ticker"]:r for r in raw["us_schedules"]}
    weights={}
    x={j:F(amounts[j]) for j in NAMED}
    observations=[]
    adverse={}
    for j in NAMED:
        if j not in PRICED:
            weights[j]=F()
            continue
        n=primary[j]
        if n["search"]=="matched":
            pos,nav,tick=F(n["nvda_usd"]),F(n["net_assets_usd"]),F(".01")
        else:
            assert n["search"]=="retrieval_gap"
            u=schedule[j]
            pos,nav,tick=F(u["nvda_value"]),F(u["net_assets"]),F(1)
        weights[j]=pos/nav
        adverse[j]=(pos-tick)/(nav+tick)
        observations.append(dict(wrapper=j,sources=n["search"],position=x[j],weight=weights[j],
                  objective=x[j]*weights[j],adverse_weight=adverse[j]))
    save(folder,"positions",observations)
    return x,weights,adverse
