"""Shared offline input integrity and output conventions."""
from __future__ import annotations
import csv
from fractions import Fraction as F
from pathlib import Path
from hashlib import sha256

HERE=Path(__file__).resolve().parent
INPUT_HASH="ace3596c920c08c0f8368477886230e979229e98feb6bbc14d53a20ea9ac5824"


def lock(base,name):
    for line in (base/name).read_text(encoding="utf-8").splitlines():
        digest,path=line.split(maxsplit=1)
        assert sha256((base/path).read_bytes()).hexdigest()==digest,path


def load(base):
    assert sha256((base/"INPUTS.sha256").read_bytes()).hexdigest()==INPUT_HASH
    for name in ("SELECTION.sha256","DESIGN.sha256","INPUTS.sha256"):
        lock(base,name)
    datasets={}
    for line in (base/"INPUTS.sha256").read_text(encoding="utf-8").splitlines():
        _,name=line.split(maxsplit=1)
        if name.endswith(".csv"):
            with (base/name).open(newline="",encoding="utf-8-sig") as f:
                datasets[Path(name).stem]=list(csv.DictReader(f))
    assert len(datasets)==10
    return datasets


def index(data,*keys):
    by={tuple(r[k] for k in keys):r for r in data}
    assert len(data)==len(by)
    return by


def units(val,digits=12):
    """Round a fraction to decimal text, avoiding floating-point conversion."""
    if val is None:
        return ""
    if not isinstance(val,F):
        return str(val)
    if val.denominator==1:
        return str(val.numerator)
    factor=10**digits
    q=round(val*factor)
    sign="-" if q<0 else ""
    whole,part=divmod(abs(q),factor)
    return f"{sign}{whole}.{part:0{digits}d}"


def save(root,name,rows):
    assert rows
    with (root/(name+".csv")).open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(list(rows[0]))
        for row in rows:
            assert tuple(row)==tuple(rows[0])
            w.writerow([units(x) for x in row.values()])
