"""Numbers refer to comparable entries only. A failed check stops the script."""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path
from math import isfinite


def rows(path, name):
    with (Path(path)/(name+".csv")).open(newline="",encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def index(items, *keys):
    out={}
    for item in items:
        key=tuple(item[k] for k in keys)
        assert key not in out,key
        out[key]=item
    return out


class Check:
    def __init__(self):
        self.rows=self.plain=self.numerics=self.bounds=0
        self.maximum=self.atol=0.
        self.where=""
    def row(self, label):
        self.rows+=1
        self.where=label
        return self
    def exact(self, l, r):
        assert str(l)==str(r),(self.where,l,r)
        self.plain+=1
    def num(self, l, r, tol=1e-10):
        err=abs(float(l)-float(r))
        assert isfinite(err) and err<=tol,(self.where,l,r,err,tol)
        self.maximum=max(self.maximum,err)
        self.atol=max(self.atol,tol)
        self.numerics+=1
    def le(self, l, r, tol=1e-10):
        assert float(l)-float(r)<=tol,(self.where,l,r)
        self.bounds+=1
    def check(self, base, expected, tol=1e-10):
        for name,value in expected.items():
            if isinstance(value,str):
                self.exact(base[name],value)
            else:
                self.num(base[name],value,tol)


def bundle():
    assert __debug__
    return defaultdict(Check)


def verify(path, groups, save=False):
    if not __debug__:
        raise ValueError("Use Python with assertions enabled")
    report=[dict(table=name,rows=g.rows,exact=g.plain,numbers=g.numerics,bounds=g.bounds,
               max_abs=f"{g.maximum:.8g}",largest_tolerance=f"{g.atol:.1g}")
                for name,g in sorted(groups.items())]
    if save:
        with path.open("w",encoding="utf-8",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(report[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows(report)
    else:
        with path.open("r",encoding="utf-8",newline="") as f:
            for old,new in zip(csv.DictReader(f),report,strict=True):
                # Each comparison is checked individually. Last-digit errors
                # can vary with the host's implementation of exp and log.
                for k in new:
                    if k!="max_abs":
                        assert old[k]==str(new[k]),(k,old,new)
    print(len(report),"comparison groups across",sum(v.rows for v in groups.values()),
          "records and",sum(v.plain+v.bounds+v.numerics for v in groups.values()),
          "tests. Largest numerical discrepancy",max(g.maximum for g in groups.values()))
