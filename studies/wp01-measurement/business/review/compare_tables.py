"""After both freezes, key-based comparison with the independently authored tables."""
import csv
from collections import defaultdict
from hashlib import sha256
from itertools import product
from math import isclose
from checks import HERE, verify


def read(base,name):
    with (base/(name+".csv")).open(encoding="utf-8",newline="") as fp:
        return list(csv.DictReader(fp))


def pick(row,fields):
    return tuple(row[k] for k in fields.split())


def lookup(base,name,keys):
    rows=read(base,name)
    idx={pick(row,keys):row for row in rows}
    verify(len(rows)==len(idx),f"Duplicated key for {name}")
    return idx


class Comparison:
    def __init__(self,root):
        self.root=root
        self.totals={}

    def test(self,name,n,keys,numeric,fn):
        data=lookup(self.root/"tables",name,keys)
        verify(len(data)==n,(name,"row count",len(data),n))
        for key,r in data.items():
            observed=pick(r,numeric)
            expect=fn(*key)
            verify(len(observed)==len(expect),(name,key,"column count"))
            for label,x,z in zip(numeric.split(),observed,expect):
                if z in (None,"") or isinstance(z,str) and not number(z):
                    ok=x==("" if z is None else z)
                else:
                    ok=x!="" and isclose(float(x),float(z),abs_tol=1.1e-9,rel_tol=2e-12)
                verify(ok,(name,key,label,"author",x,"audit",z))
        self.totals[name]=(n,len(numeric.split())*n)


def number(s):
    try:
        float(s)
        return True
    except ValueError:
        return False


def sources(root):
    blocks=defaultdict(list)
    # Preserve display precision and E/F marks while using a fixed industry order.
    rows=read(root/"monthly","sector")
    for r in rows:
        blocks[r["month"]].append(",".join(r.values()))
    saved=read(HERE,"calendar_sources")
    verify(len(saved)==len(blocks)==39,"Calendar audit coverage")
    for day in saved:
        m=day["month"]
        items=sorted(blocks[m],key=lambda s:("-" in s.split(",")[0],s))
        verify(len(items)==int(day["rows"])==15,m)
        digest=sha256(("\n".join(items)+"\n").encode()).hexdigest()
        verify(digest==day["sectors_sha256"],f"Official display discrepancy {m}")

