"""Reconcile normalized data with positions checked at the source.

Default mode uses previously recorded source fingerprints. The optional
--indexed mode accepts reader-indexed material as documented in sources.md.
The position identifiers are local row numbers, not public bank IDs.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import re

from comparison import rows

HERE=Path(__file__).resolve().parent
DETAIL=("cet0 cet1 cmin rwa0 rwa1 loan loan_pct first first_pct junior junior_pct "
        "ci ci_pct cre cre_pct card card_pct consumer consumer_pct other other_pct "
        "ppnr nii noninterest expense other_revenue provision securities trade misc "
        "pretax oci aoci0 aoci1").split()
LOANS="loan first junior ci cre card consumer other".split()
SERIES="res card other".split()
N_BANKS={2024:31,2025:22,2026:32}


def normalized(raw):
    if raw in ("n.a.",""):
        return "NA"
    d=Decimal(raw)*100
    assert d==int(d), d
    return str(int(d))


def put(store,scope,number,columns,values):
    for name,v in zip(columns,values,strict=True):
        pos=str(number),name
        assert pos not in store[scope]
        store[scope][pos]=normalized(v)


def current(path):
    fields=defaultdict(dict)
    for f,tag,key,vars_ in [("stress","detail","index",DETAIL),
                             ("totals","total",None,DETAIL),
                             ("loan-summary","summary","row",LOANS)]:
        for r in rows(path,f):
            number=r[key] if key else "aggregate"
            put(fields,tag+r["year"],number,vars_,[r[z] for z in vars_])
    for r in rows(path,"ffiec"):
        for measure in ("chg","del"):
            vars_=[v+"_"+measure for v in SERIES]
            put(fields,"ffiec"+r["adjustment"]+measure,r["quarter"],vars_,[r[z] for z in vars_])
    return fields


# Original line-index method transcribed for optional, separate web verification.
# These locators record the audit-day text rendering. Any provider reflow or
# vintage change requires a mapping review against the public table names.
def lines(path,i):
    result={}
    for row in (path/(str(i)+".txt")).read_text(encoding="utf-8").split("\n"):
        m=re.match(r"^L(\d+)(?:@P[\d-]+)?:\s*(.*)$",row)
        if not m:
            continue
        j=int(m[1])
        raw=m[2].replace("−","-").replace("\x02","")
        text=" ".join(re.sub("【[^】]*】","",raw).split())
        if j not in result or len(text)>len(result[j]):
            result[j]=text
    return result


def one_dec(raw):
    return re.findall(r"-?\d+\.\d",raw.replace("–","-").replace(",",""))


def appendix(source,n,year):
    dividers=sorted(j for j,t in source.items() if re.search(r"Table A\.\d+\.",t))
    assert len(dividers)==n+1
    fields=[(r"common equity tier 1 capital ratio",3),
            (r"risk-weighted assets(?:1| )*\(?billions of dollars",2),
            (r"loan losses\s+-?\d+\.\d",16),
            (r"pre-provision net revenue",1),(r"net interest income",1),
            (r"noninterest income",1),(r"noninterest expense",1),(r"other revenue",1),
            (r"provisions for loan",1),(r"credit losses on investment",1),
            (r"trading and counterparty",1),(r"other losses/gains",1),
            (r"net income before taxes\s+-?\d+\.\d",1),
            (r"other comprehensive income(?:\d|\s)*-?\d+\.\d",1),
            (r"AOCI included in capital",2)]
    for left,right in zip(dividers,dividers[1:]):
        raw=" ".join(source[j] for j in range(left,right) if not source[j].startswith("**Note"))
        raw=" ".join(re.sub(r"\^\{\d+\}"," ",raw).replace("|"," ").split())
        values=[]
        for col,(pattern,size) in enumerate(fields):
            if col==7 and year==2026:
                values.append("")
                continue
            start=re.search(pattern,raw,re.I)
            assert start,(left,pattern)
            raw=raw[start.start():]
            values.extend(one_dec(raw)[:size])
        yield values


def indexed(path):
    fields=defaultdict(dict)
    for i,year,first in [(1,2024,2296),(3,2025,1663),(4,2026,3339)]:
        source=lines(path,i)
        n=N_BANKS[year]
        for k,values in enumerate(appendix(source,n,year),1):
            put(fields,"detail"+str(year),k,DETAIL,values)
        for k in range(1,n+2):
            put(fields,"summary"+str(year),k,LOANS,one_dec(source[first+k-1])[-8:])
    agg=[(0,2024,[34,39,334,202,205,206,209,210,213,214,215,216,219,222,225]),
         (2,2025,[24,29,247,129,132,133,136,137,140,141,142,143,146,149,152]),
         (4,2026,[340,345,686,496,498,499,500,None,501,502,503,505,507,508,510])]
    for i,year,ids in agg:
        source=lines(path,i)
        pairs=list(range(ids[2],ids[2]+8))
        if year==2026:
            pairs[-1]=694
        values=[]
        for j in ids[:2]+pairs:
            values.extend(one_dec(source[j]))
        values.extend(one_dec(source[j])[0] if j else "" for j in ids[3:-1])
        values.extend(one_dec(source[ids[-1]]))
        put(fields,"total"+str(year),"aggregate",DETAIL,values)
    for i in (5,6,7,8):
        t="chg" if i%2 else "del"
        scope="ffiec"+("NSA" if i<7 else "SA")+t
        source=lines(path,i)
        for j in range(35,179):
            parts=[v.strip() for v in source[j].split("|")]
            put(fields,scope,parts[0].replace(":","Q"),[c+"_"+t for c in SERIES],
                [parts[v] for v in (2,6,7)])
    return fields


def verify(current):
    counts=missing=0
    for r in rows(HERE,"web-matches"):
        group=current.pop(r["scope"])
        data="".join("|".join([i,name,value])+"\n" for (i,name),value in sorted(group.items()))
        assert sha256(data.encode("utf-8")).hexdigest()==r["normalized_sha256"],r["scope"]
        assert len(group)==int(r["positions"])
        assert list(group.values()).count("NA")==int(r["missing"])
        counts+=len(group)
        missing+=int(r["missing"])
    assert not current and counts==5424 and missing==41
    print("Source-position checks",counts,"including",missing,"blanks")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser=argparse.ArgumentParser()
    parser.add_argument("--chapter",type=Path,default=HERE.parent)
    parser.add_argument("--indexed",type=Path,help="Optional separate source inputs")
    opts=parser.parse_args()
    verify(current(opts.chapter/"data"))
    if opts.indexed:
        verify(indexed(opts.indexed))
