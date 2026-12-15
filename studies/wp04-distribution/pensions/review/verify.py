"""Self-contained offline recalculation of the independent internal audit."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import common,exposure,reserve,withdrawal,tests


def generate(chapter,root):
    tests.tests()
    raw=common.load(chapter)
    exposure.placements(raw,root)
    reserve.exact(raw,root)
    reserve.quotation(raw,root)
    withdrawal.finite(withdrawal.accounting(raw,root),root)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument("--chapter",type=Path,default=common.HERE.parent)
    args.add_argument("--save",type=Path,help="Write the independent tables to a new directory")
    a=args.parse_args()
    for name in ("PLAN.sha256","BEFORE.sha256","FIRST.sha256","SHA256SUMS"):
        if (common.HERE/name).exists():
            common.lock(common.HERE,name)
    if a.save:
        a.save.mkdir(exist_ok=False)
        generate(a.chapter,a.save)
        print("Saved audit tables in",a.save)
        return
    with TemporaryDirectory() as directory:
        target=Path(directory)
        generate(a.chapter,target)
        expected=common.HERE/"first"
        count=0
        names={p.name for p in target.glob("*.csv")}
        assert names=={p.name for p in expected.glob("*.csv")}
        for name in sorted(names):
            assert (target/name).read_bytes()==(expected/name).read_bytes(),name
            count+=len((target/name).read_text().splitlines())-1
        print("Independent replay passed:",len(names),"tables,",count,"rows")


if __name__=="__main__":
    main()
