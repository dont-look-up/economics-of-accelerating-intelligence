"""Post-lock checks against the chapter's transfer and oracle files."""
from pathlib import Path
from math import isclose
from check import check,run,hashes,rows,HERE
import sys,oracle


def index(name,keys):
    data=list(rows(HERE/name))
    records={tuple(r[k] for k in keys.split()):r for r in data}
    check(len(records)==len(data),"Review keys")
    return records


def same(a,b):
    if not a or not b:
        return a==b
    return isclose(float(a),float(b),rel_tol=2e-11,abs_tol=2e-9)


def compare(root):
    score=index("loss.csv","group rule weight series model")
    gaps=index("gap.csv","group rule weight series model")
    omit=index("omit.csv","group rule weight series model omitted")
    best=index("oracle.csv","scope rule weight metric model drop")
    def key(r):
        return r["group"],r["screen"],"jobs" if r["weight"]=="payroll" else "equal",r["series"]
    tables=root/"tables"
    models=dict(zip(["zero","own","constant","history","plan","history_plan"],"abcdef"))
    used=set()
    for r in rows(tables/"ca_transfer.csv"):
        k=(*key(r),models[r["model"]])
        check(k not in used,k)
        used.add(k)
        a=score[k]
        for col in ("n","bias","mae","rmse","centred_rmse"):
            check(same(a["centred" if col=="centred_rmse" else col],r[col]),(col,k))
        check(r["invalid_rates"]==("0" if k[3]=="vacancy" else ""),"Forecast support")
    check(used==set(score),"Forecast grid")
    used=set()
    def pair(r):
        return (*key(r),{"constant":"e","history":"f"}[r["baseline"]],
                "" if r["omit"]=="all" else r["omit"])
    for r in rows(tables/"ca_transfer_pairs.csv"):
        k=pair(r)
        check(k not in used,k)
        used.add(k)
        a=omit[k] if k[-1] else gaps[k[:-1]]
        check(same(a["gap"],r["advantage_mae"]),k)
    check(used==set(best),"Nested pairs")

    used=set()
    for r in rows(tables/"ca_blends.csv"):
        k=pair(r)
        check(k not in used,k)
        used.add(k)
        a=best[k]
        lab="ed dd optimal_free rms_share rms_gain absolute_right absolute_share absolute_gain"
        our="ed dd unconstrained l2_c rmse_gain derivative l1_c mae_gain"
        for l,c in zip(lab.split(),our.split()):
            check(same(a[c],r[l]),(l,k,a[c],r[l]))
    check(used==set(best),"Oracle coverage")


if __name__=="__main__":
    root=Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent
    for file in ("SCOPE.sha256","LOCK.sha256","ORACLE_SCOPE.sha256","ORACLE.sha256","SHA256SUMS"):
        hashes(HERE,file)
    for name,b in run(root).items():
        check((HERE/name).read_bytes()==b,name)
    check((HERE/"oracle.csv").read_bytes()==oracle.run(root),"Oracle replay")
    compare(root)
    print("Matched 96 loss rows, 440 nested MAE comparisons and 440 oracle rows")

