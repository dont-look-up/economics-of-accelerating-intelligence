"""Recalculate US-02 summer gaps and marginal coefficient intervals."""
import csv
from statistics import NormalDist

z = NormalDist().inv_cdf(.975)
with open("inputs.csv") as f, open("diagnostic.csv","w",newline="") as out:
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["definition","statistic","value_pp","lo95_pp","hi95_pp"])
    for row in csv.DictReader(f):
        name = row.pop("definition")
        x = {k:float(v) for k,v in row.items()}
        g = [x[f"young_{t}_pct"]-x[f"older_{t}_pct"] for t in (2025,2026)]
        expected = {"standard":(4.5,4.5),"expanded":(5.3,6.2)}[name]
        assert all(abs(a-b)<1e-8 for a,b in zip(g,expected))
        w.writerow([name,"descriptive_gap_change",round(g[1]-g[0],2),"",""])
        for spec in ("trend","event"):
            b = x[spec+"_b"]*100
            h = z*x[spec+"_se"]*100
            assert h > 0
            w.writerow([name,spec,*[round(v,4) for v in (b,b-h,b+h)]])
