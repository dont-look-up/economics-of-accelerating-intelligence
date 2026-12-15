#!/usr/bin/env python3
"""Score a separately vetted 2025 extract on the frozen pre-2025 history.

Usage: python3 -B score2025.py path/to/new-rows.csv
Accept the same schema as data/za-a1.csv, edition=2025, E,U,D,R origins
at every 2025 destination. Overlapping pre-2025 rows are compared only.
Check survey definitions and source/edition yourself before interpreting.
No new observations ship with this script.
"""
import argparse
from statistics import mean
from pathlib import Path
from processes import add_terms
from processes import check, check_rows, quarter, qstr, project, TOL
from surveys import read, read_rates, validate, src
from experiment import rb, raw_range, sub, future_paths, future_metrics


def score(rows):
    h=read_rates(src("za-a1"))
    old={(t,s):v for (yr,t,s),v in h.items()}
    p={t:check_rows(tuple(project(old[t,s]) for s in "EUDR")) for t,s in old}
    extra=read_rates(rows)
    check({yr for yr,t,s in extra}=={2025},"Require edition 2025")
    last=quarter("2024Q4")
    dates=range(last+1,last+5)
    check(all((2025,t,s) in extra for t in dates for s in "EUDR"),
          "Need all four 2025 origins and destinations in every quarter")
    check(all(t<=last+4 and s in "EUDR" for yr,t,s in extra))
    news={t:check_rows(tuple(project(extra[2025,t,s]) for s in "EUDR")) for t in dates}
    overlaps=[(qstr(t),s,x,old[t,s]) for (y,t,s),x in extra.items()
              if (t,s) in old and x!=old[t,s]]
    print("Changed historical rows, excluded from the primary score",len(overlaps))
    for diff in overlaps:
        print(*diff)
    x,y=rb(p),rb(news)
    lib=sub(x,last-4,4)
    for t in dates:
        print(qstr(t),"cells outside marginal support, max difference",
              *raw_range(y[t],lib))
    def features(a):
        return (a[1][0],a[2][0],a[3][0],add_terms(a[1][2:]))
    for name,forecast in future_paths(p).items():
        errors=[[100*abs(a-b) for a,b in zip(features(news[t]),features(pred))]
                for t,pred in zip(dates,forecast)]
        print(name,"MAE (pp) UE DE RE UN",*(round(mean(v),6) for v in zip(*errors)))
    oldbounds=read(Path(__file__).parent/"results/future_bounds.csv")
    preds=read(Path(__file__).parent/"results/future_forecast.csv")
    for record in oldbounds:
        b=quarter(record["start"])
        a=future_metrics(sub(x|y,b,38))["gap"]
        check(float(record["low"])-TOL<=a<=float(record["high"])+TOL)
        within=float(record["restrict_low"])-TOL<=a<=float(record["restrict_high"])+TOL
        print(qstr(b),"observed-calendar model gap",round(a,8),
              "positive",a>TOL,"within conditional limits",within)
        for forecast in preds:
            if forecast["start"]==qstr(b):
                print(forecast["rule"],"absolute gap error",
                      round(abs(float(forecast["gap"])-a),8))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    args=parser.parse_args()
    validate()
    score(read(args.input))
