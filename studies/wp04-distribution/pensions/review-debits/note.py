"""Post-seal extraction and arithmetic check of a comparative cash note."""
import csv,argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from math import ceil,floor
from balance import HERE,F,inputs,save,lock

ISSUERS={"US9229083632":("VOO",F("1.740000")),
         "US9229087369":("VUG",F(".506800")),
         "US9229087443":("VTV",F(".943300"))}
FX=F("961.24")
HALF=F(".5")
CENT=F(".005")
PRINT=F(".0000005")


def authority(raw):
    lines=[]
    for tbl in ("fundassets","fundflows"):
        for row in raw[tbl]:
            for k,value in row.items():
                if k not in ("manager","period_end","fund"):
                    lines.append("|".join([row["manager"],row["period_end"],row["fund"],k,value]))
    for r in raw["months"]:
        for k in ("A","B","C","D","E","total"):
            lines.append("|".join([r["manager"],r["month"],"monthly",k,r[k]]))
    payload="\n".join(sorted(lines))+"\n"
    assert len(lines)==1056
    assert sha256(payload.encode()).hexdigest()=="19c1d98b3140101fce867ed2adc68365b608a39951b67ca6e83a554a56ed8e32"


def currency(data,delta,width):
    """Smallest max absolute CLP error after common exchange-rate choice."""
    lower=FX-width
    upper=FX+width
    best=F(0)
    for _,u,c in data:
        best=max(best,c-upper*(u+delta)/1000,lower*(u-delta)/1000-c)
        for _,v,d in data:
            # Pair the lower rate constraint of this row with each upper.
            best=max(best,(c*(v-delta)-d*(u+delta))/(u+v))
    def interval(tol):
        lo=max([lower]+[1000*(c-tol)/(u+delta) for _,u,c in data])
        hi=min([upper]+[1000*(c+tol)/(u-delta) for _,u,c in data])
        return lo,hi
    a,b=interval(best)
    assert a<=b
    if best>0:
        low,high=interval(best-F("1e-10"))
        assert low>high
    low,high=interval(HALF)
    assert (low<=high)==(best<=HALF)
    return dict(dollar_error=delta,rate_error=width,min_clp_error=best,fx_at_min=a,
            low_if_half=low,high_if_half=high,half_ok=int(low<=high),full_ok=int(best<=1))


def run(raw,root):
    authority(raw)
    with (HERE/"habitat.csv").open(newline="") as f:
        data=list(csv.DictReader(f))
    assert len({(x["fund"],x["isin"]) for x in data})==15
    terms=[]
    cases=[]
    currency_base=[]
    currency_integer=[]
    for code,(j,dividend) in ISSUERS.items():
        selected=[r for r in data if r["isin"]==code]
        assert len(selected)==5
        for k in (F(1),F(".9"),F(".85"),F(".7")):
            # The same true rate must satisfy all five filings per ETF.
            possible=[(dividend-PRINT,dividend+PRINT)]
            hits=0
            for r in selected:
                u=F(r["usd"])
                c=F(r["clp_thousand"])
                n=round(u/(dividend*k))
                mismatch=n*k*dividend-u
                if abs(mismatch)<=CENT:
                    hits+=1
                first=ceil((u-CENT)/(k*(dividend+PRINT)))
                last=floor((u+CENT)/(k*(dividend-PRINT)))
                feasible=[]
                for a,b in possible:
                    for q in range(first,last+1):
                        left=max(a,(u-CENT)/(k*q))
                        right=min(b,(u+CENT)/(k*q))
                        if left<=right:
                            feasible.append((left,right))
                possible=feasible
                if k==1:
                    assert abs(mismatch)<=CENT
                    name=j+"."+r["fund"]
                    currency_base.append((name,u,c))
                    currency_integer.append((name,n*dividend,c))
                    terms.append(dict(fund=r["fund"],wrapper=j,usd=u,clp_thousand=c,
                           distribution=dividend,shares=n,usd_residual=mismatch,
                           clp_gap=c-u*FX/1000,half_ok=int(abs(c-u*FX/1000)<=HALF)))
            cases.append(dict(wrapper=j,receipt_factor=k,exact_rate_compatible_rows=hits,
                    exact_rate_all=int(hits==5),common_rounded_rate_all=int(bool(possible)),
                    common_rate_low=min((a for a,b in possible),default=None),
                    common_rate_high=max((b for a,b in possible),default=None)))
    fx=[]
    for source,amounts,delta in (("published",currency_base,F()),
            ("allow_cents",currency_base,CENT),("full_units",currency_integer,F())):
        for width in (F(),CENT):
            fx.append(dict(source=source,**currency(amounts,delta,width)))
    save(root,"units",terms)
    save(root,"factors",cases)
    save(root,"currency",fx)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use unoptimized Python")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--chapter",type=Path,default=HERE.parent)
    p.add_argument("--save",type=Path)
    a=p.parse_args()
    lock(HERE,"NOTE.sha256")
    raw=inputs(a.chapter)
    if a.save:
        a.save.mkdir(exist_ok=False)
        run(raw,a.save)
    else:
        with TemporaryDirectory() as d:
            run(raw,Path(d))
            for f in Path(d).glob("*.csv"):
                assert f.read_bytes()==(HERE/"note"/f.name).read_bytes(),f.name
        print("1,056 direct data checks and Habitat note replay passed.")
