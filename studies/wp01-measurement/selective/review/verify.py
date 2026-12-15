"""Read-only independent audit. Supply a private input for the full replay."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path

from checks import check_outcomes, check_paths, matrix_check
from compare import compare
from estimates import HERE,read
from rank import critical
from replay import tables
from supplement_check import check_examples


def digest_file(path):
    return sha256(path.read_bytes()).hexdigest()


def verify_manifest(base,name):
    count=0
    for line in (base/name).read_text(encoding="utf-8").splitlines():
        digest,filename=line.split(maxsplit=1)
        if digest_file(base/filename)!=digest:
            raise ValueError(f"Hash mismatch in {name} for {filename}")
        count+=1
    return count


def records(path):
    with path.open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))


def public_checks(study):
    check_paths()
    check_outcomes()
    check_examples()
    published=records(study/"tables"/"critical_values.csv")
    assert len(published)==27
    for line in published:
        m,h=int(line["fair"]),int(line["fair_allowed"])
        actual=critical(m,h)
        assert actual==tuple(int(line[k]) for k in ("d","paths_before","paths_in_band","paths_total"))
    first=records(HERE/"first"/"confidence.csv")
    refined=records(study/"tables"/"refined.csv")
    assert len(refined)==8
    for row in refined:
        relevant=[x for x in first if x["force_zeros"]=="1"
                  and x["mode"]=={"unbounded":"unknown","arm_mean":"fill"}[row["review"]]
                  and x["blocks"]==row["arbitrary"]
                  and x["method"]=={"shared_split":"projection_first","union_first":"union_first"}[row["order"]]]
        test,=relevant
        for field in ("share","gain","vs_never","vs_always"):
            for end in ("lo","hi"):
                source=("inc" if field=="share" else field)+("_min" if end=="lo" else "_max")
                assert abs(float(test[source])-float(row[field+"_"+end]))<1e-8
    assert len(records(HERE/"comparison.csv"))==17
    print("Checked exact finite examples, 27 rank thresholds and 8 refined projections against frozen outputs.",flush=True)


def main():
    if not __debug__:raise RuntimeError("Assertions must remain enabled.")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--study",type=Path,default=HERE.parent)
    g=p.add_mutually_exclusive_group()
    g.add_argument("--source",type=Path,help="Private path to the exact original CSV")
    g.add_argument("--without-source",action="store_true",help="Explicitly limit checks to public records")
    args=p.parse_args()
    study=args.study.resolve()
    first=verify_manifest(HERE,"FIRST.sha256")
    allfiles=verify_manifest(HERE,"SHA256SUMS")
    assert digest_file(study/"design.md")=="ab851621296a8796afb8e2eaa09b2e53344084de54217d264e1a676eac09ccb3"
    print(f"Verified {first} first-pass files and {allfiles} active hashes.",flush=True)
    public_checks(study)
    if args.without_source:
        print("Source-dependent checks explicitly omitted.")
        return
    source=args.source or study/"build"/"source"/"data_complete.csv"
    if not source.is_file():
        p.error("The source CSV is required. Supply --source or select --without-source for limited checks.")
    rows=read(source)
    matrix_check(rows)
    aggregates=tables(rows)
    assert len(aggregates)==9
    for name,body in aggregates.items():
        assert (HERE/"first"/name).read_bytes()==body,name
    summary=compare(rows,source,study/"tables")
    prior=records(HERE/"comparison.csv")
    for r,q in zip(summary,prior,strict=True):
        assert all(str(r[k])==q[k] for k in ("table","rows","integer_checks","real_checks"))
        assert float(r["max_absolute_error"])<=1e-8
    n,integers,reals=[sum(v[k] for v in summary) for k in ("rows","integer_checks","real_checks")]
    print(f"Nine frozen outputs reproduced exactly. {len(summary)} comparison tables, {n} rows, {integers} integer and {reals} real checks passed.")


if __name__=="__main__":
    main()
