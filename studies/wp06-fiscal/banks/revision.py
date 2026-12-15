"""Reported arithmetic supplements following the main calculations."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from core import check,mean,scores,same
from history import CLASSES,read_rates,conversion,label,HALF
from intervals import fit
from stress import E,FAMILY,derive,read_banks


def breaks(out):
    for adj in ("NSA","SA"):
        rates=read_rates(adj)
        for span,a,b in (("through2009",1991,2009),("from2011",2011,2026),
                         ("nonnegative",1991,2026),("from2002",2002,2026),
                         ("omit2010",1991,2026)):
            dates=[t for t in list(rates)[1:] if a*4<t<=(b+1)*4-1 and (
                span!="omit2010" or not (4*2010<=t<=4*2011))]
            for kind in (*CLASSES,"all"):
                cells=[(t,k) for t in dates for k in CLASSES if
                       (kind=="all" or k==kind) and (span!="nonnegative" or rates[t][k][0]>=0)]
                lines=[line for t,k in cells for line in conversion(rates,t,k,HALF)]
                out["rate_breaks"].append(dict(adjustment=adj,span=span,asset=kind,
                        count=len(cells),**fit(lines)))
        for omit in (0,1):
            rows=[x for x in out["predictions"] if x["adjustment"]==adj and x["omit"]==omit]
            for rule in ("last","year","four","common","separate","dynamic"):
                y=[x["annual"] for x in rows]
                z=[x[rule] for x in rows]
                out["rate_pool"].append(dict(adjustment=adj,omit=omit,rule=rule,
                           visible=sum(abs(a-b)>=.10 for a,b in zip(y,z)),**scores(y,z)))


def household(out):
    banks,totals=read_banks(defaultdict(list))
    for y,tot in totals.items():
        # The main scale table uses total bank losses even when the priced
        # base is the household subset. Here price only that subset's loss.
        grid=[]
        for z in product((-E,E),repeat=8):
            loss=sum(tot[k]+z[j] for j,k in enumerate(FAMILY))
            avg=sum(100*(tot[k]+z[j])/(tot[k+"_pct"]+z[j+4]) for j,k in enumerate(FAMILY))
            grid.append(F(40000,9)*loss/avg)
        central=F(40000,9)*sum(tot[k] for k in FAMILY)/sum(
              100*tot[k]/tot[k+"_pct"] for k in FAMILY)
        out["house_scale"].append(dict(year=y,annual_bp=central,lower=min(grid),upper=max(grid)))
        counts=defaultdict(int)
        for row in banks[y]:
            t=derive(row)
            if t["depletion"]*t["ratio_drop"]<0:
                counts["opposite_ratio"]+=1
            if t["denominator"]<0:
                counts["growing_rwa"]+=1
            if t["dollars"]<0:
                counts["gain"]+=1
            for code in ("loan","house","income"):
                cell,=[a for a in out["bank_fit"] if a["year"]==y and a["model"]==code and
                                a["index"]==row["index"]]
                counts["blocked_"+code]+=int(not cell["compatible"])
        pairs=[x for x in out["ordering"] if x["year"]==y]
        for item in ("tie","reverse","robust"):
            counts[item]=sum(x[item] for x in pairs)
        for g,tag in ((F(1),"one"),(F(".79"),"tax")):
            cell=[a for a in out["residual"] if a["year"]==y and a["factor"]==g and a["index"]]
            counts["positive_"+tag]=sum(a["center"]>0 for a in cell)
            counts["strict_"+tag]=sum(a["strict"]>0 for a in cell)
        out["stress_summary"].append(dict(year=y,count=len(banks[y]),pairs=len(pairs),
             opposite_ratio=counts.pop("opposite_ratio",0),gain=counts.pop("gain",0),**counts))


def run(out):
    breaks(out)
    household(out)

