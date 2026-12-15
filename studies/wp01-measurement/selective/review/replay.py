"""Rebuild public aggregates from a private local copy of the fixed source."""
from argparse import ArgumentParser
from pathlib import Path
from fractions import Fraction as F
from hashlib import sha256
import io
import csv

from estimates import HERE, read, aggregate, arms, impute
from rank import compute
from checks import check_outcomes, check_paths, matrix_check


def serialize(rows):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator="\n")
    w.writeheader()
    for row in rows:
        w.writerow({k:(f"{float(v):.12f}" if isinstance(v,(F,float)) else v) for k,v in row.items()})
    return s.getvalue().encode()


def tables(rows):
    base=aggregate(rows)
    fill=impute(rows)
    base["sample"]=[dict(allowed=j,issues=len(arm),
                         missing_review=sum(r.review is None for r in arm),
                         zero_review=sum(r.review==0 for r in arm),
                         missing_forecast=sum(r.f1 is None for r in arm),
                         imputed_minutes=fill[j]) for j,arm in enumerate(arms(rows))]
    base.update(compute(rows))
    return {k+".csv":serialize(v) for k,v in base.items()}


def main():
    if not __debug__:raise RuntimeError("Assertions must be enabled.")
    p=ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path,help="Private data_complete.csv")
    p.add_argument("--write",type=Path,help="Write aggregate output to a new directory")
    args=p.parse_args()
    rows=read(args.input)
    matrix_check(rows)
    check_outcomes()
    check_paths()
    data=tables(rows)
    if args.write:
        args.write.mkdir(parents=True,exist_ok=False)
        for fname,b in data.items():
            (args.write/fname).write_bytes(b)
    else:
        for fname,b in data.items():
            assert b==(HERE/"first"/fname).read_bytes(),fname
        for line in (HERE/"FIRST.sha256").read_text().splitlines():
            h,name=line.split(maxsplit=1)
            assert sha256((HERE/name).read_bytes()).hexdigest()==h,name
    print("Verified counts, OLS, small couplings and rank paths.",len(data),"aggregate tables.")


if __name__=="__main__":
    main()
