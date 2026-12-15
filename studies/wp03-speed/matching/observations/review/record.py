"""Audit the two independently retrieved FRED text tables against the input CSV.

The ordinary offline command reuses audit fingerprints. Optional --tables
accepts rendered text with month-start dates and a separator followed by
the reported integer, one row per line. FRED tables roll to new vintages.
"""
from __future__ import annotations

import argparse
import csv
from hashlib import sha256
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
CODES=("JTSJOL","JTSHIL")


def table(text,code):
    assert code in text and "Seasonally Adjusted" in text
    assert "Level in Thousands" in text and "Monthly" in text
    assert "2026-12-01 9:10 AM CST" in text
    pat=r"^.*?(\d{4}-\d{2})-01\s*\|\s*(\d+)\s*$"
    rows=re.findall(pat,text,re.M)
    values=dict(rows)
    assert len(rows)==len(values)==311
    return values


def checks(series):
    out=[]
    for code in CODES:
        raw=series[code]
        first,last=min(raw),max(raw)
        assert (first,last,len(raw))==("2000-12","2026-10",311)
        payload="".join(f"{code},{dt},{raw[dt]}\n" for dt in sorted(raw)).encode("ascii")
        out.append([code,first,last,str(len(raw)),sha256(payload).hexdigest()])
    return out


def input_check(folder):
    listing=folder/"INPUTS.sha256"
    assert sha256(listing.read_bytes()).hexdigest()==(
        "49fb7bc9c247ae0261588c89edc7ec3d97d47f025678c3fe0c9a13c083f33eed")
    for line in listing.read_text().splitlines():
        digest,name=line.split()
        assert sha256((folder/name).read_bytes()).hexdigest()==digest,name
    with (folder/"jolts.csv").open(newline="",encoding="utf-8") as f:
        entries=list(csv.DictReader(f))
    assert len(entries)==311
    return {code:{r["month"]:r[code] for r in entries} for code in CODES}


def audit(folder,tables=None,save=False):
    values=input_check(folder)
    if tables is not None:
        source={code:table(text,code) for code,text in zip(CODES,tables,strict=True)}
        assert values==source
        if save:
            with (HERE/"source-audit.csv").open("w",newline="",encoding="utf-8") as f:
                w=csv.writer(f,lineterminator="\n")
                w.writerow(("series","first","last","count","normalized_sha256"))
                w.writerows(checks(source))
    with (HERE/"source-audit.csv").open(newline="",encoding="utf-8") as f:
        expected=list(csv.reader(f))[1:]
    assert checks(values)==expected
    print("FRED source fingerprints agree on 622 published positions")


if __name__=="__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    parser=argparse.ArgumentParser()
    parser.add_argument("--chapter",type=Path,default=HERE.parent)
    parser.add_argument("--tables",type=Path,nargs=2)
    args=parser.parse_args()
    texts=[f.read_text(encoding="utf-8") for f in args.tables] if args.tables else None
    audit(args.chapter/"observations",texts)
