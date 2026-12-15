"""Replay all review calculations offline and compare the named primary tables."""
from pathlib import Path
import sys
import independent,months_review,cycle_review,india_review
import canada_compare as ca
import other_compare as other
from checks import HERE,check_inputs,compare
from compare_tables import Comparison


def main():
    root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else HERE.parent
    for manifest in ("ASSIGNMENT","SCOPE","FIRST","EXTENSIONS","CALENDAR","CYCLE_SCOPE",
                     "CYCLE","INDIA_SCOPE","INDIA"):
        check_inputs(HERE,manifest+".sha256")
    check_inputs(HERE,"SHA256SUMS")
    for label,solve in (("first",independent.results),("calendar",months_review.run),
                        ("cycle",cycle_review.solve),("india",india_review.solve)):
        out=solve(root)
        compare(out,HERE/label)
        print(f"{label}: {len(out)} frozen outputs reproduced")
    audit=Comparison(root)
    for fn in (other.china,other.brazil,other.us,ca.staffing,ca.annual,ca.calendar,
               ca.cycle,other.india):
        fn(audit)
    n=sum(n for n,_ in audit.totals.values())
    m=sum(m for _,m in audit.totals.values())
    print(f"{len(audit.totals)} named primary tables matched, {n} rows, {m} compared entries")


if __name__=="__main__":
    main()
