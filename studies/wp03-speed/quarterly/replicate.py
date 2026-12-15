#!/usr/bin/env python3
"""Replay all empirical transcriptions, stress scenarios and checks offline."""
import argparse
from collections import defaultdict
import csv
from io import StringIO
from pathlib import Path

from surveys import ROOT, validate, us, za, france, caba, euro
from experiment import (eu_experiment, us_experiment, za_experiment,
                        prospective, sparse_experiment)
from checks import historical, common_check, prospective_stress
from certificate import certify
from tests import tests
from report import tables


def build():
    validate()
    tests()
    out=defaultdict(list)
    monthly,ref=us()
    europe,eu_boxes,lit=euro(out)
    south,za_boxes,editions,age,front=za(out)
    france(out)
    caba(out)
    control=us_experiment(out,monthly,ref)
    eu_experiment(out,europe,eu_boxes,lit,control)
    za_experiment(out,south,za_boxes,editions,age,control)
    common_check(out)
    prospective(out,south)
    certify(out)
    prospective_stress(out,south)
    historical(out,south)
    sparse_experiment(out,control,europe,south,front)
    return out


def fmt(x):
    if isinstance(x,float):
        return f"{x if abs(x)>5e-13 else 0.:.12f}"
    return x


def encode(rows):
    file=StringIO()
    # Month offsets have wider support than quarterly offsets.
    head=list(dict.fromkeys(k for r in rows for k in r))
    writer=csv.DictWriter(file,fieldnames=head,lineterminator="\n")
    writer.writeheader()
    for r in rows:
        writer.writerow({k:fmt(v) for k,v in r.items()})
    return file.getvalue()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true",help="rewrite generated snapshots")
    args=parser.parse_args()
    out=build()
    tab=tables(out)
    for folder,data in (("results",{k+".csv":encode(v) for k,v in out.items()}),
                        ("tables",tab)):
        root=ROOT/folder
        if args.write:
            root.mkdir(exist_ok=True)
        for name,content in data.items():
            p=root/name
            val=content.encode("utf-8")
            if args.write:
                p.write_bytes(val)
            if p.read_bytes()!=val:
                raise ValueError("replay discrepancy "+str(p))
        unexpected=[p.name for p in root.iterdir() if p.is_file() and p.name not in data]
        if unexpected:
            raise ValueError("untracked outputs "+str(unexpected))
    print("WP03-Q | checks passed |",sum(map(len,out.values())),"rows in",
          len(out),"snapshots |",len(tab),"generated typesetting inputs")


if __name__=="__main__":
    main()
